"""Standards compliance map: which DEM elements cite which standard clauses."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from ..dem.store import DEMStore
from .registry import REGISTRY, StandardEntry


@dataclass
class ComplianceMap:
    by_standard: dict[str, list[tuple[str, str, str]]] = field(default_factory=dict)
    """standard_id -> list of (element_id, clause, intent)."""

    def to_markdown(self) -> str:
        lines = ["# Standards compliance map", ""]
        for std_id, refs in sorted(self.by_standard.items()):
            entry: StandardEntry | None = REGISTRY.get(std_id)
            title = entry.title if entry else std_id
            url = entry.url if entry else ""
            lines.append(f"## {std_id} — {title}")
            if url:
                lines.append(f"<{url}>")
            lines.append("")
            lines.append("| Element | Clause | Intent |")
            lines.append("| --- | --- | --- |")
            for elem_id, clause, intent in sorted(refs):
                lines.append(f"| `{elem_id}` | {clause} | {intent} |")
            lines.append("")
        return "\n".join(lines)


def build_compliance_map(store: DEMStore) -> ComplianceMap:
    cmap: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for elem in store.all():
        for sc in elem.standards:
            cmap[sc.standard_id].append((elem.id, sc.clause, sc.intent))
    return ComplianceMap(by_standard=dict(cmap))


__all__ = ["ComplianceMap", "build_compliance_map"]
