"""The glossary page, its pack and its CSV must agree, and site links must resolve."""
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys

import pytest
from rdflib.compare import isomorphic
from typer.testing import CliRunner

from ontology_starterkit.cli import app
from ontology_starterkit.scaffold import create_pack
from ontology_starterkit.validation import load_graph
from scripts.render_glossary import OUTPUT, render
from scripts.render_home_demo import OUTPUT as DEMO, render as render_demo
from scripts.site_hooks import REPOSITORY, missing_files, page_details, rewrite_links
from scripts.verify_lessons import matches, verify

ROOT = Path(__file__).resolve().parents[2]


def test_glossary_page_matches_the_pack():
    assert OUTPUT.read_text(encoding="utf-8") == render()


def test_home_page_shows_what_the_kit_answers():
    assert DEMO.read_text(encoding="utf-8") == render_demo()


def test_home_page_commands_work_on_the_table_beside_them(tmp_path, monkeypatch):
    """Someone who copies the table and the commands must see the same facts."""
    demo = json.loads(DEMO.read_text(encoding="utf-8"))
    monkeypatch.chdir(tmp_path)
    Path("services.csv").write_text("\n".join(",".join(row) for row in demo["table"]) + "\n", encoding="utf-8")
    home = (ROOT / "site_theme/home.html").read_text(encoding="utf-8")
    create = re.search(r"ontokit (init catalog --csv [^<]+)</code>", home)
    assert create and CliRunner().invoke(app, shlex.split(create[1])).exit_code == 0
    assert CliRunner().invoke(app, ["test", "catalog"]).exit_code == 0
    for item in demo["questions"]:
        result = CliRunner().invoke(app, shlex.split(item["command"])[1:])
        assert result.exit_code == 0, item["command"]
        assert [row["id"] for row in json.loads(result.stdout)["rows"]] == item["records"]


def test_every_page_has_its_own_search_title_and_description():
    details = page_details()
    nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8").partition("\nnav:")[2]
    assert set(details) == set(re.findall(r"[\w/-]+\.md", nav))
    for name in ("title", "description"):
        assert len({page[name] for page in details.values()}) == len(details)
    for path, page in details.items():
        assert len(page["title"]) <= 65, path
        assert 80 <= len(page["description"]) <= 160 and page["description"][-1] in ".?", path


def test_measured_results_match_the_pages():
    scores = subprocess.run([sys.executable, str(ROOT / "evals/agent-comparison/score.py")], capture_output=True, text=True, check=True).stdout
    page = (ROOT / "docs/questions/does-an-ontology-make-agents-more-accurate.md").read_text(encoding="utf-8")
    home = (ROOT / "site_theme/home.html").read_text(encoding="utf-8")
    shown = {"table": "The CSV files alone", "described": "The CSV files and a note on each column", "kit": "This kit"}
    for arm, label in shown.items():
        tally = re.search(rf"^{arm}: (\d+ of \d+) right, \d+ wrong, (\d+) invented", scores, re.MULTILINE)
        assert tally
        assert f"| {label} | {tally[1]} | {tally[2]} |" in page
        assert f"<dt>{label}</dt><dd>{tally[1]} right</dd>" in home


def test_every_command_in_the_lessons_prints_what_the_page_shows():
    assert verify() > 0


@pytest.mark.parametrize(
    ("expected", "actual", "same"),
    [("a\n...\nc", "a\nb\nb\nc\n", True), ("a\n...\nc", "a\nc", True), ("a\nc", "a\nb\nc", False), ("a.c", "abc", False)],
)
def test_output_comparison_only_skips_marked_lines(expected, actual, same):
    assert matches(expected, actual) is same


def test_glossary_pack_is_what_init_makes_from_its_csv(tmp_path):
    pack = ROOT / "examples/glossary"
    made = create_pack(
        tmp_path / "glossary", csv_path=pack / "glossary.csv", class_name="Term", key="term",
        links={"related": "Term"}, namespace="https://ontology-starterkit.dev/glossary/",
    )
    for name in ("data/valid.ttl", "ontology.ttl", "shapes.ttl"):
        assert isomorphic(load_graph(made / name), load_graph(pack / name)), name


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        ("[a](b.md#c)", "[a](b.md#c)"),
        ("[a](#c)", "[a](#c)"),
        ("[a](https://example.org/x)", "[a](https://example.org/x)"),
        ("[a](../../examples/hello-ontology/README.md#x)", f"[a]({REPOSITORY}/blob/main/examples/hello-ontology/README.md#x)"),
        ("[a](../../examples)", f"[a]({REPOSITORY}/tree/main/examples)"),
        ("[a](../consulting/README.md)", f"[a]({REPOSITORY}/blob/main/docs/consulting/README.md)"),
        ("![a](../../media/x.svg)", "![a](../media/x.svg)"),
        ("```\n[a](../../examples)\n```", "```\n[a](../../examples)\n```"),
    ],
)
def test_links_that_leave_the_site_go_to_github(link, expected):
    assert rewrite_links(link, "learn/a.md", {"learn/a.md", "learn/b.md"}) == expected


def test_links_to_missing_files_are_reported(tmp_path):
    (tmp_path / "learn").mkdir()
    (tmp_path / "learn/index.html").write_text("ok")
    (tmp_path / "index.html").write_text('<a href="learn/#x">a</a><a href="/kit/learn/">b</a><img src="gone.png"><a href="https://example.org/x">c</a>')
    assert missing_files(tmp_path, "/kit/") == ["index.html: gone.png"]
