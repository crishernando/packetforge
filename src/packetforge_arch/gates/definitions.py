"""Acceptance gate registry."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ..dem.enums import GateMilestone

SHAPES_DIR = Path(__file__).resolve().parent.parent / "shacl"


@dataclass(frozen=True)
class GateDefinition:
    id: str
    milestone: GateMilestone
    shapes: tuple[Path, ...]
    description: str
    standards: tuple[str, ...] = field(default_factory=tuple)


GATES: dict[str, GateDefinition] = {
    "PDR": GateDefinition(
        id="PDR",
        milestone=GateMilestone.PDR,
        shapes=(SHAPES_DIR / "shapes.ttl", SHAPES_DIR / "gate_pdr.ttl"),
        description="Preliminary Design Review — requirements baselined.",
        standards=("INCOSE-SE-HBv4", "IEC-29148"),
    ),
    "CDR": GateDefinition(
        id="CDR",
        milestone=GateMilestone.CDR,
        shapes=(
            SHAPES_DIR / "shapes.ttl",
            SHAPES_DIR / "gate_pdr.ttl",
            SHAPES_DIR / "gate_cdr.ttl",
        ),
        description="Critical Design Review — design baselined; ICDs frozen; SIL/PL achieved.",
        standards=("IEC-61508-2", "IEC-62443-3-2", "IEEE-829"),
    ),
    "FAT": GateDefinition(
        id="FAT",
        milestone=GateMilestone.FAT,
        shapes=(
            SHAPES_DIR / "shapes.ttl",
            SHAPES_DIR / "gate_cdr.ttl",
            SHAPES_DIR / "gate_fat.ttl",
        ),
        description="Factory Acceptance Test — every TestCase has a VerificationEvent.",
        standards=("IEEE-829",),
    ),
    "SAT": GateDefinition(
        id="SAT",
        milestone=GateMilestone.SAT,
        shapes=(
            SHAPES_DIR / "shapes.ttl",
            SHAPES_DIR / "gate_fat.ttl",
            SHAPES_DIR / "gate_sat.ttl",
        ),
        description="Site Acceptance Test — verdicts PASS or WAIVED only.",
        standards=("IEEE-829",),
    ),
}


def get_gate(gate_id: str) -> GateDefinition:
    if gate_id not in GATES:
        raise KeyError(f"unknown gate {gate_id!r}; known: {sorted(GATES)}")
    return GATES[gate_id]


__all__ = ["GATES", "GateDefinition", "get_gate"]
