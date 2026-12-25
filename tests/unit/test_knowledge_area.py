"""The glossary page, its pack and its CSV must agree, and site links must resolve."""
from pathlib import Path

import pytest
from rdflib.compare import isomorphic

from ontology_starterkit.scaffold import create_pack
from ontology_starterkit.validation import load_graph
from scripts.render_glossary import OUTPUT, render
from scripts.render_home_demo import OUTPUT as DEMO, render as render_demo
from scripts.site_hooks import REPOSITORY, missing_files, rewrite_links, summary
from scripts.verify_lessons import matches, verify

ROOT = Path(__file__).resolve().parents[2]


def test_glossary_page_matches_the_pack():
    assert OUTPUT.read_text(encoding="utf-8") == render()


def test_home_page_shows_what_the_kit_answers():
    assert DEMO.read_text(encoding="utf-8") == render_demo()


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


def test_summary_is_plain_text_without_quotes_that_break_html():
    assert summary('# Title\n\n![x](y.png)\n\nAn `agent` asks "why" in [a page](b.md).\n') == "An agent asks 'why' in a page."


def test_links_to_missing_files_are_reported(tmp_path):
    (tmp_path / "learn").mkdir()
    (tmp_path / "learn/index.html").write_text("ok")
    (tmp_path / "index.html").write_text('<a href="learn/#x">a</a><a href="/kit/learn/">b</a><img src="gone.png"><a href="https://example.org/x">c</a>')
    assert missing_files(tmp_path, "/kit/") == ["index.html: gone.png"]
