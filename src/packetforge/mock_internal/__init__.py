"""Mock internal "GPT-5.4-mini" endpoint with deliberately non-OpenAI shape.

Exposes ``POST /infer`` returning either a JSON body or an SSE stream when
the request body has ``"stream": true``. Used for end-to-end tests, the
Docker Compose demo, and to drive the OpenAPI contract test against the
gateway translation layer.
"""

from __future__ import annotations

from packetforge.mock_internal.canned_responses import default_responder
from packetforge.mock_internal.server import build_mock_app, create_mock_app

__all__ = ["build_mock_app", "create_mock_app", "default_responder"]
