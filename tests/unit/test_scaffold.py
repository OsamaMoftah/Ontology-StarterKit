import json

import pytest
from rdflib import RDF, RDFS, XSD, Graph, Literal, URIRef
import yaml

from ontology_starterkit.pack_tests import run_pack_tests, update_expected
from ontology_starterkit.packs import PackError, load_pack
from ontology_starterkit.scaffold import create_pack
from ontology_starterkit.validation import run_named_query


def _pack(tmp_path, text, name="demo", encoding="utf-8", **options):
    source = tmp_path / "service.csv"
    source.write_text(text, encoding=encoding)
    return load_pack(create_pack(tmp_path / name, csv_path=source, **options))


def _expected(pack, query_id):
    return json.loads((pack.root / f"expected/{query_id}.json").read_text(encoding="utf-8"))


def test_starter_pack_passes_its_own_tests(tmp_path):
    pack = load_pack(create_pack(tmp_path / "my-services"))
    results = run_pack_tests(pack)
    assert all(result.passed for result in results)
    assert set(pack.manifest["queries"]) == {"all-records", "record-details", "by-owner", "with-owner", "missing-owner"}
    assert _expected(pack, "missing-owner") == [{"id": "reports", "name": "Reports"}]


def test_csv_types_are_inferred_conservatively(tmp_path):
    pack = _pack(tmp_path, "id,code,count,price,live,since\na,007,1,1.50,true,2026-01-31\nb,012,2,3,false,2026-02-01\n")
    graph = Graph().parse(pack.root / "ontology.ttl")
    ns = "https://example.org/demo/"
    ranges = {name: graph.value(URIRef(ns + name), RDFS.range) for name in ("code", "count", "price", "live", "since")}
    assert ranges == {"code": XSD.string, "count": XSD.integer, "price": XSD.decimal, "live": XSD.boolean, "since": XSD.date}


def test_impossible_date_stays_text(tmp_path):
    pack = _pack(tmp_path, "id,since\na,2026-02-31\n")
    graph = Graph().parse(pack.root / "ontology.ttl")
    assert graph.value(URIRef("https://example.org/demo/since"), RDFS.range) == XSD.string


def test_semicolons_byte_order_mark_and_unicode_are_supported(tmp_path):
    pack = _pack(tmp_path, 'id;Größe;name\nä 1;5;"Müller; Söhne"\n', encoding="utf-8-sig")
    assert _expected(pack, "all-records") == [{"id": "ä 1", "name": "Müller; Söhne"}]
    assert "grosse" in (pack.root / "ontology.ttl").read_text(encoding="utf-8")


def test_values_cannot_inject_turtle_or_terms(tmp_path):
    value = '"" . <urn:x> <urn:y> <urn:z> . \\ > #'
    pack = _pack(tmp_path, f'id,owner\na,"{value}"\n'.replace('"" .', '"""" .'), links={"owner": "Team"})
    graph = Graph().parse(pack.root / "data/valid.ttl")
    assert (URIRef("urn:x"), None, None) not in graph
    assert (None, RDFS.label, Literal(value, datatype=XSD.string)) in graph


def test_link_to_the_same_class_uses_existing_records(tmp_path):
    pack = _pack(tmp_path, "id,manager\nmaya,\nsam,maya\n", class_name="Person", links={"manager": "Person"})
    assert _expected(pack, "by-manager") == [{"id": "sam", "manager_Person": "maya"}]
    graph = Graph().parse(pack.root / "data/valid.ttl")
    assert len(list(graph.subjects(RDF.type, URIRef("https://example.org/demo/Person")))) == 2


@pytest.mark.parametrize(
    ("text", "options", "message"),
    [
        ("id,name\n", {}, "at least one data row"),
        ("id,name\na,x\na,y\n", {}, "repeats 'a'"),
        ("id,name\n,x\n", {}, "empty cells"),
        ("id,name\na\n", {}, "data row 1 has 1 cells"),
        ("id,First Name,first_name\na,x,y\n", {}, "both become"),
        ("id,2024\na,x\n", {}, "start the header with a letter"),
        ("id,name\na,x\n", {"key": "nope"}, "not in the CSV"),
        ("id,name\na,x\n", {"links": {"owner": "Team"}}, "not in the CSV"),
        ("id,name\na,x\n", {"links": {"id": "Team"}}, "cannot also be a link"),
        ("id,owner\na,\n", {"links": {"owner": "Team"}}, "is empty"),
        ("id,manager\na,zoe\n", {"links": {"manager": "Service"}}, "refers to 'zoe'"),
        ("id,name\na,x\n", {"namespace": "not a url"}, "namespace"),
    ],
)
def test_unusable_input_is_rejected_without_leaving_files(tmp_path, text, options, message):
    with pytest.raises(PackError, match=message):
        _pack(tmp_path, text, **options)
    assert not (tmp_path / "demo").exists()


def test_existing_files_are_never_overwritten(tmp_path):
    target = tmp_path / "demo"
    target.mkdir()
    (target / "notes.txt").write_text("keep me")
    with pytest.raises(PackError, match="already exists"):
        create_pack(target)
    assert [item.name for item in target.iterdir()] == ["notes.txt"]


def test_pack_tests_catch_a_changed_answer_and_update_accepts_it(tmp_path):
    pack = load_pack(create_pack(tmp_path / "demo"))
    data = pack.root / "data/valid.ttl"
    data.write_text(data.read_text(encoding="utf-8").replace("Payments API", "Billing API"), encoding="utf-8")
    failed = [result for result in run_pack_tests(pack) if not result.passed]
    assert [result.name for result in failed] == ["question all-records", "question record-details", "question with-owner"]
    assert "Billing API" in failed[0].detail
    assert update_expected(pack) == ["all-records", "record-details", "with-owner"]
    assert all(result.passed for result in run_pack_tests(pack))


def test_pack_tests_catch_a_rule_that_no_longer_rejects_bad_data(tmp_path):
    pack = load_pack(create_pack(tmp_path / "demo"))
    invalid = pack.root / "data/invalid/missing-key.ttl"
    invalid.write_text((pack.root / "data/valid.ttl").read_text(encoding="utf-8"), encoding="utf-8")
    assert [result.name for result in run_pack_tests(pack) if not result.passed] == ["rules reject data/invalid/missing-key.ttl"]


def test_update_refuses_data_that_breaks_the_rules(tmp_path):
    pack = load_pack(create_pack(tmp_path / "demo"))
    manifest = yaml.safe_load((pack.root / "manifest.yaml").read_text(encoding="utf-8"))
    manifest["data"] = "data/invalid/missing-key.ttl"
    (pack.root / "manifest.yaml").write_text(yaml.safe_dump(manifest), encoding="utf-8")
    with pytest.raises(PackError, match="breaks the rules"):
        update_expected(load_pack(pack.root))


def test_update_keeps_other_fields_of_a_bindings_fixture(tmp_path):
    pack = load_pack(create_pack(tmp_path / "demo"))
    expected = pack.root / "expected/all-records.json"
    expected.write_text('{"status": "supported", "bindings": []}', encoding="utf-8")
    assert update_expected(pack) == ["all-records"]
    updated = json.loads(expected.read_text(encoding="utf-8"))
    assert updated["status"] == "supported"
    assert len(updated["bindings"]) == 3


@pytest.mark.parametrize("key", ["record", "target", "missing", "owner team"])
def test_column_names_cannot_collide_with_query_variables(tmp_path, key):
    pack = _pack(tmp_path, f"{key},owner,note\na,Aurora,\nb,Borealis,x\n", links={"owner": "Team"})
    assert [len(_expected(pack, query_id)) for query_id in ("all-records", "by-owner", "missing-note")] == [2, 2, 1]
    assert [row["owner_Team"] for row in _expected(pack, "by-owner")] == ["Aurora", "Borealis"]


@pytest.mark.parametrize("separator", [",", ";", "\t"])
def test_separators_inside_quotes_do_not_confuse_detection(tmp_path, separator):
    pack = _pack(tmp_path, f'id{separator}"description; notes, tags; more"\na{separator}hello\n')
    assert (None, None, Literal("hello", datatype=XSD.string)) in Graph().parse(pack.root / "data/valid.ttl")


def test_a_ragged_comma_file_still_gets_a_clear_error(tmp_path):
    with pytest.raises(PackError, match="data row 2 has 2 cells; the header has 3"):
        _pack(tmp_path, "id,name,note\na,x,y\nb,z\n")


def test_details_question_reads_one_record_and_leaves_unknown_fields_out(tmp_path):
    pack = load_pack(create_pack(tmp_path / "demo"))
    assert run_named_query(pack, "record-details", inputs={"id": "reports"}) == [
        {"id": "reports", "name": "Reports", "launched": "2026-01-20"}
    ]
    assert run_named_query(pack, "with-owner", inputs={"owner": "Team Borealis"}) == [{"id": "search", "name": "Search API"}]


def test_input_questions_follow_the_key_type_and_self_links(tmp_path):
    pack = _pack(tmp_path, "number,manager\n7,\n8,7\n", class_name="Person", links={"manager": "Person"})
    assert run_named_query(pack, "record-details", inputs={"number": 8}) == [{"number": "8", "manager_Person": "7"}]
    assert run_named_query(pack, "with-manager", inputs={"manager": "7"}) == [{"number": "8"}]
    with pytest.raises(PackError, match="type integer"):
        run_named_query(pack, "with-manager", inputs={"manager": "seven"})
