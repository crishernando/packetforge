"""Resolve which artifacts to regenerate / flag / notify / ECO based on impact."""

from __future__ import annotations

from dataclasses import dataclass, field

from .impact import ImpactReport, ImpactZone


@dataclass
class PropagationResult:
    regenerate: list[str] = field(default_factory=list)
    flag_for_review: list[str] = field(default_factory=list)
    notify: list[str] = field(default_factory=list)
    eco_required: list[str] = field(default_factory=list)


# Mapping element kind -> list of generator ids likely to need re-running.
ARTIFACT_MAP: dict[str, list[str]] = {
    "Requirement": ["srs", "rtm"],
    "TestCase": ["rtm"],
    "VerificationEvent": ["rtm"],
    "Interface": ["icd", "n_squared"],
    "InterfaceControlDocument": ["icd"],
    "Signal": ["signal_list"],
    "PhysicalElement": ["aas"],
    "Hazard": ["hazard_log"],
    "RiskControl": ["hazard_log"],
    "SafetyFunction": ["hazard_log"],
    "NetworkZone": ["zone_conduit"],
    "NetworkBoundaryControl": ["zone_conduit"],
    "StateMachineModel": ["statecharts"],
}


def propagate(report: ImpactReport) -> PropagationResult:
    out = PropagationResult()
    for c in report.changes:
        artifacts = ARTIFACT_MAP.get(c.element_kind, [])
        if c.zone == ImpactZone.A:
            out.regenerate.extend(artifacts)
        elif c.zone == ImpactZone.B:
            out.flag_for_review.extend(artifacts)
        elif c.zone == ImpactZone.C:
            out.notify.extend(artifacts or [c.element_id])
        elif c.zone == ImpactZone.D:
            out.eco_required.append(c.element_id)
    # de-duplicate while preserving order
    out.regenerate = list(dict.fromkeys(out.regenerate))
    out.flag_for_review = list(dict.fromkeys(out.flag_for_review))
    out.notify = list(dict.fromkeys(out.notify))
    out.eco_required = list(dict.fromkeys(out.eco_required))
    return out


__all__ = ["PropagationResult", "propagate", "ARTIFACT_MAP"]
