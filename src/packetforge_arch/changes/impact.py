"""Change-impact classifier — four zones (A/B/C/D)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

import yaml

from ..dem.enums import ChangeKind


class ImpactZone(str, Enum):
    A = "A"  # auto-regenerate
    B = "B"  # regenerate sections, flag for review
    C = "C"  # notify only
    D = "D"  # formal ECO required


@dataclass
class ChangeRecord:
    element_id: str
    element_kind: str
    change_kind: ChangeKind
    zone: ImpactZone = ImpactZone.A
    rationale: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "element_id": self.element_id,
            "element_kind": self.element_kind,
            "change_kind": self.change_kind.value,
            "zone": self.zone.value,
            "rationale": self.rationale,
        }


@dataclass
class ImpactReport:
    head: str = "HEAD"
    base: str = "main"
    changes: list[ChangeRecord] = field(default_factory=list)

    def by_zone(self) -> dict[str, list[ChangeRecord]]:
        out: dict[str, list[ChangeRecord]] = {z.value: [] for z in ImpactZone}
        for c in self.changes:
            out[c.zone.value].append(c)
        return out

    def to_markdown(self) -> str:
        z = self.by_zone()
        lines = [
            f"# Change-impact report ({self.base}…{self.head})",
            "",
            f"Total changes: **{len(self.changes)}**",
            "",
        ]
        descriptions = {
            "A": "Zone A — auto-regenerate (artifacts will be re-emitted by CI)",
            "B": "Zone B — section regenerate + flag for review",
            "C": "Zone C — notification only (author + impacted artifact)",
            "D": "Zone D — formal Engineering Change Order (ECO) required",
        }
        for zid in ("A", "B", "C", "D"):
            lines.append(f"## {descriptions[zid]} — {len(z[zid])} change(s)\n")
            if not z[zid]:
                lines.append("_(none)_\n")
                continue
            lines.append("| Element | Kind | Change | Rationale |")
            lines.append("| --- | --- | --- | --- |")
            for c in z[zid]:
                lines.append(
                    f"| `{c.element_id}` | {c.element_kind} | "
                    f"{c.change_kind.value} | {c.rationale} |"
                )
            lines.append("")
            if zid == "D":
                lines.append("### ECN form (prefilled)\n")
                for c in z[zid]:
                    lines.append(
                        f"#### ECN-{c.element_id}\n\n"
                        f"- Element: `{c.element_id}` ({c.element_kind})\n"
                        f"- Change kind: {c.change_kind.value}\n"
                        f"- Rationale: {c.rationale}\n"
                        f"- Status: **draft — pending CCB approval**\n"
                    )
        return "\n".join(lines)

    def to_json(self) -> str:
        return json.dumps(
            {
                "base": self.base,
                "head": self.head,
                "by_zone": {k: [c.to_dict() for c in v] for k, v in self.by_zone().items()},
            },
            indent=2,
        )


# ---------------------------------------------------------------------------
# Default rules
# ---------------------------------------------------------------------------


DEFAULT_ZONE_RULES: dict[tuple[str, str], ImpactZone] = {
    # SafetyFunction: any change is high-impact.
    ("SafetyFunction", "ADDED"): ImpactZone.D,
    ("SafetyFunction", "REMOVED"): ImpactZone.D,
    ("SafetyFunction", "MODIFIED"): ImpactZone.D,
    ("Hazard", "ADDED"): ImpactZone.D,
    ("Hazard", "REMOVED"): ImpactZone.D,
    ("Hazard", "MODIFIED"): ImpactZone.B,
    # Requirements: review needed.
    ("Requirement", "ADDED"): ImpactZone.B,
    ("Requirement", "MODIFIED"): ImpactZone.B,
    ("Requirement", "REMOVED"): ImpactZone.D,
    # Interfaces / ICDs: regenerate sections.
    ("Interface", "ADDED"): ImpactZone.B,
    ("Interface", "MODIFIED"): ImpactZone.B,
    ("Interface", "REMOVED"): ImpactZone.D,
    ("InterfaceControlDocument", "MODIFIED"): ImpactZone.B,
    # Network zones / boundary controls.
    ("NetworkZone", "MODIFIED"): ImpactZone.D,
    ("NetworkBoundaryControl", "MODIFIED"): ImpactZone.D,
    # Signals: usually safe.
    ("Signal", "ADDED"): ImpactZone.A,
    ("Signal", "MODIFIED"): ImpactZone.A,
    ("Signal", "REMOVED"): ImpactZone.B,
    # Verification artefacts.
    ("TestCase", "ADDED"): ImpactZone.A,
    ("TestCase", "MODIFIED"): ImpactZone.A,
    ("VerificationEvent", "ADDED"): ImpactZone.A,
    ("AcceptanceCriteria", "MODIFIED"): ImpactZone.B,
    # Docs / artifacts.
    ("Artifact", "ADDED"): ImpactZone.C,
    ("Artifact", "MODIFIED"): ImpactZone.C,
    ("ConfigurationItem", "MODIFIED"): ImpactZone.C,
    # Stakeholders / concerns.
    ("Stakeholder", "ADDED"): ImpactZone.C,
    ("StakeholderConcern", "ADDED"): ImpactZone.C,
}


def load_zone_rules(path: Path | None) -> dict[tuple[str, str], ImpactZone]:
    rules = dict(DEFAULT_ZONE_RULES)
    if path is None or not path.exists():
        return rules
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    for entry in raw.get("rules", []):
        key = (entry["element_type"], entry["change_kind"])
        rules[key] = ImpactZone(entry["zone"])
    return rules


def classify_changes(
    changes: list[ChangeRecord],
    rules: dict[tuple[str, str], ImpactZone] | None = None,
) -> ImpactReport:
    rules = rules or DEFAULT_ZONE_RULES
    out: list[ChangeRecord] = []
    for c in changes:
        zone = rules.get((c.element_kind, c.change_kind.value), ImpactZone.A)
        # Special override: SIL change on SafetyFunction always Zone D.
        if c.element_kind == "SafetyFunction" and "sil" in c.rationale.lower():
            zone = ImpactZone.D
        out.append(
            ChangeRecord(
                element_id=c.element_id,
                element_kind=c.element_kind,
                change_kind=c.change_kind,
                zone=zone,
                rationale=c.rationale,
            )
        )
    return ImpactReport(changes=out)


__all__ = [
    "ChangeRecord",
    "ImpactReport",
    "ImpactZone",
    "classify_changes",
    "load_zone_rules",
    "DEFAULT_ZONE_RULES",
]
