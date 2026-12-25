"""Optional, bounded MCP adapter for local ontology packs.

The pure tool functions are useful in tests and documentation even when the
optional ``mcp`` dependency is not installed. No tool accepts arbitrary
SPARQL; queries must be declared in a pack manifest.
"""

from __future__ import annotations

from collections.abc import Mapping
import json
import multiprocessing
from pathlib import Path
import queue
import time
from typing import Any

from .answers import answer_question
from .inputs import describe_question
from .packs import Pack, PackError, discover_packs, load_pack
from .validation import validate_pack


def _query_worker(pack_path: str, query_id: str, inputs: dict[str, object], max_rows: int, result_queue: Any, delay_seconds: float) -> None:
    """Run one query in a disposable process and send only JSON-safe data back."""
    try:
        if delay_seconds:
            time.sleep(delay_seconds)
        pack = load_pack(pack_path)
        result_queue.put(("ok", answer_question(pack, query_id, inputs, max_evidence_rows=max_rows)))
    except Exception as exc:  # pragma: no cover - exercised through the parent boundary
        result_queue.put(("error", str(exc)))


def _describe_queries(pack: Pack) -> list[dict[str, Any]]:
    return [describe_question(pack, question) for question in pack.questions()]


def list_pack_tools(examples_root: str | Path) -> list[dict[str, Any]]:
    """Describe every question the local packs can answer."""
    return [item for pack in discover_packs(examples_root).values() for item in _describe_queries(pack)]


def _bounded_pack_path(pack_path: str | Path, examples_root: str | Path | None) -> Path:
    candidate = Path(pack_path).resolve()
    if examples_root is not None:
        root = Path(examples_root).resolve()
        if not Path(pack_path).is_absolute():
            candidate = (root / pack_path).resolve()
        try:
            relative = candidate.relative_to(root)
        except ValueError as exc:
            raise PackError("pack path is outside the configured examples root") from exc
        if len(relative.parts) != 1:
            raise PackError("pack path must be an immediate child of the configured examples root")
    return candidate


def validate_pack_tool(pack_path: str | Path, *, examples_root: str | Path | None = None) -> dict[str, object]:
    pack = load_pack(_bounded_pack_path(pack_path, examples_root))
    report = validate_pack(pack)
    return {"pack": pack.pack_id, "conforms": report.conforms, "messages": list(report.messages)}


def _limit(value: int, *, name: str, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= maximum:
        raise PackError(f"{name} must be an integer between 1 and {maximum}")
    return value


def _size(value: object) -> int:
    return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def run_query_tool(
    pack_path: str | Path,
    query_id: str,
    *,
    inputs: Mapping[str, object] | None = None,
    examples_root: str | Path | None = None,
    max_rows: int = 100,
    max_bytes: int = 64_000,
    timeout_seconds: float = 5.0,
    _worker_delay_seconds: float = 0.0,
) -> dict[str, Any]:
    """Run one declared query with bounded local execution and output.

    The worker is a disposable process and is terminated on timeout. This
    prevents an expensive local query from occupying the MCP server after its
    deadline; a database adapter must additionally use a database transaction
    timeout and verify server-side cancellation. ``_worker_delay_seconds`` is
    private and exists only for the isolation benchmark.
    """
    pack: Pack = load_pack(_bounded_pack_path(pack_path, examples_root))
    max_rows = _limit(max_rows, name="max_rows", maximum=10_000)
    max_bytes = _limit(max_bytes, name="max_bytes", maximum=10_000_000)
    if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)) or not 0 < timeout_seconds <= 60:
        raise PackError("timeout_seconds must be a number between 0 and 60")
    if isinstance(_worker_delay_seconds, bool) or not isinstance(_worker_delay_seconds, (int, float)) or not 0 <= _worker_delay_seconds <= 60:
        raise PackError("_worker_delay_seconds must be a number between 0 and 60")
    context = multiprocessing.get_context("spawn")
    result_queue = context.Queue(maxsize=1)
    process = context.Process(
        target=_query_worker,
        args=(str(pack.root), query_id, dict(inputs or {}), max_rows, result_queue, float(_worker_delay_seconds)),
        name="ontokit-mcp-query",
        daemon=True,
    )
    process.start()
    deadline = time.monotonic() + float(timeout_seconds)
    result: tuple[str, Any] | None = None
    try:
        # Read the queue before joining the worker.  A multiprocessing.Queue
        # uses a feeder thread and an OS pipe; joining first can deadlock when
        # the worker's serialized result is larger than that pipe's buffer.
        while result is None:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                process.terminate()
                process.join(timeout=2)
                raise PackError("named query exceeded its MCP deadline")
            try:
                result = result_queue.get(timeout=min(remaining, 0.05))
            except queue.Empty:
                if process.is_alive():
                    continue
                break
            except (EOFError, OSError):
                break

        remaining = max(0.0, deadline - time.monotonic())
        process.join(timeout=remaining)
        if process.is_alive():
            process.terminate()
            process.join(timeout=2)
            raise PackError("named query exceeded its MCP deadline")
        if process.exitcode not in (0, None):
            raise PackError(f"named query worker exited with code {process.exitcode}")
        if result is None:
            raise PackError("named query worker returned no result")
        kind, payload = result
        if kind == "error":
            raise PackError(str(payload))
        answer: dict[str, Any] = payload
    finally:
        result_queue.close()
        result_queue.join_thread()
        if process.is_alive():
            process.terminate()
            process.join(timeout=2)
    if len(answer["rows"]) > max_rows:
        raise PackError(f"named query returned more than {max_rows} rows")
    if _size(answer) > max_bytes and answer["evidence"] is not None:
        note = "Evidence is left out because it does not fit in max_bytes. Raise max_bytes or ask a narrower question."
        answer = {**answer, "evidence": None, "notes": [*answer["notes"], note]}
    if _size(answer) > max_bytes:
        raise PackError(f"named query response exceeds {max_bytes} bytes")
    return {**answer, "limits": {"max_rows": max_rows, "max_bytes": max_bytes, "worker": "process"}}


def serve(examples_root: str | Path, *, only_pack: Pack | None = None) -> None:
    """Run a stdio MCP server when the optional dependency is installed.

    With ``only_pack``, sibling packs in the same directory stay hidden.
    """
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover - exercised by installation docs
        raise RuntimeError("the agent server needs the 'mcp' extra; install ontology-starterkit[mcp]") from exc

    server = FastMCP(
        "ontology-starterkit",
        instructions=(
            "Answers fixed, tested questions about an ontology. Call list_packs first, pick the question "
            "that matches, then call query with the inputs it lists. If no question matches, say so instead "
            "of guessing. Empty rows mean the data does not say; they are not a 'no'. Cite the evidence and "
            "pass on any notes. Evidence shows what the data says, not that the data is right."
        ),
    )
    examples_root = Path(examples_root).resolve()

    def locate(pack: str) -> Path:
        """Accept a pack ID or its directory name, within the served scope."""
        if only_pack is not None:
            if pack not in {only_pack.pack_id, only_pack.root.name}:
                raise PackError(f"unknown pack: {pack}; this server serves only {only_pack.pack_id}")
            return only_pack.root
        packs = discover_packs(examples_root)
        return packs[pack].root if pack in packs else _bounded_pack_path(pack, examples_root)

    @server.tool()
    def list_packs() -> list[dict[str, Any]]:
        """List the questions you can ask.

        Each item has the pack, the query ID, the question it answers and the inputs it needs.
        """
        return _describe_queries(only_pack) if only_pack is not None else list_pack_tools(examples_root)

    @server.tool()
    def validate(pack_path: str) -> dict[str, object]:
        """Check whether a pack's data follows its rules. Pass the pack value from list_packs."""
        return validate_pack_tool(locate(pack_path), examples_root=examples_root)

    @server.tool()
    def query(
        pack_path: str,
        query_id: str,
        inputs: dict[str, str | int | float | bool] | None = None,
        max_rows: int = 100,
        max_bytes: int = 64_000,
        timeout_seconds: float = 5.0,
    ) -> dict[str, Any]:
        """Answer one listed question. Pass the pack and query values from list_packs.

        If the question lists inputs, pass a value for each, such as {"id": "payments"}.
        Values must match the data exactly. The answer has rows, the statements behind
        each row (evidence, in the same order), notes and sources. Empty rows mean the data holds no answer, not that the answer is no.
        """
        return run_query_tool(
            locate(pack_path),
            query_id,
            inputs=inputs,
            examples_root=examples_root,
            max_rows=max_rows,
            max_bytes=max_bytes,
            timeout_seconds=timeout_seconds,
        )

    server.run(transport="stdio")
