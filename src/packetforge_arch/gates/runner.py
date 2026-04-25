"""Gate validator runner — runs SHACL shapes for a given gate."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..dem.store import DEMStore
from ..shacl.runner import ShaclResult, run_shacl
from .definitions import GATES, GateDefinition, get_gate


@dataclass
class GateResult:
    gate_id: str
    passed: bool
    waivers: int = 0
    shacl: ShaclResult | None = None
    extra_findings: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "passed": self.passed,
            "waivers": self.waivers,
            "shacl": self.shacl.to_dict() if self.shacl else None,
            "extra_findings": self.extra_findings,
        }


def _check_acceptance_for_gate(store: DEMStore, gate: GateDefinition) -> list[dict[str, str]]:
    """Verify there is at least one AcceptanceCriteria for the milestone."""
    findings: list[dict[str, str]] = []
    matching = [
        ac
        for ac in store.by_kind("AcceptanceCriteria")
        if getattr(ac, "milestone").value == gate.milestone.value
    ]
    if not matching:
        findings.append(
            {
                "code": f"{gate.id}-AC-PRESENT",
                "message": f"no AcceptanceCriteria with milestone={gate.milestone.value} found",
            }
        )
    return findings


def _count_waivers(store: DEMStore) -> int:
    return sum(1 for ev in store.by_kind("VerificationEvent")
               if getattr(ev, "verdict").value == "WAIVED")


def run_gate(gate_id: str, store: DEMStore) -> GateResult:
    gate = get_gate(gate_id)
    shacl_res = run_shacl(store, list(gate.shapes))
    extra = _check_acceptance_for_gate(store, gate)
    waivers = _count_waivers(store)
    passed = shacl_res.conforms and not extra
    return GateResult(
        gate_id=gate_id,
        passed=passed,
        waivers=waivers,
        shacl=shacl_res,
        extra_findings=extra,
    )


__all__ = ["GateResult", "run_gate", "GATES"]
