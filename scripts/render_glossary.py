"""Write docs/glossary.md from the glossary pack, using the pack's own questions."""

from __future__ import annotations

from pathlib import Path

from ontology_starterkit.packs import load_pack
from ontology_starterkit.validation import run_named_query


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/glossary.md"
INTRO = """# Glossary of ontology terms

Plain definitions of the words you'll meet, each with an example.

This page is an ontology too. We put the terms in a CSV, ran `ontokit init` on it, and generated what you're reading from the result. You can [connect it to Claude](questions/connect-an-ontology-to-claude-with-mcp.md) and ask about any term, or [see how it's made](../examples/glossary/README.md).
"""


def render(root: Path = ROOT) -> str:
    pack = load_pack(root / "examples/glossary")
    parts = [INTRO]
    for listed in run_named_query(pack, "all-records"):
        term = run_named_query(pack, "record-details", inputs={"term": listed["term"]})[0]
        related = term["related_Term"]
        links = f"Related: [{related}](#{related.lower().replace(' ', '-')})."
        if "source" in term:
            links += f" Source: <{term['source']}>"
        parts.append(f"## {term['term']}\n\n{term['definition']}\n\nExample: {term['example']}\n\n{links}\n")
    return "\n".join(parts)


if __name__ == "__main__":
    OUTPUT.write_text(render(), encoding="utf-8")
