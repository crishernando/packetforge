"""OpenAI-compatible gateway.

The gateway is a FastAPI app that exposes an OpenAI-shaped surface
(``POST /v1/chat/completions``, ``GET /v1/models``, ``GET /healthz``) over a
non-OpenAI internal endpoint. The ``app_factory`` returns a configured app
suitable for ``uvicorn`` or ``httpx.ASGITransport`` (used in the integration
test suite).
"""

from __future__ import annotations

from packetforge.gateway.app import build_app, create_app
from packetforge.gateway.config import GatewaySettings

__all__ = ["GatewaySettings", "build_app", "create_app"]
