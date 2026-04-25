"""Stream event types for LanguageModelV3 ``doStream`` equivalents.

The AI SDK V3 stream surface emits a sequence of discriminated-union events.
We mirror that here. Every event carries a ``type`` field for a
Pydantic-discriminated union; a stream is an iterator of
:class:`StreamEvent`, starting with :class:`StreamStartEvent`, ending with
either :class:`FinishEvent` or :class:`ErrorEvent`.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from packetforge.provider.finish_reason import FinishReason
from packetforge.provider.usage import Usage


class StreamStartEvent(BaseModel):
    """First event of any stream; carries warning/info metadata."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["stream-start"] = "stream-start"
    warnings: list[str] = Field(default_factory=list)


class TextDeltaEvent(BaseModel):
    """An incremental text chunk for the assistant message body."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["text-delta"] = "text-delta"
    id: str = Field(..., description="Stable ID; all deltas with same id concatenate")
    delta: str


class ToolCallDeltaEvent(BaseModel):
    """Incremental argument streaming for a tool call.

    The ``tool_call_id`` identifies which assistant-issued tool call this delta
    extends. ``args_delta`` is a raw string (usually JSON fragments).
    """

    model_config = ConfigDict(extra="forbid")
    type: Literal["tool-call-delta"] = "tool-call-delta"
    tool_call_id: str
    tool_name: str
    args_delta: str


class ToolCallEvent(BaseModel):
    """A fully-formed tool call emitted in one shot (non-streaming tool args)."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["tool-call"] = "tool-call"
    tool_call_id: str
    tool_name: str
    args: dict[str, Any]


class FinishEvent(BaseModel):
    """Successful termination of a stream."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["finish"] = "finish"
    finish_reason: FinishReason
    usage: Usage


class ErrorEvent(BaseModel):
    """Stream was aborted by the provider or transport."""

    model_config = ConfigDict(extra="forbid")
    type: Literal["error"] = "error"
    error_type: str
    message: str
    data: Any | None = None


StreamEvent = Annotated[
    StreamStartEvent
    | TextDeltaEvent
    | ToolCallDeltaEvent
    | ToolCallEvent
    | FinishEvent
    | ErrorEvent,
    Field(discriminator="type"),
]
