"""TaskPacket — deterministic units of LLM-produced work.

A :class:`~packetforge.packet.models.TaskPacket` declares *everything* required
to run one atomic generation: the purpose, the smallest unit of decomposition,
the evidence the model may consult, the hard constraints, the JSON-Schema
output contract, the acceptance criteria the result must satisfy, and the
retry/refinement policies.

Downstream modules treat a packet as immutable data; the execution core
validates, executes, grades, and (optionally) refines it.
"""

from __future__ import annotations

from packetforge.packet.compiler import PacketCompiler, compile_packet
from packetforge.packet.evaluators import (
    AcceptanceEvaluator,
    CompositeEvaluator,
    EvaluationResult,
    HeuristicEvaluator,
    SchemaEvaluator,
)
from packetforge.packet.models import (
    AcceptanceCriteria,
    ConstraintSet,
    EvidenceScope,
    OutputContract,
    RefinementPolicy,
    RetryPolicy,
    TaskPacket,
)
from packetforge.packet.templates import PacketTemplate, render_packet_prompt
from packetforge.packet.validators import (
    PacketValidationReport,
    validate_output_against_packet,
)

__all__ = [
    "AcceptanceCriteria",
    "AcceptanceEvaluator",
    "CompositeEvaluator",
    "ConstraintSet",
    "EvaluationResult",
    "EvidenceScope",
    "HeuristicEvaluator",
    "OutputContract",
    "PacketCompiler",
    "PacketTemplate",
    "PacketValidationReport",
    "RefinementPolicy",
    "RetryPolicy",
    "SchemaEvaluator",
    "TaskPacket",
    "compile_packet",
    "render_packet_prompt",
    "validate_output_against_packet",
]
