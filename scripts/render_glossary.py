"""Write docs/glossary.md from the glossary pack, using the pack's own questions."""

from __future__ import annotations

from pathlib import Path

from ontology_starterkit.packs import load_pack
from ontology_starterkit.validation import run_named_query


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs/glossary.md"
INTRO = """# Glossary of ontology terms

Short definitions of the words used in ontology and knowledge graph work, each with an example. The page is generated from an [ontology pack](../examples/glossary/README.md), so an AI agent can look up the same definitions.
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
