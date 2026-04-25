"""Skill invocation via header AND body field, on both endpoints."""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.integration


@pytest.mark.asyncio
async def test_skill_via_header_chat(gateway_client):
    r = await gateway_client.post(
        "/v1/chat/completions",
        headers={"X-Packetforge-Skill": "explain-diff"},
        json={
            "model": "m",
            "messages": [{"role": "user", "content": "anything"}],
        },
    )
    assert r.status_code == 200
    # Skill prepends a system prompt; mock fallback echoes user text.
    # Header-driven skill should not fail the request; body should contain echo or canned content.
    body = r.json()
    assert body["choices"][0]["finish_reason"] == "stop"


@pytest.mark.asyncio
async def test_skill_via_body_chat(gateway_client):
    r = await gateway_client.post(
        "/v1/chat/completions",
        json={
            "model": "m",
            "messages": [{"role": "user", "content": "summarize the spec"}],
            "skill": "summarize-spec",
        },
    )
    assert r.status_code == 200
    # Mock canned responder reacts to "summarize" in user text → returns a summary block
    txt = r.json()["choices"][0]["message"]["content"]
    assert txt  # non-empty


@pytest.mark.asyncio
async def test_unknown_skill_does_not_break_request(gateway_client):
    r = await gateway_client.post(
        "/v1/chat/completions",
        headers={"X-Packetforge-Skill": "does-not-exist"},
        json={
            "model": "m",
            "messages": [{"role": "user", "content": "hi"}],
        },
    )
    # Per design: unknown skill is ignored, request proceeds.
    assert r.status_code == 200


@pytest.mark.asyncio
async def test_skill_via_header_responses(gateway_client):
    r = await gateway_client.post(
        "/v1/responses",
        headers={"X-Packetforge-Skill": "propose-patch"},
        json={"model": "m", "input": "propose patch please"},
    )
    assert r.status_code == 200
    assert r.json()["status"] == "completed"
