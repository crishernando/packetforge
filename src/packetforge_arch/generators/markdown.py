"""Common helpers for rendering Mermaid + tables + sections to markdown."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

DEM_BEGIN = "<!-- DEM:BEGIN {section} -->"
DEM_END = "<!-- DEM:END {section} -->"


def render_markdown(blocks: Iterable[str]) -> str:
    """Concatenate markdown blocks separated by blank lines."""
    out = []
    for b in blocks:
        b = b.strip("\n")
        if b:
            out.append(b)
    return "\n\n".join(out) + "\n"


def fence_section(section_id: str, body: str) -> str:
    """Wrap a body of markdown in DEM:BEGIN/END fences for safe regeneration."""
    return f"{DEM_BEGIN.format(section=section_id)}\n{body.rstrip()}\n{DEM_END.format(section=section_id)}\n"


def update_fenced_section(existing: str, section_id: str, new_body: str) -> str:
    """Replace the content between DEM:BEGIN/END fences for ``section_id``.

    If the fences are missing, they are appended at the end of ``existing``.
    """
    begin = DEM_BEGIN.format(section=section_id)
    end = DEM_END.format(section=section_id)
    if begin in existing and end in existing:
        before, _, rest = existing.partition(begin)
        _, _, after = rest.partition(end)
        return before + fence_section(section_id, new_body) + after
    appended = existing.rstrip() + "\n\n" + fence_section(section_id, new_body)
    return appended


def write_artifact(out_dir: Path, name: str, content: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / name
    target.write_text(content, encoding="utf-8")
    return target


__all__ = [
    "render_markdown",
    "fence_section",
    "update_fenced_section",
    "write_artifact",
    "DEM_BEGIN",
    "DEM_END",
]
