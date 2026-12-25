"""Draft a complete, testable pack from a CSV file or a small starter table.

The result is a draft: types and required fields are inferred from the rows,
and expected answers are a snapshot of them. A person should review both.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
import csv
from dataclasses import dataclass
from datetime import date
import io
import json
from pathlib import Path
import re
import shutil
import tempfile
import unicodedata
from urllib.parse import quote

from rdflib import OWL, RDF, RDFS, XSD, BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import SH
import yaml

from .inputs import example_inputs
from .packs import PackError, load_pack
from .validation import run_named_query, validate_pack


STARTER_CSV = """id,name,owner,launched
payments,Payments API,Team Aurora,2025-03-01
search,Search API,Team Borealis,2025-09-15
reports,Reports,,2026-01-20
"""
STARTER_LINKS = {"owner": "Team"}
_INTEGER = re.compile(r"-?(0|[1-9]\d*)")
_DECIMAL = re.compile(r"-?(0|[1-9]\d*)\.\d+")
_LABEL_COLUMNS = ("name", "title", "label")


@dataclass(frozen=True)
class _Column:
    header: str
    prop: str
    datatype: URIRef
    complete: bool
    link: str | None


def _words(value: str) -> list[str]:
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", value.replace("ß", "ss"))
    ascii_text = unicodedata.normalize("NFKD", spaced).encode("ascii", "ignore").decode()
    return re.findall(r"[A-Za-z0-9]+", ascii_text)


def _class_name(value: str) -> str:
    name = "".join(word[0].upper() + word[1:] for word in _words(value))
    if not name or name[0].isdigit():
        raise PackError(f"cannot turn {value!r} into a class name; use letters, for example 'Service'")
    return name


def _property_name(header: str) -> str:
    words = _words(header)
    if not words or words[0][0].isdigit():
        raise PackError(f"cannot turn column {header!r} into a property name; start the header with a letter")
    return words[0].lower() + "".join(word[0].upper() + word[1:].lower() for word in words[1:])


def _kebab(value: str) -> str:
    return "-".join(word.lower() for word in _words(value))


def _is_date(value: str) -> bool:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _infer_datatype(values: Sequence[str]) -> URIRef:
    """Infer a type only when every value fits; leading zeros stay text."""
    if not values:
        return XSD.string
    if all(value in {"true", "false"} for value in values):
        return XSD.boolean
    if all(_INTEGER.fullmatch(value) for value in values):
        return XSD.integer
    if all(_INTEGER.fullmatch(value) or _DECIMAL.fullmatch(value) for value in values):
        return XSD.decimal
    if all(_is_date(value) for value in values):
        return XSD.date
    return XSD.string


def _parse_table(text: str) -> list[list[str]]:
    """Parse with the separator that gives even rows and the most columns."""
    best: tuple[tuple[bool, int], list[list[str]]] | None = None
    failure: csv.Error | None = None
    for delimiter in ",;\t":
        try:
            reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True)
            table = [row for row in reader if any(cell.strip() for cell in row)]
        except csv.Error as exc:
            failure = failure or exc
            continue
        width = len(table[0]) if table else 0
        score = (width > 1 and all(len(row) == width for row in table), width)
        if best is None or score > best[0]:
            best = (score, table)
    if best is None:
        raise PackError(f"could not read the CSV: {failure}")
    return best[1]


def _read_rows(text: str) -> tuple[list[str], list[dict[str, str]]]:
    table = _parse_table(text)
    if len(table) < 2:
        raise PackError("the CSV needs a header row and at least one data row")
    headers = [header.strip() for header in table[0]]
    rows: list[dict[str, str]] = []
    for number, cells in enumerate(table[1:], start=1):
        if len(cells) != len(headers):
            raise PackError(f"data row {number} has {len(cells)} cells; the header has {len(headers)}")
        rows.append(dict(zip(headers, (cell.strip() for cell in cells))))
    return headers, rows


def _choose_key(headers: Sequence[str], rows: Sequence[Mapping[str, str]], key: str | None) -> str:
    if key is None:
        key = next((header for header in headers if header.lower() == "id"), headers[0])
    elif key not in headers:
        raise PackError(f"key column {key!r} is not in the CSV; columns: {', '.join(headers)}")
    values = [row[key] for row in rows]
    if not all(values):
        raise PackError(f"key column {key!r} has empty cells; choose another with --key")
    duplicates = sorted(value for value, count in Counter(values).items() if count > 1)
    if duplicates:
        raise PackError(f"key column {key!r} repeats {duplicates[0]!r}; choose a unique column with --key")
    return key


def _columns(headers: Sequence[str], rows: Sequence[Mapping[str, str]], links: Mapping[str, str]) -> list[_Column]:
    unknown = sorted(set(links) - set(headers))
    if unknown:
        raise PackError(f"linked column {unknown[0]!r} is not in the CSV; columns: {', '.join(headers)}")
    columns: list[_Column] = []
    seen: dict[str, str] = {}
    for header in headers:
        prop = _property_name(header)
        if prop in seen:
            raise PackError(f"columns {seen[prop]!r} and {header!r} both become {prop!r}; rename one")
        seen[prop] = header
        values = [row[header] for row in rows if row[header]]
        link = _class_name(links[header]) if header in links else None
        if link and not values:
            raise PackError(f"linked column {header!r} is empty")
        columns.append(_Column(header, prop, _infer_datatype(values), len(values) == len(rows), link))
    return columns


def _entity(ns: Namespace, class_name: str, value: str) -> URIRef:
    return URIRef(f"{ns}id/{class_name}/{quote(value, safe='')}")


def _graph(ns: Namespace) -> Graph:
    graph = Graph()
    graph.bind("ex", ns)
    return graph


def _write_turtle(graph: Graph, path: Path, comment: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(comment + graph.serialize(format="turtle"), encoding="utf-8")


def _ontology(ns: Namespace, title: str, class_name: str, columns: Sequence[_Column]) -> Graph:
    graph = _graph(ns)
    ontology = URIRef(str(ns))
    graph.add((ontology, RDF.type, OWL.Ontology))
    graph.add((ontology, RDFS.label, Literal(title, lang="en")))
    for name in sorted({class_name, *(column.link for column in columns if column.link)}):
        graph.add((ns[name], RDF.type, OWL.Class))
        graph.add((ns[name], RDFS.label, Literal(name, lang="en")))
    for column in columns:
        prop = ns[column.prop]
        graph.add((prop, RDF.type, OWL.ObjectProperty if column.link else OWL.DatatypeProperty))
        graph.add((prop, RDFS.label, Literal(column.header, lang="en")))
        graph.add((prop, RDFS.domain, ns[class_name]))
        graph.add((prop, RDFS.range, ns[column.link] if column.link else column.datatype))
    return graph


def _shapes(ns: Namespace, class_name: str, columns: Sequence[_Column]) -> Graph:
    graph = _graph(ns)
    graph.bind("sh", SH)
    shape = ns[f"{class_name}Shape"]
    graph.add((shape, RDF.type, SH.NodeShape))
    graph.add((shape, SH.targetClass, ns[class_name]))
    for column in columns:
        rule = BNode()
        graph.add((shape, SH.property, rule))
        graph.add((rule, SH.path, ns[column.prop]))
        graph.add((rule, SH.maxCount, Literal(1)))
        if column.link:
            graph.add((rule, SH["class"], ns[column.link]))
        else:
            graph.add((rule, SH.datatype, column.datatype))
        if column.complete:
            graph.add((rule, SH.minCount, Literal(1)))
    for name in sorted({column.link for column in columns if column.link} - {class_name}):
        linked, rule = ns[f"{name}Shape"], BNode()
        graph.add((linked, RDF.type, SH.NodeShape))
        graph.add((linked, SH.targetClass, ns[name]))
        graph.add((linked, SH.property, rule))
        graph.add((rule, SH.path, RDFS.label))
        graph.add((rule, SH.datatype, XSD.string))
        graph.add((rule, SH.minCount, Literal(1)))
        graph.add((rule, SH.maxCount, Literal(1)))
    return graph


def _data(ns: Namespace, class_name: str, key: str, columns: Sequence[_Column], rows: Sequence[Mapping[str, str]]) -> Graph:
    graph = _graph(ns)
    keys = {row[key] for row in rows}
    for row in rows:
        subject = _entity(ns, class_name, row[key])
        graph.add((subject, RDF.type, ns[class_name]))
        for column in columns:
            value = row[column.header]
            if not value:
                continue
            if column.link is None:
                graph.add((subject, ns[column.prop], Literal(value, datatype=column.datatype)))
                continue
            target = _entity(ns, column.link, value)
            graph.add((subject, ns[column.prop], target))
            if column.link == class_name:
                if value not in keys:
                    raise PackError(f"column {column.header!r} refers to {value!r}, which is not in key column {key!r}")
            else:
                graph.add((target, RDF.type, ns[column.link]))
                graph.add((target, RDFS.label, Literal(value, datatype=XSD.string)))
    return graph


def _invalid(ns: Namespace, class_name: str, columns: Sequence[_Column]) -> Graph:
    """Return one record without its key, so the rules can be seen to fail."""
    graph = _graph(ns)
    graph.add((_entity(ns, class_name, "missing-key"), RDF.type, ns[class_name]))
    for name in sorted({column.link for column in columns if column.link} - {class_name}):
        example = _entity(ns, name, "example")
        graph.add((example, RDF.type, ns[name]))
        graph.add((example, RDFS.label, Literal("example", datatype=XSD.string)))
    return graph


@dataclass(frozen=True)
class _Question:
    id: str
    text: str
    query: str
    inputs: Mapping[str, Mapping[str, str]] | None = None

    def record(self) -> dict[str, object]:
        inputs = {"inputs": {name: dict(spec) for name, spec in self.inputs.items()}} if self.inputs else {}
        return {"id": self.id, "question": self.text, "query": f"queries/{self.id}.rq", **inputs}


def _questions(ns: Namespace, class_name: str, key: _Column, columns: Sequence[_Column], rows: Sequence[Mapping[str, str]]) -> list[_Question]:
    # Property names never contain "_", so these variables cannot collide with a column.
    prefix = f"PREFIX ex: <{ns}>\nPREFIX rdfs: <{RDFS}>\n"
    base = f"?_record a ex:{class_name} ; ex:{key.prop} ?{key.prop} ."
    label = next((column for column in columns if column.prop in _LABEL_COLUMNS and column != key and not column.link), None)
    shown = f"?{key.prop}" + (f" ?{label.prop}" if label else "")
    extra = f" OPTIONAL {{ ?_record ex:{label.prop} ?{label.prop} . }}" if label else ""
    questions = [_Question("all-records", f"Which {class_name} records exist?", f"{prefix}SELECT {shown} WHERE {{ {base}{extra} }} ORDER BY ?{key.prop}\n")]
    key_type = str(key.datatype).rpartition("#")[2]
    details, variables = "", f"?{key.prop}"
    for column in columns:
        if column == key:
            continue
        variable = f"{column.prop}_{column.link}" if column.link else column.prop
        value = f"?_{column.prop} . ?_{column.prop} {_label_path(column, class_name, key)} ?{variable}" if column.link else f"?{variable}"
        details += f"\n  OPTIONAL {{ ?_record ex:{column.prop} {value} . }}"
        variables += f" ?{variable}"
    questions.append(_Question(
        "record-details",
        f"What does the data say about one {class_name}? A field that is left out is unknown.",
        f"{prefix}SELECT {variables} WHERE {{\n  {base}{details}\n}}\n",
        {key.prop: {"type": key_type, "description": f"The {key.header} of the {class_name}", "example": rows[0][key.header]}},
    ))
    for column in columns:
        if column.link:
            target_label = _label_path(column, class_name, key)
            variable = f"{column.prop}_{column.link}"
            questions.append(_Question(
                f"by-{_kebab(column.prop)}",
                f"What is the {column.header} ({column.link}) of each {class_name}?",
                f"{prefix}SELECT ?{key.prop} ?{variable} WHERE {{ {base} ?_record ex:{column.prop} ?_target . ?_target {target_label} ?{variable} . }} ORDER BY ?{key.prop}\n",
            ))
            questions.append(_Question(
                f"with-{_kebab(column.prop)}",
                f"Which {class_name} records have a given {column.header} ({column.link})?",
                f"{prefix}SELECT {shown} WHERE {{ {base}{extra} ?_record ex:{column.prop} ?_target . ?_target {target_label} ?{column.prop} . }} ORDER BY ?{key.prop}\n",
                {column.prop: {
                    "type": key_type if column.link == class_name else "string",
                    "description": f"The {column.header} to look for",
                    "example": next(row[column.header] for row in rows if row[column.header]),
                }},
            ))
        if not column.complete:
            questions.append(_Question(
                f"missing-{_kebab(column.prop)}",
                f"Which {class_name} records have no {column.header}?",
                f"{prefix}SELECT {shown} WHERE {{ {base}{extra} FILTER NOT EXISTS {{ ?_record ex:{column.prop} ?_missing . }} }} ORDER BY ?{key.prop}\n",
            ))
    return questions


def _label_path(column: _Column, class_name: str, key: _Column) -> str:
    """Name a linked record by its key, and any other linked thing by its label."""
    return f"ex:{key.prop}" if column.link == class_name else "rdfs:label"


def _diagram(class_name: str, columns: Sequence[_Column]) -> str:
    links = [f"  {class_name}[{class_name}] -->|{column.prop}| {column.link}[{column.link}]" for column in columns if column.link]
    return "\n".join(["flowchart LR", *(links or [f"  {class_name}[{class_name}]"])]) + "\n"


def create_pack(
    target: str | Path,
    *,
    csv_path: str | Path | None = None,
    class_name: str | None = None,
    key: str | None = None,
    links: Mapping[str, str] | None = None,
    namespace: str | None = None,
) -> Path:
    """Create a pack in ``target`` and return its path; never overwrite files."""
    target = Path(target).resolve()
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise PackError(f"target already exists and is not an empty directory: {target}")
    pack_id = _kebab(target.name)
    if len(pack_id) < 2:
        raise PackError("the pack name needs at least two letters or digits")
    if csv_path is None:
        text, source_title, links = STARTER_CSV, "Fictional starter table", links or STARTER_LINKS
        name = _class_name(class_name or "Service")
    else:
        source = Path(csv_path)
        try:
            text = source.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            raise PackError(f"could not read {source} as a UTF-8 CSV file") from exc
        source_title, name = source.name, _class_name(class_name or source.stem)
    ns = Namespace(namespace or f"https://example.org/{pack_id}/")
    if not re.fullmatch(r"https?://[^\s<>\"{}|\\^`]+[/#]", str(ns)):
        raise PackError("the namespace must be an http(s) address ending in '/' or '#'")

    headers, rows = _read_rows(text)
    key = _choose_key(headers, rows, key)
    if key in (links or {}):
        raise PackError(f"key column {key!r} cannot also be a link")
    columns = _columns(headers, rows, links or {})
    key_column = next(column for column in columns if column.header == key)
    questions = _questions(ns, name, key_column, columns, rows)
    title = target.name

    with tempfile.TemporaryDirectory(prefix="ontokit-init-") as directory:
        draft = Path(directory) / "pack"
        draft.mkdir()
        _write_turtle(_ontology(ns, title, name, columns), draft / "ontology.ttl")
        _write_turtle(_shapes(ns, name, columns), draft / "shapes.ttl", "# Drafted from the data. Review every rule: a full column is not always a required one.\n")
        _write_turtle(_data(ns, name, key, columns, rows), draft / "data/valid.ttl")
        _write_turtle(_invalid(ns, name, columns), draft / "data/invalid/missing-key.ttl")
        (draft / "queries").mkdir()
        (draft / "expected").mkdir()
        for question in questions:
            (draft / f"queries/{question.id}.rq").write_text(question.query, encoding="utf-8")
            (draft / f"expected/{question.id}.json").write_text("[]\n", encoding="utf-8")
        documents: dict[str, object] = {
            "questions.yaml": [question.record() for question in questions],
            "sources.yaml": [{"id": "source-table", "title": source_title, "version": date.today().isoformat(), "license": "unspecified"}],
            "manifest.yaml": {
                "id": pack_id, "title": title, "version": "0.1.0",
                "ontology": "ontology.ttl", "shapes": "shapes.ttl", "data": "data/valid.ttl", "questions": "questions.yaml",
                "queries": {question.id: f"queries/{question.id}.rq" for question in questions},
                "expected": {question.id: f"expected/{question.id}.json" for question in questions},
                "invalid": ["data/invalid/missing-key.ttl"],
                "sources": "sources.yaml", "diagram": "model.mmd", "license": "unspecified; set this before sharing",
            },
        }
        for filename, document in documents.items():
            (draft / filename).write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")
        (draft / "model.mmd").write_text(_diagram(name, columns), encoding="utf-8")

        pack = load_pack(draft)
        report = validate_pack(pack)
        if not report.conforms:
            raise PackError("the drafted pack does not pass its own rules: " + " ".join(report.messages))
        for question in questions:
            query_id = question.id
            rows_out = run_named_query(pack, query_id, inputs=example_inputs(pack, query_id))
            if query_id == "record-details" and len(rows_out) != 1:
                raise PackError(f"drafted query returned {len(rows_out)} records for one key")
            if query_id == "all-records" and len(rows_out) != len(rows):
                raise PackError(f"drafted query returned {len(rows_out)} of {len(rows)} records")
            (draft / f"expected/{query_id}.json").write_text(json.dumps(rows_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        shutil.copytree(draft, target, dirs_exist_ok=True)
    return target
