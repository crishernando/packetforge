"""LiteLLM-routed adapter (optional dependency).

LiteLLM is an external library that can route to dozens of providers behind a
unified ``acompletion`` call. We support it for users who want one client and
one config to talk to OpenAI, Anthropic, Bedrock, Vertex, etc.

Because LiteLLM is not always installed, this module imports it lazily and
the package's ``__init__`` skips this adapter if the import fails. Tests for
this adapter are gated behind a ``pytest.importorskip``.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any

from packetforge.execution.adapters.base import ExecutionAdapter
from packetforge.provider.errors import APICallError, InvalidResponseDataError
from packetforge.provider.finish_reason import FinishReason, normalize_finish_reason
from packetforge.provider.language_model import (
    GenerateRequest,
    GenerateResult,
    StreamRequest,
)
from packetforge.provider.prompt import (
    AssistantMessage,
    SystemMessage,
    TextPart,
    ToolCallPart,
    ToolMessage,
    ToolResultPart,
    UserMessage,
)
from packetforge.provider.stream import (
    ErrorEvent,
    FinishEvent,
    StreamEvent,
    StreamStartEvent,
    TextDeltaEvent,
    ToolCallDeltaEvent,
)
from packetforge.provider.usage import Usage


class LiteLLMAdapter(ExecutionAdapter):
    """Routes via litellm.acompletion / acompletion stream."""

    provider = "litellm"

    def __init__(self, model_id: str, **litellm_kwargs: Any) -> None:
        try:
            import litellm  # noqa: F401  - imported only to verify availability
        except ImportError as e:  # pragma: no cover
            raise ImportError(
                "LiteLLMAdapter requires the optional 'litellm' extra: "
                "pip install 'packetforge[litellm]'"
            ) from e
        self.model_id = model_id
        self._kwargs = litellm_kwargs

    @staticmethod
    def _to_openai_messages(request: GenerateRequest) -> list[dict[str, Any]]:
        msgs: list[dict[str, Any]] = []
        for m in request.prompt.messages:
            if isinstance(m, SystemMessage):
                msgs.append({"role": "system", "content": m.content})
            elif isinstance(m, UserMessage):
                txt = "\n".join(p.text for p in m.content if isinstance(p, TextPart))
                msgs.append({"role": "user", "content": txt})
            elif isinstance(m, AssistantMessage):
                txt = "".join(p.text for p in m.content if isinstance(p, TextPart))
                tcs = [
                    {
                        "id": p.tool_call_id,
                        "type": "function",
                        "function": {"name": p.tool_name, "arguments": json.dumps(p.args)},
                    }
                    for p in m.content
                    if isinstance(p, ToolCallPart)
                ]
                entry: dict[str, Any] = {"role": "assistant", "content": txt or None}
                if tcs:
                    entry["tool_calls"] = tcs
                msgs.append(entry)
            elif isinstance(m, ToolMessage):
                for p in m.content:
                    assert isinstance(p, ToolResultPart)
                    msgs.append(
                        {
                            "role": "tool",
                            "tool_call_id": p.tool_call_id,
                            "name": p.tool_name,
                            "content": json.dumps(p.result)
                            if not isinstance(p.result, str)
                            else p.result,
                        }
                    )
        return msgs

    async def doGenerate(self, request: GenerateRequest) -> GenerateResult:  # noqa: N802
        import litellm

        try:
            resp = await litellm.acompletion(
                model=request.model or self.model_id,
                messages=self._to_openai_messages(request),
                stream=False,
                **self._kwargs,
            )
        except Exception as e:  # pragma: no cover - exercised when LiteLLM installed
            raise APICallError(f"LiteLLM error: {e}", cause=e) from e
        # litellm returns ModelResponse with .choices/.usage
        try:
            choice = resp.choices[0]
            text = choice.message.content or ""
            tcs = getattr(choice.message, "tool_calls", None) or []
            tool_calls = []
            for tc in tcs:
                fn = tc.function
                try:
                    args = json.loads(fn.arguments)
                except (json.JSONDecodeError, TypeError):
                    args = {"_raw": fn.arguments}
                tool_calls.append(
                    ToolCallPart(tool_call_id=tc.id, tool_name=fn.name, args=args or {})
                )
            finish = normalize_finish_reason(choice.finish_reason)
            u = resp.usage or {}
            usage = Usage(
                input_tokens=getattr(u, "prompt_tokens", 0) or 0,
                output_tokens=getattr(u, "completion_tokens", 0) or 0,
            )
        except (AttributeError, IndexError, TypeError) as e:  # pragma: no cover
            raise InvalidResponseDataError("LiteLLM returned unexpected shape") from e
        return GenerateResult(text=text, tool_calls=tool_calls, finish_reason=finish, usage=usage)

    async def _aiter_stream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:
        import litellm

        yield StreamStartEvent()
        finish: FinishReason = FinishReason.STOP
        usage = Usage()
        try:
            stream = await litellm.acompletion(
                model=request.model or self.model_id,
                messages=self._to_openai_messages(request),
                stream=True,
                **self._kwargs,
            )
            async for chunk in stream:  # pragma: no cover - exercised when LiteLLM installed
                ch = chunk.choices[0]
                delta = ch.delta
                txt = getattr(delta, "content", None)
                if txt:
                    yield TextDeltaEvent(id="t0", delta=txt)
                for tc in getattr(delta, "tool_calls", None) or []:
                    fn = tc.function
                    yield ToolCallDeltaEvent(
                        tool_call_id=tc.id or "call_0",
                        tool_name=fn.name or "",
                        args_delta=fn.arguments or "",
                    )
                if ch.finish_reason:
                    finish = normalize_finish_reason(ch.finish_reason)
        except Exception as e:  # pragma: no cover
            yield ErrorEvent(error_type="APICallError", message=str(e))
            return
        yield FinishEvent(finish_reason=finish, usage=usage)

    def doStream(self, request: StreamRequest) -> AsyncIterator[StreamEvent]:  # noqa: N802
        return self._aiter_stream(request)
