"""Shared internal-endpoint contract + helpers used by both translation modes.

Internal endpoint contract (``POST /infer``)::

    {
      "prompt_blocks": [
        {"role": "system" | "user" | "assistant" | "tool",
         "text": "...",
         "tool_calls": [...] | null,
         "tool_call_id": "..."},
        ...
      ],
      "tools": [{"name": "...", "description": "...", "schema": {...}}],
      "limits": {"max_tokens": 256, "temperature": 0.2, "stop": [...],
                 "tool_choice": "auto"}
    }

Internal endpoint response::

    {
      "completion": "string text",
      "tool_invocations": [
        {"id": "...", "name": "...", "arguments_json": "{\"a\": 1}"}
      ],
      "stop_signal": "complete"|"max_output_tokens"|"tool_use"|"safety"|"error",
      "token_counts": {"prompt": 12, "completion": 34, "reasoning": 0}
    }
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

_FINISH_INTERNAL_TO_OPENAI: dict[str, str] = {
    "stop": "stop",
    "length": "length",
    "content-filter": "content_filter",
    "tool-calls": "tool_calls",
    "error": "stop",
    "other": "stop",
    "unknown": "stop",
}


def finish_to_openai(value: str) -> str:
    """Convert internal/AI-SDK finish-reason vocabulary to OpenAI's wire format."""
    return _FINISH_INTERNAL_TO_OPENAI.get(value, value)


@dataclass
class TranslatedRequest:
    """Internal-shaped payload + metadata."""

    payload: dict[str, Any]
    requested_stream: bool


def messages_to_prompt_blocks(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """OpenAI ``messages`` list -> internal ``prompt_blocks``."""
    blocks: list[dict[str, Any]] = []
    for m in messages or []:
        role = m.get("role")
        content = m.get("content")
        text = ""
        if isinstance(content, str):
            text = content
        elif isinstance(content, list):
            buf: list[str] = []
            for part in content:
                if isinstance(part, dict):
                    if part.get("type") in ("text", None):
                        buf.append(part.get("text", ""))
                    elif part.get("type") == "image_url":
                        buf.append(f"[image:{part.get('image_url', {}).get('url', '')}]")
                    elif part.get("type") == "input_text":  # /v1/responses style
                        buf.append(part.get("text", ""))
            text = "\n".join(buf)
        elif content is None:
            text = ""
        block: dict[str, Any] = {"role": role, "text": text}
        tcs = m.get("tool_calls")
        if tcs:
            block["tool_calls"] = [
                {
                    "id": tc.get("id"),
                    "name": (tc.get("function") or {}).get("name", ""),
                    "arguments_json": (tc.get("function") or {}).get("arguments", "{}"),
                }
                for tc in tcs
            ]
        if m.get("tool_call_id"):
            block["tool_call_id"] = m.get("tool_call_id")
        blocks.append(block)
    return blocks


def tools_to_internal(tools: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """OpenAI ``tools`` list -> internal ``tools`` list."""
    out: list[dict[str, Any]] = []
    for t in tools or []:
        fn = t.get("function") or {}
        out.append(
            {
                "name": fn.get("name"),
                "description": fn.get("description", ""),
                "schema": fn.get("parameters") or {"type": "object"},
            }
        )
    return out


def extract_limits(
    body: dict[str, Any],
    *,
    keys: tuple[tuple[str, str], ...] = (
        ("max_tokens", "max_tokens"),
        ("max_output_tokens", "max_tokens"),
        ("temperature", "temperature"),
        ("top_p", "top_p"),
        ("stop", "stop"),
        ("tool_choice", "tool_choice"),
        ("seed", "seed"),
    ),
) -> dict[str, Any]:
    """Pull common limits from an OpenAI-shaped body."""
    out: dict[str, Any] = {}
    for src, dst in keys:
        if src in body and body[src] is not None:
            out[dst] = body[src]
    return out


def error_envelope(
    *,
    type_: str,
    message: str,
    status: int,
    request_id: str | None = None,
) -> dict[str, Any]:
    """Standard error envelope returned by the gateway."""
    return {
        "error": {
            "type": type_,
            "message": message,
            "status": status,
            "request_id": request_id,
        }
    }
