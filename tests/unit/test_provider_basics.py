"""Provider primitives — finish reason, usage, prompt."""

from __future__ import annotations

import pytest

from packetforge.provider.finish_reason import FinishReason, normalize_finish_reason
from packetforge.provider.prompt import (
    Prompt,
    SystemMessage,
    TextPart,
    UserMessage,
)
from packetforge.provider.usage import Usage


def test_normalize_finish_reason_known():
    assert normalize_finish_reason("complete") == FinishReason.STOP
    assert normalize_finish_reason("max_output_tokens") == FinishReason.LENGTH
    assert normalize_finish_reason("tool_use") == FinishReason.TOOL_CALLS
    assert normalize_finish_reason("safety") == FinishReason.CONTENT_FILTER
    assert normalize_finish_reason("error") == FinishReason.ERROR


def test_normalize_finish_reason_unknown_falls_back():
    assert normalize_finish_reason("???") == FinishReason.UNKNOWN
    assert normalize_finish_reason(None) == FinishReason.UNKNOWN


def test_usage_to_openai_dict_total_derived():
    u = Usage(input_tokens=10, output_tokens=20, reasoning_tokens=3)
    d = u.to_openai_dict()
    assert d["prompt_tokens"] == 10
    assert d["completion_tokens"] == 20
    assert d["total_tokens"] == 33  # 10 + 20 + 3 reasoning


def test_usage_merge_handles_none():
    a = Usage(input_tokens=1, output_tokens=2)
    b = Usage(input_tokens=3, output_tokens=4, reasoning_tokens=5)
    merged = a.merge(b)
    assert merged.input_tokens == 4
    assert merged.output_tokens == 6
    assert merged.reasoning_tokens == 5


def test_prompt_messages_validate():
    p = Prompt(
        messages=[
            SystemMessage(content="be terse"),
            UserMessage(content=[TextPart(text="hi")]),
        ]
    )
    assert p.messages[0].role == "system"
    assert p.messages[1].role == "user"


def test_prompt_rejects_system_after_user():
    with pytest.raises(Exception):
        Prompt(
            messages=[
                UserMessage(content=[TextPart(text="hi")]),
                SystemMessage(content="too late"),
            ]
        )


def test_prompt_from_openai_messages_roundtrip():
    p = Prompt.from_openai_messages(
        [
            {"role": "system", "content": "be terse"},
            {"role": "user", "content": "hello"},
        ]
    )
    assert len(p.messages) == 2
    assert p.messages[0].content == "be terse"
