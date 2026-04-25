"""Provider conformance — every adapter must satisfy the same protocol.

We run the same tiny test suite against MockAdapter and OpenAICompatAdapter
(driven by an httpx MockTransport so no network is touched). Any new adapter
should be added to ``ADAPTERS`` to inherit these checks.
"""

from __future__ import annotations

import json
from collections.abc import Callable

import httpx
import pytest

from packetforge.execution.adapters.mock import CannedResponse, MockAdapter
from packetforge.execution.adapters.openai_compat import OpenAICompatAdapter
from packetforge.provider.finish_reason import FinishReason
from packetforge.provider.language_model import (
    GenerateRequest,
    GenerateResult,
    StreamRequest,
)
from packetforge.provider.prompt import Prompt, TextPart, UserMessage
from packetforge.provider.stream import (
    FinishEvent,
    StreamStartEvent,
    TextDeltaEvent,
)


def _prompt(text: str = "hello") -> Prompt:
    return Prompt(messages=[UserMessage(content=[TextPart(text=text)])])


def _mock_adapter() -> MockAdapter:
    return MockAdapter([CannedResponse(text="hello world", finish_reason=FinishReason.STOP)])


def _openai_compat_adapter() -> OpenAICompatAdapter:
    """Use httpx MockTransport to fake the upstream OpenAI-compat backend."""

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode())
        if body.get("stream"):
            sse = (
                'data: {"id":"x","object":"chat.completion.chunk","choices":[{"index":0,"delta":{"role":"assistant","content":"hello"}}]}\n\n'
                'data: {"id":"x","object":"chat.completion.chunk","choices":[{"index":0,"delta":{"content":" world"}}]}\n\n'
                'data: {"id":"x","object":"chat.completion.chunk","choices":[{"index":0,"delta":{},"finish_reason":"stop"}],"usage":{"prompt_tokens":3,"completion_tokens":4,"total_tokens":7}}\n\n'
                "data: [DONE]\n\n"
            )
            return httpx.Response(200, content=sse, headers={"content-type": "text/event-stream"})
        return httpx.Response(
            200,
            json={
                "id": "x",
                "object": "chat.completion",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": "hello world"},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 3, "completion_tokens": 4, "total_tokens": 7},
            },
        )

    transport = httpx.MockTransport(handler)
    client = httpx.AsyncClient(transport=transport, base_url="http://upstream.test")
    return OpenAICompatAdapter(base_url="http://upstream.test", client=client, model_id="gpt-test")


ADAPTERS: list[tuple[str, Callable[[], object]]] = [
    ("mock", _mock_adapter),
    ("openai-compat", _openai_compat_adapter),
]


@pytest.mark.parametrize("name,factory", ADAPTERS, ids=lambda v: v if isinstance(v, str) else "")
@pytest.mark.asyncio
async def test_adapter_do_generate_returns_result(name, factory):
    adapter = factory()
    try:
        result = await adapter.doGenerate(GenerateRequest(model=adapter.model_id, prompt=_prompt()))
        assert isinstance(result, GenerateResult)
        assert "hello" in result.text
        assert result.finish_reason == FinishReason.STOP
        assert result.usage.input_tokens >= 0
    finally:
        await adapter.aclose()


@pytest.mark.parametrize("name,factory", ADAPTERS, ids=lambda v: v if isinstance(v, str) else "")
@pytest.mark.asyncio
async def test_adapter_do_stream_yields_events(name, factory):
    adapter = factory()
    try:
        events: list[object] = []
        async for ev in adapter.doStream(StreamRequest(model=adapter.model_id, prompt=_prompt())):
            events.append(ev)

        # Every adapter must emit a StreamStartEvent first and a FinishEvent last,
        # with at least one TextDeltaEvent in between.
        assert isinstance(events[0], StreamStartEvent)
        assert any(isinstance(e, TextDeltaEvent) for e in events)
        assert isinstance(events[-1], FinishEvent)
        assert events[-1].finish_reason == FinishReason.STOP
    finally:
        await adapter.aclose()


@pytest.mark.parametrize("name,factory", ADAPTERS, ids=lambda v: v if isinstance(v, str) else "")
@pytest.mark.asyncio
async def test_adapter_provider_attribute_set(name, factory):
    adapter = factory()
    try:
        assert isinstance(adapter.provider, str) and adapter.provider != "abstract"
        assert isinstance(adapter.model_id, str)
    finally:
        await adapter.aclose()
