"""End-to-end /v1/responses tests."""

from __future__ import annotations

import json

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_responses_simple_input_string(gateway_client):
    r = await gateway_client.post(
        "/v1/responses",
        json={"model": "m", "input": "hello responses"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["object"] == "response"
    assert body["status"] == "completed"
    assert "echo: hello responses" in body["output_text"]
    # Output array shape per Responses API
    assert body["output"][0]["type"] == "message"
    assert body["output"][0]["content"][0]["type"] == "output_text"


@pytest.mark.asyncio
async def test_responses_with_instructions_field(gateway_client):
    r = await gateway_client.post(
        "/v1/responses",
        json={
            "model": "m",
            "instructions": "be brief",
            "input": "summarize for me",
        },
    )
    assert r.status_code == 200
    txt = r.json()["output_text"]
    assert "summary" in txt.lower() or "summarize" in txt.lower() or "echo" in txt.lower()


@pytest.mark.asyncio
async def test_responses_streaming_emits_response_events(gateway_client):
    async with gateway_client.stream(
        "POST",
        "/v1/responses",
        json={"model": "m", "input": "hello stream", "stream": True},
    ) as r:
        assert r.status_code == 200
        assert "text/event-stream" in r.headers["content-type"]
        events: list[dict] = []
        event_types: list[str] = []
        async for line in r.aiter_lines():
            if line.startswith("event: "):
                event_types.append(line.removeprefix("event: ").strip())
            elif line.startswith("data: ") and not line.endswith("[DONE]"):
                payload = line[len("data: ") :]
                if payload.strip():
                    try:  # noqa: SIM105
                        events.append(json.loads(payload))
                    except json.JSONDecodeError:
                        pass

        # Per Responses streaming spec: response.created, output_text.delta, completed
        assert any("response.created" in e or "created" in e for e in event_types)
        assert any("delta" in e for e in event_types)
        assert any("completed" in e for e in event_types)


@pytest.mark.asyncio
async def test_responses_missing_input_returns_400(gateway_client):
    r = await gateway_client.post("/v1/responses", json={"model": "m"})
    assert r.status_code == 400
