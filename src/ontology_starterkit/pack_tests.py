"""Test a pack the way code is tested: rules, counter-examples and answers."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json

from .evals import evaluate_query
from .inputs import example_inputs
from .packs import Pack, PackError
from .validation import run_named_query, validate_pack


@dataclass(frozen=True)
class CheckResult:
    """One named check and, when it fails, what to look at."""

    name: str
    passed: bool
    detail: str = ""

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def run_pack_tests(pack: Pack) -> list[CheckResult]:
    """Check data against the rules, that bad data fails, and every answer."""
    results: list[CheckResult] = []
    try:
        report = validate_pack(pack)
        results.append(CheckResult("data follows the rules", report.conforms, "" if report.conforms else "\n".join(report.messages)))
    except PackError as exc:
        results.append(CheckResult("data follows the rules", False, str(exc)))
    for path in pack.manifest.get("invalid", []):
        name = f"rules reject {path}"
        try:
            rejected = not validate_pack(pack, data_path=path).conforms
            results.append(CheckResult(name, rejected, "" if rejected else "this file should break a rule, but it passed"))
        except PackError as exc:
            results.append(CheckResult(name, False, str(exc)))
    for query_id in pack.manifest["queries"]:
        name = f"question {query_id}"
        try:
            outcome = evaluate_query(pack, query_id)
        except PackError as exc:
            results.append(CheckResult(name, False, str(exc)))
            continue
        passed = bool(outcome["passed"])
        detail = "" if passed else f"missing: {json.dumps(outcome['missing'], ensure_ascii=False)}\nunexpected: {json.dumps(outcome['unexpected'], ensure_ascii=False)}"
        results.append(CheckResult(name, passed, detail))
    return results


def update_expected(pack: Pack) -> list[str]:
    """Rewrite expected answers from the current data; return the changed IDs.

    Call this only after checking that the new answers are right.
    """
    report = validate_pack(pack)
    if not report.conforms:
        raise PackError("expected answers were not updated because the data breaks the rules")
    pending: list[tuple[str, object]] = []
    for query_id, relative in pack.manifest["expected"].items():
        if evaluate_query(pack, query_id)["passed"]:
            continue
        rows = run_named_query(pack, query_id, inputs=example_inputs(pack, query_id))
        current = json.loads(pack.resolve(relative).read_text(encoding="utf-8"))
        pending.append((query_id, {**current, "bindings": rows} if isinstance(current, dict) else rows))
    for query_id, document in pending:
        path = pack.resolve(pack.manifest["expected"][query_id])
        path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return [query_id for query_id, _ in pending]
