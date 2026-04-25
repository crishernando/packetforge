"""Execution core — run TaskPackets against pluggable adapters."""

from __future__ import annotations

from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.execution.adapters.mock import MockAdapter
from packetforge.execution.adapters.openai_compat import OpenAICompatAdapter
from packetforge.execution.core import ExecutionResult, PacketExecutor
from packetforge.execution.refinement import RefinementLoop

__all__ = [
    "ExecutionAdapter",
    "ExecutionResult",
    "MockAdapter",
    "OpenAICompatAdapter",
    "PacketExecutor",
    "RefinementLoop",
]
