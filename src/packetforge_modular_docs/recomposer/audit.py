"""Audit: orphan detection, broken xrefs, recomposability report."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

from packetforge_modular_docs.recomposer.graph import build_graph


@dataclass
class AuditReport:
    orphans: list[str] = field(default_factory=list)
    broken_xrefs: list[tuple[str, str]] = field(default_factory=list)
    most_reused: list[tuple[str, int]] = field(default_factory=list)
    total_modules: int = 0
    total_assemblies: int = 0
    total_snippets: int = 0

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def passed(self) -> bool:
        return not self.orphans and not self.broken_xrefs


XREF_RE = re.compile(r"xref:([A-Za-z0-9_\-]+)(?:_[A-Za-z0-9_\-]+)?\[(.*?)\]")


def audit(root: Path) -> AuditReport:
    root = Path(root).resolve()
    g = build_graph(root)
    rev: dict[str, int] = {}
    referenced: set[str] = set()
    for a, b in g.edges:
        referenced.add(b)
        rev[b] = rev.get(b, 0) + 1
    orphans: list[str] = []
    for key, attrs in g.nodes.items():
        if attrs.get("type") in ("concept", "procedure", "reference") and key not in referenced:
            orphans.append(key)
    most_reused = sorted(rev.items(), key=lambda kv: -kv[1])[:5]

    # Broken xrefs: scan raw content for xref:... that doesn't resolve to any
    # module ID stem.
    broken: list[tuple[str, str]] = []
    valid_stems = set()
    for key, attrs in g.nodes.items():
        stem = Path(key).stem
        for prefix in ("con-", "con_", "proc-", "proc_", "ref-", "ref_",
                       "assembly-", "assembly_"):
            if stem.lower().startswith(prefix):
                stem = stem[len(prefix):]
                break
        valid_stems.add(stem)
    for key in g.nodes:
        try:
            text = (root / key).read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        for m in XREF_RE.finditer(text):
            target = m.group(1)
            if target not in valid_stems:
                broken.append((key, target))

    types = [attrs.get("type") for attrs in g.nodes.values()]
    return AuditReport(
        orphans=sorted(orphans),
        broken_xrefs=broken,
        most_reused=most_reused,
        total_modules=sum(1 for t in types if t in ("concept", "procedure", "reference")),
        total_assemblies=sum(1 for t in types if t == "assembly"),
        total_snippets=sum(1 for t in types if t == "snippet"),
    )


__all__ = ["audit", "AuditReport"]
