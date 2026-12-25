"""MkDocs hooks: keep one set of Markdown files working on GitHub and the site."""

from __future__ import annotations

from pathlib import Path
import posixpath
import re
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/OsamaMoftah/Ontology-StarterKit"
RAW = "https://raw.githubusercontent.com/OsamaMoftah/Ontology-StarterKit/main"
_LINK = re.compile(r"(?P<image>!?)\[(?P<text>[^]]*)\]\((?P<target>[^)\s]+)\)")
_FENCE = re.compile(r"(^```.*?^```$)", re.MULTILINE | re.DOTALL)


def rewrite_links(markdown: str, page: str, published: set[str]) -> str:
    """Point links that leave the site at the same file on GitHub.

    ``page`` and ``published`` are paths relative to ``docs``.
    """

    def replace(match: re.Match[str]) -> str:
        path, hash_mark, anchor = match["target"].partition("#")
        if not path or "://" in path or path.startswith("mailto:"):
            return match[0]
        target = posixpath.normpath(posixpath.join("docs", posixpath.dirname(page), path))
        if target.startswith("docs/") and target.removeprefix("docs/") in published:
            return match[0]
        if match["image"]:
            url = f"{RAW}/{target}"
        else:
            url = f"{REPOSITORY}/{'tree' if (ROOT / target).is_dir() else 'blob'}/main/{target}{hash_mark}{anchor}"
        return f"{match['image']}[{match['text']}]({url})"

    return "".join(part if part.startswith("```") else _LINK.sub(replace, part) for part in _FENCE.split(markdown))


def summary(markdown: str) -> str:
    """Return the first paragraph as plain text, for search results."""
    for block in re.split(r"\n\s*\n", _FENCE.sub("", markdown)):
        text = " ".join(block.split())
        if text and not re.match(r"[#!\[|>\-]|\d+\.|Run ", text):
            plain = re.sub(r"[`*]", "", _LINK.sub(lambda match: match["text"], text))
            plain = plain.replace('"', "'")  # the theme puts this in an HTML attribute unescaped
            return plain if len(plain) <= 160 else plain[:157].rsplit(" ", 1)[0] + "..."
    return ""


def on_page_markdown(markdown: str, page: Any, config: Any, files: Any) -> str:
    description = summary(markdown)
    if description:
        page.meta.setdefault("description", description)
    published = {file.src_uri for file in files if file.inclusion.is_included()}
    return rewrite_links(markdown, page.file.src_uri, published)
