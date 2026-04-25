"""Pluggable execution adapters."""

from __future__ import annotations

from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.execution.adapters.mock import MockAdapter
from packetforge.execution.adapters.openai_compat import OpenAICompatAdapter

__all__ = ["ExecutionAdapter", "MockAdapter", "OpenAICompatAdapter"]

# LiteLLMAdapter is imported lazily because litellm is optional.
try:  # pragma: no cover - exercised only when litellm is installed
    from packetforge.execution.adapters.litellm_adapter import LiteLLMAdapter  # noqa: F401

    __all__.append("LiteLLMAdapter")
except ImportError:  # pragma: no cover
    pass
