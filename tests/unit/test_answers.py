"""Inputs are typed and inert; evidence lists only statements in the data."""
import json
from pathlib import Path

import pytest
import yaml

from ontology_starterkit.answers import ABSENCE_NOTE, PARTIAL_NOTE, answer_question
from ontology_starterkit.inputs import bind_inputs, declared_inputs
from ontology_starterkit.mcp_server import run_query_tool
from ontology_starterkit.packs import PackError, load_pack
from ontology_starterkit.scaffold import create_pack
from ontology_starterkit.validation import load_graph, run_named_query

ROOT = Path(__file__).resolve().parents[2]
EX = "https://example.org/t/"
DATA = f"""@prefix ex: <{EX}> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
ex:a ex:name "same" ; ex:next ex:b ; ex:size 1 ; ex:on "2026-01-31"^^xsd:date .
ex:b ex:name "same"^^xsd:string ; ex:next ex:c ; ex:size 2 .
ex:c ex:name "last" ; ex:part [ ex:name "inner" ] .
"""


@pytest.fixture
def ask(tmp_path):
    """Return a function that answers one ad-hoc query over DATA."""
    root = create_pack(tmp_path / "demo")
    (root / "data/valid.ttl").write_text(DATA, encoding="utf-8")

    def run(where, inputs=None, **values):
        (root / "queries/all-records.rq").write_text(f"PREFIX ex: <{EX}>\n{where}", encoding="utf-8")
        questions = yaml.safe_load((root / "questions.yaml").read_text(encoding="utf-8"))
        questions[0]["inputs"] = inputs or {}
        (root / "questions.yaml").write_text(yaml.safe_dump(questions), encoding="utf-8")
        return answer_question(load_pack(root), "all-records", values)

    return run


def _short(evidence):
    return [sorted(" ".join(part.replace(EX, "") for part in statement) for statement in row) for row in evidence]


def test_text_input_matches_both_ways_of_writing_a_string(ask):
    answer = ask("SELECT ?item WHERE { ?item ex:name ?name } ORDER BY ?item", {"name": {"example": "same"}}, name="same")
    assert [row["item"] for row in answer["rows"]] == [EX + "a", EX + "b"]
    assert _short(answer["evidence"]) == [["a name same"], ["b name same"]]


@pytest.mark.parametrize("value", ['same" } #', "same\\", "} UNION { ?item ex:size ?s", "?name", "<urn:x>"])
def test_input_text_is_never_read_as_query_syntax(ask, value):
    answer = ask("SELECT ?item WHERE { ?item ex:name ?name }", {"name": {"example": "same"}}, name=value)
    assert answer["rows"] == []
    assert "does not contain name" in answer["notes"][0]


@pytest.mark.parametrize(
    ("kind", "good", "bad"),
    [("integer", 1, "1.5"), ("decimal", "1.50", "x"), ("boolean", True, "yes"), ("date", "2026-01-31", "2026-02-31"), ("iri", EX + "a", "a> . ?s ?p ?o")],
)
def test_input_types_are_checked(tmp_path, kind, good, bad):
    root = create_pack(tmp_path / "demo")
    questions = yaml.safe_load((root / "questions.yaml").read_text(encoding="utf-8"))
    questions[0]["inputs"] = {"id": {"type": kind, "example": good}}
    (root / "questions.yaml").write_text(yaml.safe_dump(questions), encoding="utf-8")
    pack = load_pack(root)
    assert bind_inputs(pack, "all-records", {"id": good})
    with pytest.raises(PackError, match="input id must be"):
        bind_inputs(pack, "all-records", {"id": bad})


@pytest.mark.parametrize(
    ("inputs", "message"),
    [
        ({"id": {"type": "string"}}, "needs an example"),
        ({"id": {"type": "colour", "example": "red"}}, "unknown type"),
        ({"id": {"type": "integer", "example": "red"}}, "type integer"),
        ({"id": {"example": ["a", "b"]}}, "single text"),
        ({"bad name": {"example": "a"}}, "needs a name"),
        (["id"], "must map each name"),
    ],
)
def test_wrong_declarations_are_reported_when_the_pack_loads(tmp_path, inputs, message):
    root = create_pack(tmp_path / "demo")
    questions = yaml.safe_load((root / "questions.yaml").read_text(encoding="utf-8"))
    questions[0]["inputs"] = inputs
    (root / "questions.yaml").write_text(yaml.safe_dump(questions), encoding="utf-8")
    with pytest.raises(PackError, match=message):
        load_pack(root)


def test_input_without_a_matching_variable_is_rejected(ask):
    with pytest.raises(PackError, match="no variable with that name"):
        ask("SELECT ?item WHERE { ?item ex:name ?label } # ?name", {"name": {"example": "a"}}, name="a")


def test_missing_and_unexpected_inputs_name_what_is_needed(tmp_path):
    pack = load_pack(create_pack(tmp_path / "demo"))
    with pytest.raises(PackError, match="needs inputs: id .for example 'payments'"):
        run_named_query(pack, "record-details")
    with pytest.raises(PackError, match="has no input name; it takes id"):
        run_named_query(pack, "record-details", inputs={"id": "a", "name": "b"})


def test_dates_in_yaml_need_no_quotes(ask):
    answer = ask("SELECT ?item WHERE { ?item ex:on ?day }", {"day": {"type": "date", "example": "2026-01-31"}}, day="2026-01-31")
    assert _short(answer["evidence"]) == [["a on 2026-01-31"]]


def test_distinct_rows_keep_the_statements_of_every_match(ask):
    answer = ask("SELECT DISTINCT ?name WHERE { ?item ex:name ?name ; ex:next ?other . ?other ex:size ?size }")
    assert _short(answer["evidence"]) == [["a name same", "a next b", "b size 2"]]


def test_limit_union_and_optional_cite_only_what_matched(ask):
    limited = ask("SELECT ?item WHERE { ?item ex:size ?size } ORDER BY DESC(?size) LIMIT 1")
    assert _short(limited["evidence"]) == [["b size 2"]]
    either = ask("SELECT ?item WHERE { { ?item ex:size 1 } UNION { ?item ex:name \"last\" } } ORDER BY ?item")
    assert _short(either["evidence"]) == [["a size 1"], ["c name last"]]
    optional = ask("SELECT ?item ?size WHERE { ?item ex:name ?name OPTIONAL { ?item ex:size ?size } } ORDER BY ?item")
    assert ["c name last"] in _short(optional["evidence"])


def test_unnamed_nodes_are_followed(ask):
    answer = ask("SELECT ?name WHERE { ex:c ex:part [ ex:name ?name ] }")
    assert len(answer["evidence"][0]) == 2


@pytest.mark.parametrize(
    ("where", "note"),
    [
        ("SELECT ?item WHERE { ?item ex:name ?name FILTER NOT EXISTS { ?item ex:size ?size } }", ABSENCE_NOTE),
        ("SELECT ?item WHERE { ?item ex:name ?name MINUS { ?item ex:size ?size } }", ABSENCE_NOTE),
        ("SELECT ?item WHERE { ?item ex:name ?name OPTIONAL { ?item ex:size ?size } FILTER(!BOUND(?size)) }", ABSENCE_NOTE),
        ("SELECT ?item WHERE { ?item ex:name ?name FILTER EXISTS { ?item ex:size ?size } }", PARTIAL_NOTE),
        ("SELECT ?item WHERE { ex:a ex:next+ ?item }", PARTIAL_NOTE),
        ("SELECT (COUNT(?item) AS ?total) WHERE { ?item ex:size ?size }", PARTIAL_NOTE),
        ("SELECT ?item WHERE { { SELECT ?item WHERE { ?item ex:size ?size } } }", PARTIAL_NOTE),
    ],
)
def test_evidence_says_when_it_cannot_be_complete(ask, where, note):
    answer = ask(where)
    assert answer["rows"]
    assert answer["notes"] == [note]


@pytest.mark.parametrize("path", sorted(ROOT.glob("examples/*/manifest.yaml")), ids=lambda path: path.parent.name)
def test_every_example_answer_cites_only_statements_in_its_data(path):
    pack = load_pack(path.parent)
    statements = {tuple(str(term) for term in triple) for triple in load_graph(pack.resolve(pack.manifest["data"]))}
    for query_id in pack.manifest["queries"]:
        examples = {name: spec["example"] for name, spec in declared_inputs(pack, query_id).items()}
        answer = answer_question(pack, query_id, examples)
        assert len(answer["evidence"]) == len(answer["rows"])
        assert all(row and {tuple(statement) for statement in row} <= statements for row in answer["evidence"]), query_id


def test_evidence_gives_way_before_rows_when_space_is_short():
    path = ROOT / "examples/hello-ontology"
    full = run_query_tool(path, "people")
    rows_only = {**full, "evidence": None}
    limit = len(json.dumps(rows_only, separators=(",", ":"))) + 100
    trimmed = run_query_tool(path, "people", max_bytes=limit)
    assert full["evidence"]
    assert trimmed["rows"] == full["rows"]
    assert trimmed["evidence"] is None
    assert "max_bytes" in trimmed["notes"][-1]
