"""Normalized finish reasons.

Mirrors the AI SDK V3 ``FinishReason`` string union:
``"stop" | "length" | "content-filter" | "tool-calls" | "error" | "other" | "unknown"``.

Any backend-specific token (e.g. ``"max_tokens"``, ``"tool_use"``, ``"safety"``)
is mapped to one of these canonical values so that downstream consumers — the
packet evaluators, the gateway's OpenAI response builder, and any AI-SDK-style
stream event — always see the same small vocabulary.
"""

from __future__ import annotations

from enum import Enum


class FinishReason(str, Enum):  # noqa: UP042 - str-mixin kept for OpenAI JSON compatibility
    """Canonical finish reasons, compatible with AI SDK V3."""

    STOP = "stop"
    LENGTH = "length"
    CONTENT_FILTER = "content-filter"
    TOOL_CALLS = "tool-calls"
    ERROR = "error"
    OTHER = "other"
    UNKNOWN = "unknown"


#: Mapping from raw backend strings (OpenAI, Anthropic, our internal endpoint)
#: onto :class:`FinishReason`. Keys are lower-cased at lookup time.
_RAW_TO_CANONICAL: dict[str, FinishReason] = {
    # OpenAI / generic
    "stop": FinishReason.STOP,
    "stop_sequence": FinishReason.STOP,
    "end_turn": FinishReason.STOP,
    "eos": FinishReason.STOP,
    "complete": FinishReason.STOP,
    # Length
    "length": FinishReason.LENGTH,
    "max_tokens": FinishReason.LENGTH,
    "max_output_tokens": FinishReason.LENGTH,
    "truncated": FinishReason.LENGTH,
    # Content filter
    "content_filter": FinishReason.CONTENT_FILTER,
    "safety": FinishReason.CONTENT_FILTER,
    "blocked": FinishReason.CONTENT_FILTER,
    "refusal": FinishReason.CONTENT_FILTER,
    # Tool calls
    "tool_calls": FinishReason.TOOL_CALLS,
    "tool_use": FinishReason.TOOL_CALLS,
    "function_call": FinishReason.TOOL_CALLS,
    "tool": FinishReason.TOOL_CALLS,
    # Error
    "error": FinishReason.ERROR,
    "failed": FinishReason.ERROR,
    "cancelled": FinishReason.ERROR,
    "aborted": FinishReason.ERROR,
    # Other / unknown
    "other": FinishReason.OTHER,
    "unknown": FinishReason.UNKNOWN,
    "": FinishReason.UNKNOWN,
}


def normalize_finish_reason(raw: str | None) -> FinishReason:
    """Return the canonical :class:`FinishReason` for an arbitrary backend token.

    Unknown tokens map to :attr:`FinishReason.UNKNOWN` (never raises).

    >>> normalize_finish_reason("max_tokens")
    <FinishReason.LENGTH: 'length'>
    >>> normalize_finish_reason(None)
    <FinishReason.UNKNOWN: 'unknown'>
    >>> normalize_finish_reason("banana")
    <FinishReason.UNKNOWN: 'unknown'>
    """
    if raw is None:
        return FinishReason.UNKNOWN
    return _RAW_TO_CANONICAL.get(raw.strip().lower(), FinishReason.UNKNOWN)
