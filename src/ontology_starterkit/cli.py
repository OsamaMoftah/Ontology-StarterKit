"""Command-line interface for the offline starter kit."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from .answers import answer_question
from .evals import evaluate_query
from .pack_tests import run_pack_tests, update_expected
from .packs import Pack, PackError, discover_packs, load_pack
from .scaffold import create_pack
from .validation import run_named_query, validate_pack as validate_pack_data

app = typer.Typer(help="Create, test and serve small ontologies that AI agents can use.", no_args_is_help=True)


def _examples_root() -> Path:
    """Prefer packs in the working directory, then the checkout, then the bundled packs."""
    package = Path(__file__).resolve().parent
    candidates = (Path.cwd() / "examples", package.parents[1] / "examples", package / "bundled")
    return next((candidate for candidate in candidates if any(candidate.glob("*/manifest.yaml"))), candidates[-1])


def _pack_path(path: Path) -> Path:
    """Resolve a path, or the name of a bundled pack when no such path exists."""
    bundled = _examples_root() / path
    if not path.exists() and len(path.parts) == 1 and (bundled / "manifest.yaml").is_file():
        return bundled
    return path


def _parse_links(values: list[str]) -> dict[str, str]:
    links: dict[str, str] = {}
    for value in values:
        column, separator, class_name = value.partition("=")
        if not separator or not column.strip() or not class_name.strip():
            raise typer.BadParameter(f"use COLUMN=Class, for example owner=Team; got {value!r}")
        links[column.strip()] = class_name.strip()
    return links


def _parse_inputs(values: list[str]) -> dict[str, object]:
    inputs: dict[str, object] = {}
    for item in values:
        name, separator, value = item.partition("=")
        if not separator or not name.strip():
            raise typer.BadParameter(f"use NAME=VALUE, for example id=payments; got {item!r}")
        inputs[name.strip()] = value
    return inputs


@app.command("init")
def init_pack(
    path: Path = typer.Argument(..., help="Directory to create for the new pack."),
    csv_file: Path | None = typer.Option(None, "--csv", help="Build the pack from this CSV file; omit it for a small starter pack."),
    class_name: str | None = typer.Option(None, "--class", help="What one row describes, for example Service. Default: the file name."),
    key: str | None = typer.Option(None, "--key", help="Column with a unique value per row. Default: 'id', or the first column."),
    link: list[str] = typer.Option([], "--link", help="Treat a column as a link to another class, as COLUMN=Class. Repeatable."),
    namespace: str | None = typer.Option(None, "--namespace", help="Base address for your terms, ending in / or #."),
) -> None:
    """Create a pack with a model, rules, data, questions and expected answers."""
    try:
        created = create_pack(path, csv_path=csv_file, class_name=class_name, key=key, links=_parse_links(link), namespace=namespace)
        questions = list(load_pack(created).manifest["queries"])
    except PackError as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(f"Created {path} with {len(questions)} questions: {', '.join(questions)}")
    typer.echo("The rules and expected answers were drafted from your data. Review shapes.ttl and expected/ before relying on them.")
    typer.echo(f"Next: ontokit test {path}")


def _packs_at(path: Path) -> list[Pack]:
    path = _pack_path(path)
    if (path / "manifest.yaml").is_file():
        return [load_pack(path)]
    packs = list(discover_packs(path).values())
    if not packs:
        raise PackError(f"no pack found at {path}; create one with 'ontokit init {path}'")
    return packs


@app.command("test")
def test_pack(
    path: Path = typer.Argument(Path("."), help="A pack, or a directory of packs."),
    update: bool = typer.Option(False, "--update", help="Accept the current answers as the expected ones. Review the diff afterwards."),
    as_json: bool = typer.Option(False, "--json", help="Print results as JSON."),
) -> None:
    """Check the rules, the counter-examples and every question in a pack."""
    try:
        packs = _packs_at(path)
        updated = {pack.pack_id: update_expected(pack) for pack in packs} if update else {}
        results = {pack.pack_id: run_pack_tests(pack) for pack in packs}
    except PackError as exc:
        raise typer.BadParameter(str(exc)) from exc
    checks = [check for group in results.values() for check in group]
    failed = sum(not check.passed for check in checks)
    if as_json:
        typer.echo(json.dumps({"passed": not failed, "updated": updated, "packs": {pack_id: [check.as_dict() for check in group] for pack_id, group in results.items()}}, indent=2, ensure_ascii=False))
    else:
        for pack_id, group in results.items():
            typer.echo(pack_id)
            if updated.get(pack_id):
                typer.echo(f"  updated expected answers: {', '.join(updated[pack_id])}")
            for check in group:
                typer.echo(f"  {'PASS' if check.passed else 'FAIL'}  {check.name}")
                if check.detail:
                    typer.echo("\n".join(f"        {line}" for line in check.detail.splitlines()))
        typer.echo(f"{len(checks) - failed} passed, {failed} failed")
    if failed:
        raise typer.Exit(code=1)


@app.command("serve")
def serve_pack(path: Path = typer.Argument(Path("."), help="A pack, or a directory of packs.")) -> None:
    """Serve a pack's questions to an AI agent over MCP (stdio)."""
    from .mcp_server import serve

    try:
        packs = _packs_at(path)
        root = _pack_path(path).resolve()
        if (root / "manifest.yaml").is_file():
            serve(root.parent, only_pack=packs[0])
        else:
            serve(root)
    except PackError as exc:
        raise typer.BadParameter(str(exc)) from exc
    except RuntimeError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@app.command("packs")
def list_packs() -> None:
    """List example packs as JSON."""
    typer.echo(json.dumps({key: pack.manifest.get("title", key) for key, pack in discover_packs(_examples_root()).items()}, indent=2))


@app.command("validate")
def validate_pack(pack_path: Path) -> None:
    """Validate an example pack's manifest paths and SHACL data."""
    try:
        pack = load_pack(_pack_path(pack_path))
    except PackError as exc:
        raise typer.BadParameter(str(exc)) from exc
    report = validate_pack_data(pack)
    typer.echo(json.dumps({"id": pack.pack_id, "status": "valid" if report.conforms else "invalid", "messages": list(report.messages)}))
    if not report.conforms:
        raise typer.Exit(code=1)


@app.command("query")
def query_pack(
    pack_path: Path,
    query_id: str,
    values: list[str] = typer.Option([], "--input", help="A value the question needs, as NAME=VALUE. Repeatable."),
    evidence: bool = typer.Option(False, "--evidence", help="Also show the statements behind each row, notes and sources."),
) -> None:
    """Run a named competency question from a pack."""
    try:
        pack = load_pack(_pack_path(pack_path))
        inputs = _parse_inputs(values)
        result = answer_question(pack, query_id, inputs) if evidence else run_named_query(pack, query_id, inputs=inputs)
    except PackError as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(result, indent=2, ensure_ascii=False))


@app.command("eval")
def eval_pack(pack_path: Path, query_id: str) -> None:
    """Evaluate a named query against its expected fixture."""
    try:
        result = evaluate_query(load_pack(_pack_path(pack_path)), query_id)
    except PackError as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(result, indent=2))
    if not bool(result["passed"]):
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
