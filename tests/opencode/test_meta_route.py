"""Test the ``GET /v1/_opencode/meta`` route on the gateway."""

from __future__ import annotations

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient


@pytest.fixture()
def client():
    from packetforge.gateway.app import build_app
    app = build_app()
    return TestClient(app)


def test_meta_route_returns_descriptor(client):
    res = client.get("/v1/_opencode/meta")
    assert res.status_code == 200
    payload = res.json()
    assert payload["schema"] == 1
    assert "balanced" in payload["presets"]
    assert "direct" in payload["proxy_modes"]
    assert payload["supports_responses_api"] is True
    assert payload["supports_openai_chat"] is True


def test_meta_route_lists_known_proxies(client):
    payload = client.get("/v1/_opencode/meta").json()
    for name in ("portkey", "helicone", "langfuse", "dash0"):
        assert name in payload["proxy_modes"]
