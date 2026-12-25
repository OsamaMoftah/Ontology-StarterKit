import json
from pathlib import Path

from typer.testing import CliRunner

from ontology_starterkit.cli import app


ROOT = Path(__file__).resolve().parents[2]
runner = CliRunner()


def test_cli_lists_packs():
    result = runner.invoke(app, ["packs"])
    assert result.exit_code == 0
    assert "hello-ontology" in result.stdout


def test_cli_validates_and_queries_pack():
    path = str(ROOT / "examples/hello-ontology")
    validated = runner.invoke(app, ["validate", path])
    assert validated.exit_code == 0
    assert json.loads(validated.stdout)["status"] == "valid"
    queried = runner.invoke(app, ["query", path, "manager"])
    assert queried.exit_code == 0
    assert "Maya Chen" in queried.stdout


def test_cli_evaluates_pack():
    result = runner.invoke(app, ["eval", str(ROOT / "examples/hello-ontology"), "manager"])
    assert result.exit_code == 0
    assert json.loads(result.stdout)["passed"] is True


def test_cli_validation_and_eval_fail_with_nonzero_status(tmp_path):
    invalid_pack = tmp_path / "hello-ontology"
    import shutil
    shutil.copytree(ROOT / "examples/hello-ontology", invalid_pack)
    (invalid_pack / "data.ttl").write_text((invalid_pack / "data/valid.ttl").read_text())
    invalid_pack.joinpath("manifest.yaml").write_text(
        (invalid_pack / "manifest.yaml").read_text().replace("data/valid.ttl", "data/invalid/missing-name.ttl")
    )
    validated = runner.invoke(app, ["validate", str(invalid_pack)])
    assert validated.exit_code != 0

    expected = invalid_pack / "expected/manager.json"
    expected.write_text('[{"person": "https://ontology-starterkit.dev/hello/maya", "personName": "Maya Chen"}]')
    evaluated = runner.invoke(app, ["eval", str(invalid_pack), "manager"])
    assert evaluated.exit_code != 0


def test_cli_creates_and_tests_a_pack_from_csv(tmp_path):
    source = tmp_path / "service.csv"
    source.write_text("id,owner\npayments,Aurora\n", encoding="utf-8")
    target = tmp_path / "catalog"
    created = runner.invoke(app, ["init", str(target), "--csv", str(source), "--link", "owner=Team"])
    assert created.exit_code == 0
    assert "by-owner" in created.stdout
    tested = runner.invoke(app, ["test", str(target), "--json"])
    assert tested.exit_code == 0
    assert json.loads(tested.stdout)["passed"] is True
    (target / "expected/by-owner.json").write_text("[]")
    broken = runner.invoke(app, ["test", str(target)])
    assert broken.exit_code == 1
    assert "FAIL  question by-owner" in broken.stdout


def test_cli_tests_every_pack_in_a_directory():
    result = runner.invoke(app, ["test", str(ROOT / "examples")])
    assert result.exit_code == 0
    assert "0 failed" in result.stdout


def test_cli_reports_bad_links_and_missing_packs(tmp_path):
    assert runner.invoke(app, ["init", str(tmp_path / "demo"), "--link", "owner"]).exit_code == 2
    assert runner.invoke(app, ["test", str(tmp_path)]).exit_code == 2
    assert runner.invoke(app, ["serve", str(tmp_path)]).exit_code == 2


def test_cli_finds_a_named_example_from_any_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "examples").mkdir()
    assert runner.invoke(app, ["test", "hello-ontology"]).exit_code == 0


def test_cli_asks_a_question_with_an_input_and_shows_evidence():
    path = str(ROOT / "examples/hello-ontology")
    asked = runner.invoke(app, ["query", path, "project-manager", "--input", "project=Alpha Project", "--evidence"])
    assert asked.exit_code == 0
    answer = json.loads(asked.stdout)
    assert answer["rows"][0]["personName"] == "Maya Chen"
    assert any("manages" in statement[1] for statement in answer["evidence"][0])
    assert runner.invoke(app, ["query", path, "project-manager"]).exit_code == 2
    assert runner.invoke(app, ["query", path, "project-manager", "--input", "project"]).exit_code == 2
