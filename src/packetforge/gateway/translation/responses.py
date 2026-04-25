"""Translation for ``POST /v1/responses`` (the OpenAI Responses API).

The Responses API is structurally similar to chat-completions but uses a
single ``input`` field that may be a string OR a list of message-shaped
dicts, and replies use an ``output`` array of items each containing a
``content`` array. We map the internal ``/infer`` shape to/from this surface
losslessly enough for the demo and tests.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import AsyncIterator
from typing import Any

from packetforge.gateway.translation._common import (
    TranslatedRequest,
    extract_limits,
    messages_to_prompt_blocks,
    tools_to_internal,
)
from packetforge.provider.finish_reason import FinishReason, normalize_finish_reason
from packetforge.provider.usage import Usage


def _input_to_messages(inp: Any) -> list[dict[str, Any]]:
    """Coerce the polymorphic ``input`` field into the shared messages shape."""
    if inp is None:
        return []
    if isinstance(inp, str):
        return [{"role": "user", "content": inp}]
    if isinstance(inp, list):
        out: list[dict[str, Any]] = []
        for item in inp:
            if not isinstance(item, dict):
                continue
            role = item.get("role", "user")
            content = item.get("content")
            if isinstance(content, str):
                out.append({"role": role, "content": content})
            elif isinstance(content, list):
                # already a parts list — _common.messages_to_prompt_blocks
                # understands both ``text`` and ``input_text`` part types.
                out.append({"role": role, "content": content})
            else:
                out.append({"role": role, "content": ""})
        return out
    return []


def openai_responses_to_internal(body: dict[str, Any]) -> TranslatedRequest:
    """``POST /v1/responses`` body -> internal ``/infer`` body."""
    instructions = body.get("instructions")
    messages = _input_to_messages(body.get("input"))
    if isinstance(instructions, str) and instructions.strip():
        messages = [{"role": "system", "content": instructions}, *messages]
    payload: dict[str, Any] = {
        "prompt_blocks": messages_to_prompt_blocks(messages),
        "tools": tools_to_internal(body.get("tools")),
        "limits": extract_limits(body),
    }
    return TranslatedRequest(payload=payload, requested_stream=bool(body.get("stream")))


def internal_to_openai_responses(
    internal: dict[str, Any],
    *,
    model: str,
    request_id: str | None = None,
) -> dict[str, Any]:
    """Internal ``/infer`` JSON -> ``/v1/responses`` JSON."""
    rid = request_id or f"resp_{uuid.uuid4().hex[:24]}"
    text = internal.get("completion", "")
    finish: FinishReason = normalize_finish_reason(internal.get("stop_signal"))
    counts = internal.get("token_counts") or {}
    usage = Usage(
        input_tokens=int(counts.get("prompt", 0)),
        output_tokens=int(counts.get("completion", 0)),
        reasoning_tokens=int(counts.get("reasoning", 0)) or None,
    )
    output_items: list[dict[str, Any]] = []
    if text:
        output_items.append(
            {
                "id": f"msg_{uuid.uuid4().hex[:16]}",
                "type": "message",
                "role": "assistant",
                "status": "completed",
                "content": [{"type": "output_text", "text": text, "annotations": []}],
            }
        )
    for ti in internal.get("tool_invocations") or []:
        output_items.append(
            {
                "id": ti.get("id") or f"call_{uuid.uuid4().hex[:8]}",
                "type": "function_call",
                "name": ti.get("name", ""),
                "arguments": ti.get("arguments_json", "{}"),
                "status": "completed",
            }
        )
    return {
        "id": rid,
        "object": "response",
        "created_at": int(time.time()),
        "model": model,
        "status": "completed" if finish != FinishReason.ERROR else "failed",
        "output": output_items,
        "output_text": text,
        "usage": {
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "total_tokens": usage.input_tokens + usage.output_tokens,
        },
        "stop_reason": finish.value,
    }


async def internal_stream_to_responses_events(
    internal_stream: AsyncIterator[dict[str, Any]],
    *,
    model: str,
    request_id: str | None = None,
) -> AsyncIterator[dict[str, Any]]:
    """Translate internal SSE events into ``/v1/responses`` SSE events.

    Yields dicts shaped as ``{"event": "<type>", "data": {...}}`` ready for
    the SSE encoder.
    """
    rid = request_id or f"resp_{uuid.uuid4().hex[:24]}"
    created = int(time.time())
    item_id = f"msg_{uuid.uuid4().hex[:16]}"
    started = False
    accum_text: list[str] = []

    async for ev in internal_stream:
        kind = ev.get("event")
        data = ev.get("data", {}) or {}
        if not started:
            started = True
            yield {
                "event": "response.created",
                "data": {
                    "id": rid,
                    "object": "response",
                    "created_at": created,
                    "model": model,
                    "status": "in_progress",
                },
            }
            yield {
                "event": "response.output_item.added",
                "data": {
                    "item": {
                        "id": item_id,
                        "type": "message",
                        "role": "assistant",
                        "status": "in_progress",
                        "content": [],
                    }
                },
            }
        if kind == "chunk":
            text = data.get("text", "")
            if text:
                accum_text.append(text)
                yield {
                    "event": "response.output_text.delta",
                    "data": {"item_id": item_id, "delta": text},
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
                "event": "response.output_text.done",
                "data": {"item_id": item_id, "text": "".join(accum_text)},
            }
            yield {
                "event": "response.completed",
                "data": {
                    "id": rid,
                    "status": "completed" if finish != FinishReason.ERROR else "failed",
                    "stop_reason": finish.value,
                    "usage": {
                        "input_tokens": usage.input_tokens,
                        "output_tokens": usage.output_tokens,
                        "total_tokens": usage.input_tokens + usage.output_tokens,
                    },
                },
            }
        elif kind == "error":
            yield {
                "event": "response.error",
                "data": {
                    "id": rid,
                    "type": "upstream_error",
                    "message": data.get("message", "unknown"),
                },
            }
