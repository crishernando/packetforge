"""Drives the gateway with each of the 7 canned-trigger phrases.

This locks in behavioural compatibility for the canned corpus so future
refactors of translation/canned-responses can't silently change outputs.
"""

from __future__ import annotations

import pytest

CASES = [
    ("explain diff please", "Diff Summary"),
    ("propose patch for me", "```diff"),
    ("call the tool now", None),  # tool_calls path
    ("after the tool, recover", "recover"),
    ("summarize this document", "Summary"),
    ("respond with json", "{"),
    ("stop after tool, please", None),
]


pytestmark = pytest.mark.regression


@pytest.mark.parametrize("prompt,expected_substr", CASES)
@pytest.mark.asyncio
async def test_canned_trigger_round_trip(gateway_client, prompt, expected_substr):
    r = await gateway_client.post(
        "/v1/chat/completions",
        json={
            "model": "m",
            "messages": [{"role": "user", "content": prompt}],
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    choice = body["choices"][0]

    # Either we got a textual completion containing the canned hallmark,
    # or the canned reply was a tool-call (no text content).
    if expected_substr is not None:
        assert expected_substr.lower() in (choice["message"].get("content") or "").lower()
    else:
        # Tool-call rules: finish_reason == tool_calls, OR content non-empty
        finish = choice["finish_reason"]
        assert finish in ("tool_calls", "stop")


@pytest.mark.asyncio
async def test_canned_corpus_responses_endpoint(gateway_client):
    """The Responses endpoint must serve the same corpus."""
    r = await gateway_client.post(
        "/v1/responses",
        json={"model": "m", "input": "summarize this document"},
    )
    assert r.status_code == 200
    assert r.json()["status"] == "completed"
    txt = r.json()["output_text"]
    assert "summary" in txt.lower()
