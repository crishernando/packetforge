"""Translation for ``POST /v1/chat/completions``."""

from __future__ import annotations

import time
import uuid
from collections.abc import AsyncIterator
from typing import Any

from packetforge.gateway.translation._common import (
    TranslatedRequest,
    extract_limits,
    finish_to_openai,
    messages_to_prompt_blocks,
    tools_to_internal,
)
from packetforge.provider.finish_reason import FinishReason, normalize_finish_reason
from packetforge.provider.usage import Usage


def openai_to_internal(body: dict[str, Any]) -> TranslatedRequest:
    """OpenAI ``/v1/chat/completions`` body -> internal ``/infer`` body."""
    payload: dict[str, Any] = {
        "prompt_blocks": messages_to_prompt_blocks(body.get("messages") or []),
        "tools": tools_to_internal(body.get("tools")),
        "limits": extract_limits(body),
    }
    return TranslatedRequest(payload=payload, requested_stream=bool(body.get("stream")))


def internal_to_openai(
    internal: dict[str, Any],
    *,
    model: str,
    request_id: str | None = None,
) -> dict[str, Any]:
    """Internal ``/infer`` JSON -> OpenAI completion JSON."""
    rid = request_id or f"chatcmpl-{uuid.uuid4().hex[:24]}"
    text = internal.get("completion", "")
    tool_calls = []
    for ti in internal.get("tool_invocations") or []:
        tool_calls.append(
            {
                "id": ti.get("id") or f"call_{uuid.uuid4().hex[:8]}",
                "type": "function",
                "function": {
                    "name": ti.get("name", ""),
                    "arguments": ti.get("arguments_json", "{}"),
                },
            }
        )
    finish: FinishReason = normalize_finish_reason(internal.get("stop_signal"))
    counts = internal.get("token_counts") or {}
    usage = Usage(
        input_tokens=int(counts.get("prompt", 0)),
        output_tokens=int(counts.get("completion", 0)),
        reasoning_tokens=int(counts.get("reasoning", 0)) or None,
    )
    msg: dict[str, Any] = {
        "role": "assistant",
        "content": text or None,
    }
    if tool_calls:
        msg["tool_calls"] = tool_calls
    return {
        "id": rid,
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": msg,
                "finish_reason": finish_to_openai(finish.value),
            }
        ],
        "usage": usage.to_openai_dict(),
    }


async def internal_stream_to_openai_chunks(
    internal_stream: AsyncIterator[dict[str, Any]],
    *,
    model: str,
    request_id: str | None = None,
) -> AsyncIterator[dict[str, Any]]:
    """Translate internal SSE-event dicts into OpenAI chunk dicts.

    Each input dict has shape ``{"event": "chunk"|"done"|"error", "data": {...}}``.
    """
    rid = request_id or f"chatcmpl-{uuid.uuid4().hex[:24]}"
    created = int(time.time())
    sent_role = False

    async for ev in internal_stream:
        kind = ev.get("event")
        data = ev.get("data", {}) or {}
        delta: dict[str, Any] = {}
        if not sent_role:
            delta["role"] = "assistant"
            sent_role = True
        if kind == "chunk":
            text = data.get("text", "")
            if text:
                delta["content"] = text
            tdelta = data.get("tool_invocation_delta")
            if tdelta:
                delta["tool_calls"] = [
                    {
                        "index": 0,
                        "id": tdelta.get("id"),
                        "type": "function",
                        "function": {
                            "name": tdelta.get("name", ""),
                            "arguments": tdelta.get("arguments_delta", ""),
                        },
                    }
                ]
            yield {
                "id": rid,
                "object": "chat.completion.chunk",
                "created": created,
                "model": model,
                "choices": [{"index": 0, "delta": delta, "finish_reason": None}],
            }
        elif kind == "done":
            finish = normalize_finish_reason(data.get("stop_signal"))
            counts = data.get("token_counts") or {}
            usage = Usage(
                input_tokens=int(counts.get("prompt", 0)),
                output_tokens=int(counts.get("completion", 0)),
                reasoning_tokens=int(counts.get("reasoning", 0)) or None,
            )
            yield {
                "id": rid,
                "object": "chat.completion.chunk",
                "created": created,
                "model": model,
                "choices": [
                    {"index": 0, "delta": {}, "finish_reason": finish_to_openai(finish.value)}
                ],
                "usage": usage.to_openai_dict(),
            }
        elif kind == "error":
            yield {
                "id": rid,
                "object": "chat.completion.chunk",
                "created": created,
                "model": model,
                "choices": [
                    {
                        "index": 0,
                        "delta": {},
                        "finish_reason": finish_to_openai(FinishReason.ERROR.value),
                    }
                ],
                "error": {"type": "upstream_error", "message": data.get("message", "unknown")},
            }
