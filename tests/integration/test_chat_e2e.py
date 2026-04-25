"""End-to-end /v1/chat/completions tests against the in-process gateway+mock."""

from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_chat_completions_simple_echo(gateway_client):
    r = await gateway_client.post(
        "/v1/chat/completions",
        json={
            "model": "packetforge-test",
            "messages": [{"role": "user", "content": "hello world"}],
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["object"] == "chat.completion"
    assert body["choices"][0]["finish_reason"] == "stop"
    assert "echo: hello world" in body["choices"][0]["message"]["content"]


@pytest.mark.asyncio
async def test_chat_completions_canned_explain_diff(gateway_client):
    r = await gateway_client.post(
        "/v1/chat/completions",
        json={
            "model": "m",
            "messages": [{"role": "user", "content": "please explain diff for me"}],
        },
    )
    assert r.status_code == 200
    txt = r.json()["choices"][0]["message"]["content"]
    assert "Diff Summary" in txt


@pytest.mark.asyncio
async def test_chat_completions_tool_call_finish_reason_underscored(gateway_client):
    r = await gateway_client.post(
        "/v1/chat/completions",
        json={
            "model": "m",
            "messages": [{"role": "user", "content": "please call the tool"}],
        },
    )
    assert r.status_code == 200
    body = r.json()
    # OpenAI wire format uses tool_calls (underscore), NOT tool-calls (hyphen)
    assert body["choices"][0]["finish_reason"] == "tool_calls"
    assert body["choices"][0]["message"]["tool_calls"]


@pytest.mark.asyncio
async def test_chat_completions_streaming_emits_sse(gateway_client):
    async with gateway_client.stream(
        "POST",
        "/v1/chat/completions",
        json={
            "model": "m",
            "messages": [{"role": "user", "content": "hello stream"}],
            "stream": True,
        },
    ) as r:
        assert r.status_code == 200
        assert "text/event-stream" in r.headers["content-type"]
        chunks: list[str] = []
        async for line in r.aiter_lines():
            chunks.append(line)
        joined = "\n".join(chunks)
        # Each chunk is `data: {...}` and the stream ends with `data: [DONE]`
        assert "data:" in joined
        assert "[DONE]" in joined
        # At least one chunk had a content delta
        deltas = [
            json.loads(line[len("data: ") :])
            for line in chunks
            if line.startswith("data: ") and not line.endswith("[DONE]")
        ]
        assert any(d.get("choices", [{}])[0].get("delta", {}).get("content") for d in deltas)


@pytest.mark.asyncio
async def test_chat_completions_invalid_body_returns_400(gateway_client):
    r = await gateway_client.post(
        "/v1/chat/completions",
        content=b"{not json",
        headers={"content-type": "application/json"},
    )
    assert r.status_code == 400
    assert r.json()["error"]["type"] == "invalid_request"


@pytest.mark.asyncio
async def test_chat_completions_missing_messages_returns_400(gateway_client):
    r = await gateway_client.post("/v1/chat/completions", json={"model": "m"})
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_health_and_metrics_endpoints(gateway_client):
    h = await gateway_client.get("/healthz")
    assert h.status_code == 200
    m = await gateway_client.get("/metrics")
    assert m.status_code == 200
    assert "gateway_requests_total" in m.text
