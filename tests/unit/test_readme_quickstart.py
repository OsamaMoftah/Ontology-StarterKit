from pathlib import Path

import pytest

from scripts.verify_readme_quickstart import quickstart_steps

ROOT = Path(__file__).resolve().parents[2]


def test_quickstart_covers_install_tests_and_validation():
    commands = "".join(code for _, code in quickstart_steps((ROOT / "README.md").read_text(encoding="utf-8")))
    assert "pip install -e '.[dev]'" in commands
    assert "pytest" in commands
    assert "ontokit init" in commands
    assert "ontokit test" in commands
    assert "git clone" not in commands
    assert "graph_rag.py" not in commands


def test_quickstart_requires_the_section():
    with pytest.raises(ValueError, match="Quick Start"):
        quickstart_steps("# Title\n")
