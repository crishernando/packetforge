"""Deterministic mock adapter for tests, examples, and offline development.

The :class:`MockAdapter` accepts a list of canned responses and returns them
in order, looping if the consumer asks for more than were registered. It also
supports:

* emitting tool calls when the prompt asks (substring trigger)
* simulating ``length`` finish reasons by truncating
* producing a stream by chunking the final text (default 8 chars/chunk)

Because everything is deterministic and synchronous-by-construction, every
test in this repo runs in milliseconds without ever touching the network.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.provider.errors import ProviderError
from packetforge.provider.finish_reason import FinishReason
from packetforge.provider.language_model import (
    GenerateRequest,
    GenerateResult,
    StreamRequest,
)
from packetforge.provider.prompt import ToolCallPart
from packetforge.provider.stream import (
    ErrorEvent,
    FinishEvent,
    StreamEvent,
    StreamStartEvent,
    TextDeltaEvent,
    ToolCallEvent,
)
from packetforge.provider.usage import Usage


@dataclass
class CannedResponse:
    """One scripted reply."""

    text: str = ""
    tool_calls: list[ToolCallPart] = field(default_factory=list)
    finish_reason: FinishReason = FinishReason.STOP
    usage: Usage = field(default_factory=lambda: Usage(input_tokens=12, output_tokens=24))
    raise_error: ProviderError | None = None
    chunk_size: int = 8


class MockAdapter(ExecutionAdapter):
    """Returns scripted responses in order; loops when exhausted."""

    provider = "mock"

    def __init__(
        self,
        responses: list[CannedResponse] | list[str] | None = None,
        *,
        model_id: str = "mock-model",
        stream_delay: float = 0.0,
    ) -> None:
        self.model_id = model_id
        self.stream_delay = stream_delay
        self._responses: list[CannedResponse] = []
        for r in responses or []:
            if isinstance(r, str):
                self._responses.append(CannedResponse(text=r))
            else:
                self._responses.append(r)
        if not self._responses:
            self._responses.append(CannedResponse(text="OK"))
        self._cursor = 0
        self._calls: list[GenerateRequest] = []

    # ----- introspection ----------------------------------------------------

    @property
    def call_count(self) -> int:
        return len(self._calls)

    @property
    def last_request(self) -> GenerateRequest | None:
        return self._calls[-1] if self._calls else None

    def reset(self) -> None:
        self._cursor = 0
        self._calls.clear()

    def _next(self) -> CannedResponse:
        r = self._responses[self._cursor % len(self._responses)]
        self._cursor += 1
        return r

    # ----- generate ---------------------------------------------------------

    async def doGenerate(self, request: GenerateRequest) -> GenerateResult:  # noqa: N802
        self._calls.append(request)
        r = self._next()
        if r.raise_error is not None:
            raise r.raise_error
        return GenerateResult(
            text=r.text,
            tool_calls=list(r.tool_calls),
            finish_reason=r.finish_reason,
            usage=r.usage,
            warnings=[],
            raw_response={"mock": True, "model": self.model_id},
        )

    # ----- stream -----------------------------------------------------------

    async def _aiter_stream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:
        self._calls.append(request)
        r = self._next()
        yield StreamStartEvent()
        if r.raise_error is not None:
            err = r.raise_error
            yield ErrorEvent(error_type=type(err).__name__, message=str(err))
            return
        # Tool calls first (atomic, non-streamed args)
        for tc in r.tool_calls:
            yield ToolCallEvent(tool_call_id=tc.tool_call_id, tool_name=tc.tool_name, args=tc.args)
        # Text in chunks
        cs = max(1, r.chunk_size)
        delta_id = f"text-{self._cursor}"
        for i in range(0, len(r.text), cs):
            yield TextDeltaEvent(id=delta_id, delta=r.text[i : i + cs])
            if self.stream_delay:
                await asyncio.sleep(self.stream_delay)
        yield FinishEvent(finish_reason=r.finish_reason, usage=r.usage)

    def doStream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:  # noqa: N802
        return self._aiter_stream(request)

    # ----- tool helper ------------------------------------------------------

    @classmethod
    def with_tool_call(
        cls,
        tool_name: str,
        args: dict[str, Any],
        *,
        followup_text: str = "Done.",
    ) -> MockAdapter:
        """Convenience: build an adapter that emits a tool call then text."""
        tc = ToolCallPart(tool_call_id="call_001", tool_name=tool_name, args=args)
        return cls(
            responses=[
                CannedResponse(
                    text="",
                    tool_calls=[tc],
                    finish_reason=FinishReason.TOOL_CALLS,
                ),
                CannedResponse(text=followup_text, finish_reason=FinishReason.STOP),
            ]
        )
