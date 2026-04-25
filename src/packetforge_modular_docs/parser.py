"""Parse a `.adoc` file into one of our model objects.

The parser is intentionally permissive — it doesn't try to fully tokenise
AsciiDoc. It extracts only what the linter and assembler need:

* file-prefix-based or attribute-based type detection
* the `[id="..."]` attribute line
* the H1 title (`= Title`)
* every section heading (`== Section`, `=== Subsection`)
* every `include::file[...]` directive
* every top-level `:attr-name: value` attribute
* `:context:` for assemblies
"""
from __future__ import annotations

import re
from pathlib import Path

from packetforge_modular_docs.models import (
    Assembly,
    Module,
    ModuleType,
    Snippet,
    detect_type_from_attribute,
    detect_type_from_filename,
    is_assembly_file,
    is_module_file,
    is_snippet_file,
)

ID_LINE_RE = re.compile(r'^\[id="([^"]+)"\]\s*$')
H1_RE = re.compile(r"^=\s+(.+?)\s*$")
HEADING_RE = re.compile(r"^(={2,6})\s+(.+?)\s*$")
INCLUDE_RE = re.compile(r"^include::([^\[]+)\[(.*)\]\s*$")
ATTR_RE = re.compile(r"^:([A-Za-z0-9_\-]+):\s*(.*?)\s*$")


def _parse_common(path: Path, text: str) -> tuple[
    str | None, str | None, list[tuple[int, str]], list[str], dict[str, str]
]:
    module_id: str | None = None
    title: str | None = None
    headings: list[tuple[int, str]] = []
    includes: list[str] = []
    attributes: dict[str, str] = {}

    seen_h1 = False
    for line in text.splitlines():
        m = ID_LINE_RE.match(line)
        if m:
            module_id = m.group(1)
            continue
        m = H1_RE.match(line)
        if m and not seen_h1:
            title = m.group(1).strip()
            seen_h1 = True
            headings.append((1, title))
            continue
        m = HEADING_RE.match(line)
        if m:
            level = len(m.group(1))
            headings.append((level, m.group(2).strip()))
            continue
        m = INCLUDE_RE.match(line)
        if m:
            includes.append(m.group(1).strip())
            continue
        m = ATTR_RE.match(line)
        if m:
            attributes[m.group(1)] = m.group(2)
            continue
    return module_id, title, headings, includes, attributes


def parse_file(path: Path) -> Module | Assembly | Snippet:
    text = path.read_text(encoding="utf-8")
    return parse_text(path, text)


def parse_text(path: Path, text: str) -> Module | Assembly | Snippet:
    module_id, title, headings, includes, attributes = _parse_common(path, text)

    detected = detect_type_from_filename(path)
    if detected is None:
        detected = detect_type_from_attribute(attributes)

    if is_snippet_file(path) or detected is ModuleType.SNIPPET:
        return Snippet(path=path, raw=text)

    if is_assembly_file(path) or detected is ModuleType.ASSEMBLY:
        return Assembly(
            path=path,
            title=title,
            module_id=module_id,
            headings=headings,
            context=attributes.get("context"),
            includes=includes,
            attributes=attributes,
            raw=text,
        )

    if detected is None and is_module_file(path):
        # File looks like a module but type indeterminate — default to CONCEPT
        # so downstream linting can flag it.
        detected = ModuleType.CONCEPT

    if detected is None:
        # Unknown — return a Module with no type hint; the linter will flag it.
        detected = ModuleType.CONCEPT

    return Module(
        path=path,
        type=detected,
        module_id=module_id,
        title=title,
        headings=headings,
        includes=includes,
        attributes=attributes,
        raw=text,
    )


__all__ = ["parse_file", "parse_text"]
