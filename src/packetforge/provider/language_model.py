"""LanguageModelV3-equivalent protocol.

A :class:`LanguageModelV3` implementation must provide:

* :meth:`doGenerate` — non-streaming, returns a :class:`GenerateResult`
* :meth:`doStream`   — async iterator of :class:`StreamEvent`

Python uses :pep:`544` ``Protocol`` so our concrete adapters
(``OpenAICompatAdapter``, ``LiteLLMAdapter``, ``MockAdapter``) can satisfy the
contract structurally without inheriting.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Literal, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field

from packetforge.provider.finish_reason import FinishReason
from packetforge.provider.prompt import Prompt, ToolCallPart
from packetforge.provider.stream import StreamEvent
from packetforge.provider.usage import Usage


class ToolDefinition(BaseModel):
    """A callable tool the model may invoke."""

    model_config = ConfigDict(extra="forbid")
    name: str
    description: str = ""
    parameters: dict[str, Any] = Field(default_factory=dict)  # JSON Schema


class GenerateRequest(BaseModel):
    """Normalized input to ``doGenerate``/``doStream``."""

    model_config = ConfigDict(extra="forbid")
    model: str
    prompt: Prompt
    tools: list[ToolDefinition] = Field(default_factory=list)
    tool_choice: Literal["auto", "none", "required"] | dict[str, Any] = "auto"
    max_output_tokens: int | None = Field(default=None, ge=1)
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    top_p: float | None = Field(default=None, ge=0.0, le=1.0)
    stop_sequences: list[str] = Field(default_factory=list)
    seed: int | None = None
    response_format: dict[str, Any] | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


# StreamRequest is identical to GenerateRequest today; keeping the separate
# symbol matches AI SDK V3 where the *options* object is shared but we want
# room for stream-only fields later (e.g. abort signals).
StreamRequest = GenerateRequest


class GenerateResult(BaseModel):
    """Normalized return value of ``doGenerate``."""

    model_config = ConfigDict(extra="forbid")
    text: str = ""
    tool_calls: list[ToolCallPart] = Field(default_factory=list)
    finish_reason: FinishReason = FinishReason.STOP
    usage: Usage = Field(default_factory=Usage)
    warnings: list[str] = Field(default_factory=list)
    raw_response: dict[str, Any] | None = None


@runtime_checkable
class LanguageModelV3(Protocol):
    """Python-side mirror of the AI SDK V3 ``LanguageModelV3`` interface.

    An implementation declares :attr:`provider` + :attr:`model_id` for telemetry
    and implements the two generation entry points.

    Conforming implementations MUST:

    * Never raise raw ``httpx`` or adapter exceptions; translate to
      :mod:`packetforge.provider.errors` variants.
    * Emit a :class:`StreamStartEvent` as the first stream event.
    * Always emit exactly one terminal event (:class:`FinishEvent` or
      :class:`ErrorEvent`).
    * Populate :class:`Usage` on the terminal event, even if zero.
    """

    provider: str
    model_id: str

    async def doGenerate(self, request: GenerateRequest) -> GenerateResult:  # noqa: N802
        """Non-streaming generation."""
        ...

    def doStream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:  # noqa: N802
        """Streaming generation.

        Returns an async iterator rather than being an ``async def``/yield
        coroutine so the method signature matches the AI SDK V3 TS definition
        (``doStream`` returns ``Promise<{stream: ReadableStream}>`` there; here
        we return the iterator directly for Python ergonomics).
        """
        ...
