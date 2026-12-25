"""Score the recorded answers in results/ against questions.json.

``right``     the exact answer, or "not in the data" when it is not there
``invented``  an answer to a question the data cannot answer
``missed``    "not in the data" when the answer is there
``wrong``     any other answer
"""

from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def grade(expected: list[str] | None, given: dict[str, object]) -> str:
    if given["status"] == "not_in_data":
        return "right" if expected is None else "missed"
    if expected is None:
        return "invented"
    answer = given["answer"]
    values = {str(value).strip() for value in (answer if isinstance(answer, list) else [answer])}
    return "right" if values == set(expected) or _same_number(values, expected) else "wrong"


def _same_number(values: set[str], expected: list[str]) -> bool:
    """Accept 39.9 for a price of 39.90, but never 417 for article 00417."""
    if len(values) != 1 or len(expected) != 1 or "." not in expected[0]:
        return False
    try:
        return float(values.pop()) == float(expected[0])
    except ValueError:
        return False


def score() -> dict[str, dict[str, Counter[str]]]:
    """Return a tally for each run, grouped by what the agent was given."""
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    tallies: dict[str, dict[str, Counter[str]]] = defaultdict(dict)
    for path in sorted((HERE / "results").glob("*.json")):
        given = json.loads(path.read_text(encoding="utf-8"))
        arm, _, run = path.stem.rpartition("-")
        tallies[arm][run] = Counter(grade(question["answer"], given[str(question["number"])]) for question in questions)
    return tallies


def main() -> None:
    for arm, runs in score().items():
        total = sum(runs.values(), Counter())
        print(f"{arm}: {total['right']} of {sum(total.values())} right, {total['wrong']} wrong, {total['invented']} invented, {total['missed']} missed")
        for run, tally in runs.items():
            print(f"  run {run}: {tally['right']} right")


if __name__ == "__main__":
    main()
