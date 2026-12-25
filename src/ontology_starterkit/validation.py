"""Offline RDF, SHACL and named competency-question utilities."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast
from pyparsing import ParseResults

from pyshacl import validate
from rdflib import RDF, XSD, Graph, Literal
from rdflib.namespace import SH
from rdflib.plugins.sparql.parser import parseQuery
from rdflib.plugins.sparql.parserutils import CompValue
from rdflib.term import Identifier, Variable

from .inputs import bind_inputs
from .packs import Pack, PackError


def validate_named_query(query: str) -> set[str]:
    """Accept one local SELECT and return its variables.

    Dataset loading and federated queries are rejected.
    """
    try:
        parsed = parseQuery(query)
    except Exception as exc:
        raise PackError("named query must be one valid local read SELECT operation") from exc
    if parsed[1].name != "SelectQuery":
        raise PackError("named query must be a local read SELECT operation")

    variables: set[str] = set()

    def inspect(value: Any) -> None:
        if isinstance(value, Variable):
            variables.add(str(value))
        if isinstance(value, CompValue):
            if value.name in {"ServiceGraphPattern", "DatasetClause"}:
                raise PackError("named queries may only contain one local read operation; SERVICE and FROM are forbidden")
            for item in value.values():
                inspect(item)
        elif isinstance(value, (list, tuple, ParseResults)):
            for item in value:
                inspect(item)

    inspect(parsed)
    return variables


@dataclass(frozen=True)
class ValidationReport:
    """A compact, serializable validation result."""

    conforms: bool
    messages: tuple[str, ...]


def load_graph(path: str | Path) -> Graph:
    """Parse a Turtle/RDF file into an RDFLib graph."""
    graph = Graph()
    try:
        graph.parse(path, format="turtle")
    except Exception as exc:  # rdflib exposes parser-specific exception types
        raise PackError(f"could not parse RDF data: {path}") from exc
    return graph


def validate_pack(pack: Pack, *, data_path: str | None = None) -> ValidationReport:
    """Validate pack data with SHACL and reject empty datasets."""
    data = load_graph(pack.resolve(data_path or pack.manifest.get("data", "data.ttl")))
    if len(data) == 0:
        return ValidationReport(False, ("data graph is empty; target coverage cannot be established",))
    shapes = load_graph(pack.resolve(str(pack.manifest["shapes"])))
    uncovered: list[str] = []
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        target_classes = list(shapes.objects(shape, SH.targetClass))
        target_predicates = list(shapes.objects(shape, SH.targetSubjectsOf))
        if target_classes and not any((None, RDF.type, target) in data for target in target_classes):
            uncovered.append(f"{shape} targetClass has no matching data")
        if target_predicates and not any((None, predicate, None) in data for predicate in target_predicates):
            uncovered.append(f"{shape} targetSubjectsOf has no matching data")
    if uncovered:
        return ValidationReport(False, ("data graph has no instances for declared SHACL targets", *uncovered))
    conforms, report_graph, report_text = validate(data, shacl_graph=shapes)
    messages = tuple(str(report_text).splitlines())
    if not conforms and not messages:
        messages = ("SHACL validation failed",)
    return ValidationReport(bool(conforms), messages)


def open_question(pack: Pack, query_id: str, inputs: Mapping[str, object] | None = None, *, data_path: str | None = None) -> tuple[Graph, str, dict[str, Identifier]]:
    """Load the data, the declared query and its checked inputs."""
    queries = pack.manifest.get("queries", {})
    if query_id not in queries:
        raise PackError(f"unknown named query: {query_id}")
    terms = bind_inputs(pack, query_id, inputs)
    query = pack.resolve(str(queries[query_id])).read_text(encoding="utf-8")
    unused = sorted(set(terms) - validate_named_query(query))
    if unused:
        raise PackError(f"question {query_id} declares input {', '.join(unused)}, but its query has no variable with that name")
    data = load_graph(pack.resolve(data_path or pack.manifest.get("data", "data.ttl")))
    if any(isinstance(term, Literal) and term.datatype is None for term in terms.values()):
        # "x" and "x"^^xsd:string are the same value in RDF 1.1, but RDFLib keeps them apart.
        for subject, predicate, value in list(data):
            if isinstance(value, Literal) and value.datatype == XSD.string:
                data.remove((subject, predicate, value))
                data.add((subject, predicate, Literal(str(value))))
    return data, query, terms


def query_rows(data: Graph, query: str, terms: Mapping[str, Identifier]) -> list[dict[str, Identifier]]:
    """Run a checked query with its inputs bound to variables of the same name."""
    return [
        {str(variable): value for variable, value in cast(Any, result).asdict().items()}
        for result in data.query(query, initBindings=dict(terms))
    ]


def run_named_query(pack: Pack, query_id: str, *, data_path: str | None = None, inputs: Mapping[str, object] | None = None) -> list[dict[str, str]]:
    """Run a manifest-declared SPARQL query, with no arbitrary query input."""
    data, query, terms = open_question(pack, query_id, inputs, data_path=data_path)
    return [{name: str(value) for name, value in row.items()} for row in query_rows(data, query, terms)]
