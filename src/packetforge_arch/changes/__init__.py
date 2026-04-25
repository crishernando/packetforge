"""Four-zone change-impact engine."""

from .impact import ChangeRecord, ImpactReport, ImpactZone, classify_changes
from .propagation import propagate
from .ci_integration import emit_github_annotations

__all__ = [
    "ChangeRecord",
    "ImpactReport",
    "ImpactZone",
    "classify_changes",
    "propagate",
    "emit_github_annotations",
]
