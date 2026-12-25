"""MkDocs hooks: keep one set of Markdown files working on GitHub and the site."""

from __future__ import annotations

import json
from pathlib import Path
import posixpath
import re
from typing import Any
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/OsamaMoftah/Ontology-StarterKit"
_LINK = re.compile(r"(?P<image>!?)\[(?P<text>[^]]*)\]\((?P<target>[^)\s]+)\)")
_FENCE = re.compile(r"(^```.*?^```$)", re.MULTILINE | re.DOTALL)


def rewrite_links(markdown: str, page: str, published: set[str]) -> str:
    """Point links that leave the site at the same file on GitHub.

    Images from ``media`` are copied into the site, so they stay in place.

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
            url = posixpath.relpath(target, posixpath.dirname(page) or ".")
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


def on_files(files: Any, config: Any) -> Any:
    from mkdocs.structure.files import File

    hero = ROOT / "media/hero/readme-hero.png"  # the picture shown when someone shares a link
    files.append(File.generated(config, hero.relative_to(ROOT).as_posix(), abs_src_path=str(hero)))
    return files


def on_env(env: Any, config: Any, files: Any) -> Any:
    """Give the home page the answers recorded by scripts/render_home_demo.py."""
    env.globals["demo"] = json.loads((ROOT / "site_theme/demo.json").read_text(encoding="utf-8"))
    return env


def on_page_markdown(markdown: str, page: Any, config: Any, files: Any) -> str:
    description = summary(markdown)
    if description:
        page.meta.setdefault("description", description)
    published = {file.src_uri for file in files if file.inclusion.is_included()}
    return rewrite_links(markdown, page.file.src_uri, published)


def missing_files(site: Path, base: str) -> list[str]:
    """List local links, images, styles and scripts that point at nothing.

    MkDocs checks Markdown links only, so this also covers the home page
    template and the theme. ``base`` is the path the site is served under.
    """
    missing = []
    for page in sorted(site.rglob("*.html")):
        for target in re.findall(r'(?:href|src)="([^"#?]+)', page.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:|//", target):
                continue
            path = site / target.removeprefix(base) if target.startswith("/") else page.parent / target
            if not (path / "index.html" if path.is_dir() else path).is_file():
                missing.append(f"{page.relative_to(site)}: {target}")
    return missing


def on_post_build(config: Any) -> None:
    from mkdocs.exceptions import PluginError

    missing = missing_files(Path(config.site_dir), urlsplit(config.site_url).path)
    if missing:
        raise PluginError("missing files:\n" + "\n".join(missing))
