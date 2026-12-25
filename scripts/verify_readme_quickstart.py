"""Run the README Quick Start commands exactly as written, in a clean clone.

Steps that need services or credentials (the optional KG-RAG example) and the
clone step itself are skipped. Everything else must succeed, so the README
cannot drift away from what a new visitor experiences.
"""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SKIPPED_HEADINGS = ("clone the repository", "optional")
_STEP = re.compile(r"^### (?P<title>.+?)\n(?P<body>.*?)(?=^#{2,3} |\Z)", re.MULTILINE | re.DOTALL)
_BASH = re.compile(r"^```bash\n(?P<code>.*?)^```", re.MULTILINE | re.DOTALL)


def quickstart_steps(readme: str) -> list[tuple[str, str]]:
    """Return ``(title, commands)`` for each runnable Quick Start step."""
    _, marker, section = readme.partition("\n## Quick Start\n")
    if not marker:
        raise ValueError("README has no '## Quick Start' section")
    section = re.split(r"^## ", section, maxsplit=1, flags=re.MULTILINE)[0]
    steps = [
        (match["title"], "".join(block["code"] for block in _BASH.finditer(match["body"])))
        for match in _STEP.finditer(section)
        if not any(skipped in match["title"].lower() for skipped in SKIPPED_HEADINGS)
    ]
    if not steps or not all(commands for _, commands in steps):
        raise ValueError("every Quick Start step needs a bash block")
    return steps


def main() -> None:
    steps = quickstart_steps((ROOT / "README.md").read_text(encoding="utf-8"))
    script = "\n".join(f"echo '== {title}'\n{commands}" for title, commands in steps)
    with tempfile.TemporaryDirectory(prefix="ontokit-quickstart-") as directory:
        clone = Path(directory) / "Ontology-StarterKit"
        subprocess.run(["git", "clone", "--quiet", str(ROOT), str(clone)], check=True)
        subprocess.run(["bash", "-euo", "pipefail", "-c", script], cwd=clone, check=True)


if __name__ == "__main__":
    main()
