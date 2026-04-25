"""Optional automated compliance checks against the standards registry."""

from __future__ import annotations

from dataclasses import dataclass

from ..dem.store import DEMStore
from .registry import REGISTRY


@dataclass
class ComplianceFinding:
    severity: str
    message: str
    standard_id: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "severity": self.severity,
            "message": self.message,
            "standard_id": self.standard_id,
        }


def run_compliance_checks(store: DEMStore) -> list[ComplianceFinding]:
    findings: list[ComplianceFinding] = []

    # Every Requirement should reference at least one known standard.
    for req in store.by_kind("Requirement"):
        if not req.standards:
            findings.append(
                ComplianceFinding(
                    "warning",
                    f"requirement {req.id} declares no standards",
                    "IEC-29148",
                )
            )
            continue
        for sc in req.standards:
            if sc.standard_id not in REGISTRY:
                findings.append(
                    ComplianceFinding(
                        "error",
                        f"unknown standard {sc.standard_id!r} on {req.id}",
                        sc.standard_id,
                    )
                )

    # Every SafetyFunction must cite IEC-61508-2 or IEC-62061 or ISO-13849-1.
    for sf in store.by_kind("SafetyFunction"):
        cited = {sc.standard_id for sc in sf.standards}
        if not cited & {"IEC-61508-2", "IEC-62061", "ISO-13849-1"}:
            findings.append(
                ComplianceFinding(
                    "warning",
                    f"safety function {sf.id} cites no SIL/PL standard",
                    "IEC-61508-2",
                )
            )

    # Every NetworkZone must cite IEC-62443-3-2.
    for zone in store.by_kind("NetworkZone"):
        cited = {sc.standard_id for sc in zone.standards}
        if "IEC-62443-3-2" not in cited:
            findings.append(
                ComplianceFinding(
                    "warning",
                    f"network zone {zone.id} should cite IEC-62443-3-2",
                    "IEC-62443-3-2",
                )
            )

    return findings


__all__ = ["ComplianceFinding", "run_compliance_checks"]
