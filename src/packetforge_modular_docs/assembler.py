"""Resolve `include::` directives to produce a flat output for an assembly."""
from __future__ import annotations

import re
from pathlib import Path

INCLUDE_RE = re.compile(r"^include::([^\[]+)\[(.*)\]\s*$", flags=re.MULTILINE)


def assemble(assembly_path: Path, root: Path | None = None) -> str:
    """Inline every `include::path[]` directive recursively into the body."""
    assembly_path = Path(assembly_path).resolve()
    base = (root or assembly_path.parent).resolve()
    visited: set[Path] = set()
    return _expand(assembly_path, base, visited)


def _expand(path: Path, base: Path, visited: set[Path]) -> str:
    if path in visited:
        return f"// recursion guard: {path}\n"
    visited.add(path)
    text = path.read_text(encoding="utf-8")

    def repl(m: re.Match) -> str:
        target = (path.parent / m.group(1).strip()).resolve()
        if not target.exists():
            # Try base-relative
            alt = (base / m.group(1).strip()).resolve()
            if alt.exists():
                target = alt
            else:
                return f"// missing include: {m.group(1)}\n"
        return _expand(target, base, visited)

    return INCLUDE_RE.sub(repl, text)


def to_markdown(adoc: str) -> str:
    """Crude AsciiDoc→Markdown for a flat preview when asciidoctor is absent."""
    out_lines: list[str] = []
    for line in adoc.splitlines():
        if line.startswith("="):
            level = len(line) - len(line.lstrip("="))
            title = line[level:].strip()
            out_lines.append("#" * level + " " + title)
        elif line.startswith(":") and line.endswith(":"):
            continue  # attribute-only line
        elif line.startswith("[id="):
            continue
        elif line.startswith("include::"):
            continue
        elif line.startswith("//"):
            continue
        else:
            out_lines.append(line)
    return "\n".join(out_lines)


__all__ = ["assemble", "to_markdown"]
