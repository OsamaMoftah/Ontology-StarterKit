"""Record the table and the real answers for the demo on the site's home page."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import tempfile

from ontology_starterkit.answers import answer_question
from ontology_starterkit.packs import load_pack
from ontology_starterkit.scaffold import STARTER_CSV, create_pack


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "site_theme/demo.json"
# Each question, the reply written for the page, and the query that backs it.
QUESTIONS = (
    ("Who owns the Payments API?", "Team Aurora.", "record-details", {"id": "payments"}),
    ("Who owns Reports?", "The data doesn't say.", "record-details", {"id": "reports"}),
    ("What does Team Borealis own?", "The Search API.", "with-owner", {"owner": "Team Borealis"}),
    ("Which services have no owner?", "One: Reports.", "missing-owner", {}),
)


def _short(term: str) -> str:
    """Drop the namespace, as a reader would when saying the statement aloud."""
    return term.rsplit("/", 1)[-1].rsplit("#", 1)[-1].replace("%20", " ")


def render() -> str:
    with tempfile.TemporaryDirectory(prefix="ontokit-demo-") as directory:
        source = Path(directory) / "services.csv"
        source.write_text(STARTER_CSV, encoding="utf-8")
        pack = load_pack(create_pack(Path(directory) / "catalog", csv_path=source, class_name="Service", links={"owner": "Team"}))
        items = []
        for question, reply, query_id, inputs in QUESTIONS:
            answer = answer_question(pack, query_id, inputs)
            given = "".join(f' --input {name}={json.dumps(value) if " " in value else value}' for name, value in inputs.items())
            items.append({
                "question": question,
                "reply": reply,
                "command": f"ontokit query catalog {query_id}{given} --evidence",
                "records": [row["id"] for row in answer["rows"]],
                "row": answer["rows"][0],
                "evidence": [[_short(term) for term in statement] for statement in sorted(answer["evidence"][0], key=lambda item: ("Team/" in item[0], not item[1].endswith("#type"), item))],
                "notes": answer["notes"],
            })
    table = list(csv.reader(STARTER_CSV.splitlines()))
    return json.dumps({"table": table, "questions": items}, indent=2, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    OUTPUT.write_text(render(), encoding="utf-8")
