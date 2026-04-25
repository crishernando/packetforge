"""packetforge — deterministic TaskPackets + OpenCode-compatible gateway.

This package unifies two specs:

1. A deterministic TaskPacket architecture for programmatic technical
   document/specification scaffolding. See :mod:`packetforge.packet` and
   :mod:`packetforge.execution`.
2. An OpenCode-compatible compatibility gateway exposing an OpenAI-shaped
   ``/v1/chat/completions`` surface over an internal non-OpenAI endpoint,
   with AI-SDK-V3-equivalent provider semantics. See :mod:`packetforge.gateway`
   and :mod:`packetforge.provider`.

Public re-exports are kept narrow; import from submodules for advanced use.
"""

from __future__ import annotations

__version__ = "0.1.0"

from packetforge.packet.models import (
    AcceptanceCriteria,
    ConstraintSet,
    EvidenceScope,
    OutputContract,
    RefinementPolicy,
    RetryPolicy,
    TaskPacket,
)
from packetforge.provider.finish_reason import FinishReason
from packetforge.provider.language_model import LanguageModelV3
from packetforge.provider.usage import Usage

__all__ = [
    "AcceptanceCriteria",
    "ConstraintSet",
    "EvidenceScope",
    "FinishReason",
    "LanguageModelV3",
    "OutputContract",
    "RefinementPolicy",
    "RetryPolicy",
    "TaskPacket",
    "Usage",
    "__version__",
]
