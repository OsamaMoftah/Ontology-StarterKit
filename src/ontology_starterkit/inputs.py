"""Declared, typed inputs for named questions.

An input is bound to a query variable as a finished RDF term. Its text is never
pasted into the query, so a value cannot change what the query does.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
import re
from typing import Any

from rdflib import XSD, Literal, URIRef
from rdflib.term import Identifier

from .packs import Pack, PackError

_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
_PATTERNS = {
    "integer": (re.compile(r"-?\d+"), XSD.integer),
    "decimal": (re.compile(r"-?\d+(\.\d+)?"), XSD.decimal),
    "boolean": (re.compile(r"true|false"), XSD.boolean),
    "date": (re.compile(r"\d{4}-\d{2}-\d{2}"), XSD.date),
}
_IRI = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:[^\s<>\"{}|\\^`]+")
INPUT_TYPES = ("string", *_PATTERNS, "iri")
_MAX_LENGTH = 1_000


def _text(value: object) -> str:
    """Write YAML and JSON scalars the way RDF writes them."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (str, int, float, date)):
        return str(value)
    raise PackError("an input value must be a single text, number, date or true/false")


def _term(name: str, kind: str, value: object) -> Identifier:
    text = _text(value)
    if len(text) > _MAX_LENGTH:
        raise PackError(f"input {name} is longer than {_MAX_LENGTH} characters")
    if kind == "string":
        return Literal(text)
    if kind == "iri":
        if not _IRI.fullmatch(text):
            raise PackError(f"input {name} must be a full address such as https://example.org/item; got {text!r}")
        return URIRef(text)
    pattern, datatype = _PATTERNS[kind]
    valid = pattern.fullmatch(text) is not None
    if valid and kind == "date":
        try:
            date.fromisoformat(text)
        except ValueError:
            valid = False
    if not valid:
        raise PackError(f"input {name} must be of type {kind}; got {text!r}")
    return Literal(text, datatype=datatype)


def question_inputs(question: Mapping[str, Any]) -> dict[str, dict[str, str]]:
    """Return each input's type, description and example, checking the declaration."""
    query_id = question["id"]
    declared = question.get("inputs") or {}
    if not isinstance(declared, dict):
        raise PackError(f"inputs of question {query_id} must map each name to its type and example")
    result: dict[str, dict[str, str]] = {}
    for name, spec in declared.items():
        where = f"input {name} of question {query_id}"
        if not isinstance(name, str) or not _NAME.fullmatch(name):
            raise PackError(f"{where} needs a name made of letters, digits and underscores")
        if not isinstance(spec, dict) or spec.get("example") is None:
            raise PackError(f"{where} needs an example value, which 'ontokit test' uses")
        kind = str(spec.get("type", "string"))
        if kind not in INPUT_TYPES:
            raise PackError(f"{where} has unknown type {kind!r}; use one of {', '.join(INPUT_TYPES)}")
        _term(name, kind, spec["example"])
        result[name] = {"type": kind, "description": str(spec.get("description", "")), "example": _text(spec["example"])}
    return result


def declared_inputs(pack: Pack, query_id: str) -> dict[str, dict[str, str]]:
    """Return the inputs of one question in a pack."""
    question = next((item for item in pack.questions() if str(item["id"]) == query_id), None)
    if question is None:
        raise PackError(f"unknown named query: {query_id}")
    return question_inputs(question)


def example_inputs(pack: Pack, query_id: str) -> dict[str, str]:
    """Return the example values that the expected answer was written for."""
    return {name: spec["example"] for name, spec in declared_inputs(pack, query_id).items()}


def bind_inputs(pack: Pack, query_id: str, values: Mapping[str, object] | None) -> dict[str, Identifier]:
    """Turn given values into typed terms; every declared input is required."""
    declared, given = declared_inputs(pack, query_id), dict(values or {})
    unexpected = sorted(set(given) - set(declared))
    if unexpected:
        known = f"it takes {', '.join(declared)}" if declared else "it takes no inputs"
        raise PackError(f"question {query_id} has no input {', '.join(unexpected)}; {known}")
    missing = [f"{name} (for example {declared[name]['example']!r})" for name in declared if name not in given]
    if missing:
        raise PackError(f"question {query_id} needs inputs: {', '.join(missing)}")
    return {name: _term(name, spec["type"], given[name]) for name, spec in declared.items()}


def describe_question(pack: Pack, question: Mapping[str, Any]) -> dict[str, Any]:
    """Describe one question so an agent can choose it and fill in its inputs."""
    inputs = [{"name": name, **spec} for name, spec in question_inputs(question).items()]
    return {"pack": pack.pack_id, "query": str(question["id"]), "question": str(question.get("question", "")), "inputs": inputs}
