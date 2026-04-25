"""ExecutionAdapter ABC.

An :class:`ExecutionAdapter` is any async component that, given a
:class:`~packetforge.provider.GenerateRequest`, returns either a
:class:`~packetforge.provider.GenerateResult` (non-streaming) or an async
iterator of :class:`~packetforge.provider.StreamEvent` (streaming).

This is the *Python* shape of the AI-SDK-V3 ``LanguageModelV3`` contract.
Every concrete adapter (OpenAI-compat, LiteLLM, Mock) satisfies this ABC
*and* the :class:`~packetforge.provider.LanguageModelV3` Protocol.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from packetforge.provider.language_model import (
    GenerateRequest,
    GenerateResult,
    StreamRequest,
)
from packetforge.provider.stream import StreamEvent


class ExecutionAdapter(ABC):
    """Abstract base for adapters routing requests to some backend."""

    #: Short name (``"openai-compat"``, ``"litellm"``, ``"mock"``).
    provider: str = "abstract"
    #: Specific model identifier (``"gpt-5.4-mini"``, etc.).
    model_id: str = "unspecified"

    @abstractmethod
    async def doGenerate(self, request: GenerateRequest) -> GenerateResult:  # noqa: N802
        """Non-streaming generation."""

    @abstractmethod
    def doStream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:  # noqa: N802
        """Streaming generation. Must be an async iterator."""

    # Convenience ------------------------------------------------------------

    async def aclose(self) -> None:
        """Release resources. Default is a no-op."""
        return None
