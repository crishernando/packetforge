"""Convert markdown to a modular AsciiDoc skeleton."""
from __future__ import annotations

import re
from pathlib import Path

from packetforge_modular_docs.converter.classifier import classify
from packetforge_modular_docs.models import ModuleType


def _slug(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").lower()
    return s


def md_to_adoc_text(text: str) -> str:
    """Crude markdown → AsciiDoc."""
    lines = []
    for ln in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", ln)
        if m:
            level = len(m.group(1))
            lines.append("=" * level + " " + m.group(2))
            continue
        # bold/italic
        ln2 = re.sub(r"\*\*(.+?)\*\*", r"*\1*", ln)
        ln2 = re.sub(r"`([^`]+)`", r"`\1`", ln2)
        lines.append(ln2)
    return "\n".join(lines)


def convert_markdown_file(src: Path, out_dir: Path) -> Path:
    text = src.read_text(encoding="utf-8")
    mtype, _conf = classify(text)
    prefix = {
        ModuleType.CONCEPT: "con",
        ModuleType.PROCEDURE: "proc",
        ModuleType.REFERENCE: "ref",
    }[mtype]
    slug = _slug(src.stem)
    sub = {
        ModuleType.CONCEPT: "concepts",
        ModuleType.PROCEDURE: "procedures",
        ModuleType.REFERENCE: "references",
    }[mtype]
    target_dir = out_dir / "modules" / sub
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{prefix}-{slug}.adoc"

    body = md_to_adoc_text(text)
    title = slug.replace("-", " ").capitalize()
    rendered = (
        f":_mod-docs-content-type: {mtype.value.upper()}\n"
        f'[id="{slug}_{{context}}"]\n'
        f"= {title}\n\n"
        f"{body.strip()}\n"
    )
    target.write_text(rendered, encoding="utf-8")
    return target


def convert_markdown_dir(src: Path, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for f in sorted(src.rglob("*.md")):
        if f.name.startswith("_"):
            continue
        written.append(convert_markdown_file(f, out))
    return written


__all__ = ["md_to_adoc_text", "convert_markdown_file", "convert_markdown_dir"]
