"""GitHub/GitLab-friendly CI outputs for the impact engine."""

from __future__ import annotations

from .impact import ImpactReport, ImpactZone


def emit_github_annotations(report: ImpactReport) -> str:
    """Emit GitHub Actions ``::warning::`` and ``::notice::`` lines.

    Zone B/D produce ``::warning::`` (CI gates can fail on warnings).
    Zone A/C produce ``::notice::``.
    """
    lines: list[str] = []
    for c in report.changes:
        kind = "warning" if c.zone in (ImpactZone.B, ImpactZone.D) else "notice"
        title = f"{c.element_kind} {c.element_id} → Zone {c.zone.value}"
        msg = c.rationale or c.change_kind.value
        lines.append(f"::{kind} title={title}::{msg}")
    return "\n".join(lines)


def emit_issue_stub(report: ImpactReport) -> str:
    """Generate a markdown issue body summarising Zone D changes for ECO triage."""
    z = report.by_zone()["D"]
    if not z:
        return "_(no Zone D changes — no ECO required)_\n"
    lines = ["# Engineering Change Order — proposed", ""]
    for c in z:
        lines.append(f"- `{c.element_id}` ({c.element_kind}): {c.change_kind.value} — {c.rationale}")
    return "\n".join(lines) + "\n"


__all__ = ["emit_github_annotations", "emit_issue_stub"]
