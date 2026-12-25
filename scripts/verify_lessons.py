"""Run the lessons in order and compare each output with what the page shows.

A ``bash`` block is run. A ``text`` or ``json`` block right after it is the
expected output, where a line of ``...`` stands for any number of lines. HTML
comments, which readers do not see, cover what a page asks them to do by hand:

- ``<!-- skip -->`` before a block: do not run it
- ``<!-- fails -->`` before a block: the command must fail
- ``<!-- write -->`` or ``<!-- append -->`` before a block: save it under its title
- ``<!-- run: ... -->``: run this command
"""

from __future__ import annotations

from collections.abc import Iterator
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
LESSONS = (
    "learn/when-do-you-need-an-ontology.md",
    "learn/classes-instances-relations.md",
    "learn/competency-questions.md",
    "learn/owl-versus-shacl.md",
    "learn/evidence-and-unknowns.md",
    "learn/use-your-own-data.md",
    "learn/rdf-identifiers.md",
    "questions/ontology-vs-knowledge-graph.md",
    "questions/connect-an-ontology-to-claude-with-mcp.md",
)
_PART = re.compile(
    r"^<!-- (?P<directive>skip|fails|write|append|run: (?P<command>.+?)) -->$"
    r"|^```(?P<language>\w+)(?P<info>[^\n]*)\n(?P<body>.*?)^```$",
    re.MULTILINE | re.DOTALL,
)


def matches(expected: str, actual: str) -> bool:
    """Compare text, where a line of ``...`` stands for any lines."""
    parts = [re.escape(line) if line != "..." else None for line in expected.strip("\n").split("\n")]
    pattern = "".join(r"(?:.*\n)*?" if part is None else part + r"\n" for part in parts)
    return re.fullmatch(pattern, actual.strip("\n") + "\n") is not None


def steps(page: str) -> Iterator[tuple[str, str, str, str | None]]:
    """Yield ``(action, text, info, expected output)``."""
    parts = list(_PART.finditer(page))
    directive = ""
    for index, part in enumerate(parts):
        if part["directive"]:
            if part["command"]:
                yield "run", part["command"], "", None
            else:
                directive = part["directive"]
            continue
        if directive in {"write", "append"}:
            title = re.search(r'title="([^"]+)"', part["info"])
            if title is None:
                raise ValueError(f"a block to {directive} needs a title")
            yield directive, part["body"], title[1], None
        elif part["language"] == "bash" and directive != "skip":
            following = parts[index + 1] if index + 1 < len(parts) else None
            shown = following and following["language"] in {"text", "json"} and not page[part.end():following.start()].strip()
            yield "run", part["body"], directive, following["body"] if following and shown else None
        directive = ""


def verify(root: Path = ROOT) -> int:
    """Run every lesson and return the number of commands; raise on a difference."""
    count = 0
    environment = {**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}", "NO_COLOR": "1", "COLUMNS": "200"}
    with tempfile.TemporaryDirectory(prefix="ontokit-lessons-") as directory:
        folder = Path(directory)
        shutil.copytree(root / "examples", folder / "examples")
        for lesson in LESSONS:
            for action, text, info, expected in steps((root / "docs" / lesson).read_text(encoding="utf-8")):
                if action != "run":
                    with (folder / info).open("a" if action == "append" else "w", encoding="utf-8") as file:
                        file.write(text)
                    continue
                result = subprocess.run(["bash", "-euo", "pipefail", "-c", text], cwd=folder, env=environment, capture_output=True, text=True)
                count += 1
                if (result.returncode != 0) != (info == "fails"):
                    raise RuntimeError(f"{lesson}: exit code {result.returncode} from:\n{text}\n{result.stdout}{result.stderr}")
                if expected is not None and not matches(expected, result.stdout):
                    raise RuntimeError(f"{lesson}: the page shows different output for:\n{text}\n{result.stdout}")
    return count


if __name__ == "__main__":
    print(f"{verify()} commands ran and matched the pages")
