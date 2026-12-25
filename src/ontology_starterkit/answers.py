"""Answer a named question together with the statements it rests on."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from rdflib import Graph, URIRef
from rdflib.plugins.sparql import prepareQuery
from rdflib.plugins.sparql.evaluate import evalPart
from rdflib.plugins.sparql.parserutils import CompValue
from rdflib.plugins.sparql.sparql import Query, QueryContext
from rdflib.term import BNode, Identifier, Variable
import yaml

from .packs import Pack
from .validation import open_question, query_rows

ABSENCE_NOTE = "This question also checks that something is missing from the data. No statement can show that, so the evidence covers only the rest."
PARTIAL_NOTE = "The evidence is incomplete: part of this question uses a pattern whose statements cannot be listed."
_MODIFIERS = {"Slice", "Distinct", "Reduced", "OrderBy", "Project"}


class _Patterns:
    """Collect the triple patterns that a query's rows must match."""

    def __init__(self, part: Any) -> None:
        self.triples: list[tuple[Any, Any, Any]] = []
        self.absence = False
        self.partial = False
        self._visit(part)

    def _visit(self, part: Any) -> None:
        name = part.name
        if name == "BGP":
            for triple in part.triples:
                if isinstance(triple[1], (URIRef, Variable)):
                    self.triples.append(triple)
                else:
                    self.partial = True
        elif name in {"Join", "LeftJoin", "Union"}:
            self._expression(part.get("expr"))
            self._visit(part.p1)
            self._visit(part.p2)
        elif name in {"Filter", "Extend"}:
            self._expression(part.expr)
            self._visit(part.p)
        elif name == "Minus":
            self.absence = True
            self._visit(part.p1)
        elif name != "values":
            if name == "ToMultiSet" and part.p.name == "values":
                return
            self.partial = True

    def _expression(self, value: Any) -> None:
        if isinstance(value, CompValue):
            if value.name == "Builtin_NOTEXISTS":
                self.absence = True
                return
            if value.name == "Builtin_EXISTS":
                self.partial = True
                return
            if value.name == "UnaryNot" and getattr(value.expr, "name", "") == "Builtin_BOUND":
                self.absence = True
            for item in value.values():
                self._expression(item)
        elif isinstance(value, (list, tuple)):
            for item in value:
                self._expression(item)


def _collect_evidence(graph: Graph, query: Query, terms: Mapping[str, Identifier], rows: list[dict[str, Identifier]]) -> tuple[list[list[list[str]]], list[str]]:
    """Return, for each row, the statements in the graph that produced it."""
    part = query.algebra.p
    while part.name in _MODIFIERS:
        part = part.p
    patterns = _Patterns(part)
    found: dict[frozenset[tuple[str, Identifier]], dict[tuple[str, str, str], None]] = {frozenset(row.items()): {} for row in rows}
    context = QueryContext(graph, initBindings={Variable(name): term for name, term in terms.items()})
    for solution in evalPart(context, part):
        bindings = {**{Variable(name): term for name, term in terms.items()}, **dict(solution)}
        row = frozenset((str(variable), bindings[variable]) for variable in query.algebra.PV if variable in bindings)
        if row not in found:
            continue
        for pattern in patterns.triples:
            triple = tuple(bindings.get(term) if isinstance(term, (Variable, BNode)) else term for term in pattern)
            if None not in triple and cast(Any, triple) in graph:
                subject, predicate, value = triple
                found[row][(str(subject), str(predicate), str(value))] = None
    evidence = [[list(statement) for statement in found[frozenset(row.items())]] for row in rows]
    notes = [note for flag, note in ((patterns.absence, ABSENCE_NOTE), (patterns.partial, PARTIAL_NOTE)) if flag]
    return evidence, notes


def _sources(pack: Pack) -> list[dict[str, str]]:
    sources = yaml.safe_load(pack.resolve(str(pack.manifest["sources"])).read_text(encoding="utf-8")) or []
    items = sources if isinstance(sources, list) else []
    return [{field: str(item[field]) for field in ("id", "title", "version") if field in item} for item in items if isinstance(item, dict)]


def answer_question(pack: Pack, query_id: str, inputs: Mapping[str, object] | None = None, *, max_evidence_rows: int = 1_000) -> dict[str, Any]:
    """Run a named question and report its rows, evidence, notes and sources.

    Evidence shows which statements in the data produced each row. It does not
    show that those statements are true.
    """
    graph, text, terms = open_question(pack, query_id, inputs)
    rows = query_rows(graph, text, terms)
    notes = [
        f"The data does not contain {name} {str(term)!r}. Check the spelling before you treat this as an answer."
        for name, term in terms.items()
        if not rows and (None, None, term) not in graph and (term, None, None) not in graph
    ]
    evidence: list[list[list[str]]] | None = None
    if len(rows) <= max_evidence_rows:
        evidence, evidence_notes = _collect_evidence(graph, prepareQuery(text), terms, rows)
        notes += evidence_notes
    else:
        notes.append(f"Evidence is left out because the answer has more than {max_evidence_rows} rows.")
    return {
        "pack": pack.pack_id,
        "version": str(pack.manifest["version"]),
        "query": query_id,
        "inputs": {name: str(term) for name, term in terms.items()},
        "rows": [{name: str(value) for name, value in row.items()} for row in rows],
        "evidence": evidence,
        "notes": notes,
        "sources": _sources(pack),
    }
