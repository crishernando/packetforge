"""Translation — chat-completions + responses, both directions."""

from __future__ import annotations

from packetforge.gateway.translation import (
    internal_to_openai,
    internal_to_openai_responses,
    openai_responses_to_internal,
    openai_to_internal,
)


def test_chat_to_internal_roundtrip_text():
    body = {
        "model": "m",
        "messages": [
            {"role": "system", "content": "be terse"},
            {"role": "user", "content": "hello"},
        ],
        "temperature": 0.3,
    }
    tr = openai_to_internal(body)
    assert tr.payload["prompt_blocks"][0]["role"] == "system"
    assert tr.payload["prompt_blocks"][1]["text"] == "hello"
    assert tr.payload["limits"]["temperature"] == 0.3
    assert tr.requested_stream is False


def test_chat_to_internal_handles_tool_calls():
    body = {
        "messages": [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {"name": "lookup", "arguments": '{"q":"x"}'},
                    }
                ],
            },
            {"role": "tool", "tool_call_id": "call_1", "content": "result"},
        ]
    }
    tr = openai_to_internal(body)
    assert tr.payload["prompt_blocks"][0]["tool_calls"][0]["name"] == "lookup"
    assert tr.payload["prompt_blocks"][1]["tool_call_id"] == "call_1"


def test_internal_to_openai_completion():
    out = internal_to_openai(
        {
            "completion": "hello world",
            "stop_signal": "complete",
            "token_counts": {"prompt": 5, "completion": 7},
        },
        model="m",
        request_id="req_1",
    )
    assert out["object"] == "chat.completion"
    assert out["choices"][0]["message"]["content"] == "hello world"
    assert out["choices"][0]["finish_reason"] == "stop"
    assert out["usage"]["total_tokens"] == 12


def test_internal_to_openai_emits_tool_calls():
    out = internal_to_openai(
        {
            "completion": "",
            "tool_invocations": [{"id": "call_x", "name": "lookup", "arguments_json": '{"q":"x"}'}],
            "stop_signal": "tool_use",
            "token_counts": {"prompt": 1, "completion": 2},
        },
        model="m",
    )
    assert out["choices"][0]["finish_reason"] == "tool_calls"
    assert out["choices"][0]["message"]["tool_calls"][0]["function"]["name"] == "lookup"


def test_responses_input_string_normalises_to_user_message():
    tr = openai_responses_to_internal({"input": "hello", "model": "m"})
    blocks = tr.payload["prompt_blocks"]
    assert blocks[-1]["role"] == "user"
    assert blocks[-1]["text"] == "hello"


def test_responses_instructions_become_system_block():
    tr = openai_responses_to_internal({"instructions": "be brief", "input": "hi", "model": "m"})
    blocks = tr.payload["prompt_blocks"]
    assert blocks[0]["role"] == "system"
    assert blocks[0]["text"] == "be brief"


def test_internal_to_openai_responses_shape():
    out = internal_to_openai_responses(
        {
            "completion": "hello",
            "stop_signal": "complete",
            "token_counts": {"prompt": 3, "completion": 4},
        },
        model="m",
    )
    assert out["object"] == "response"
    assert out["output_text"] == "hello"
    assert out["status"] == "completed"
    assert out["output"][0]["content"][0]["text"] == "hello"
    assert out["usage"]["total_tokens"] == 7
