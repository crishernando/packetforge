"""Suggest assembly groupings for orphan modules."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from packetforge_modular_docs.recomposer.audit import audit


def suggest_groupings(root: Path) -> dict[str, list[str]]:
    """Cluster orphan modules by directory + topical-prefix overlap."""
    report = audit(root)
    suggestions: dict[str, list[str]] = defaultdict(list)
    for orph in report.orphans:
        p = Path(orph)
        # bucket by parent dir
        bucket = str(p.parent)
        suggestions[bucket].append(orph)
    return dict(suggestions)


__all__ = ["suggest_groupings"]
