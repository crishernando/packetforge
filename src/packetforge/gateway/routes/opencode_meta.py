"""``GET /v1/_opencode/meta`` — describe what packetforge advertises to OpenCode.

Returned shape (stable contract used by the OpenCode custom provider)::

    {
      "schema": 1,
      "presets": ["balanced", "frugal", "premium"],
      "proxy_modes": ["direct", "portkey", "helicone", "langfuse", "dash0"],
      "supports_responses_api": true,
      "supports_openai_chat":   true,
      "tools": ["read", "edit", "bash", "grep"],
      "version": "<packetforge-version>"
    }
"""

from __future__ import annotations

from fastapi import APIRouter

from packetforge import __version__
from packetforge_opencode.config import PRESETS
from packetforge_opencode.observability import PROXY_MODES

router = APIRouter()


@router.get("/v1/_opencode/meta", tags=["opencode"])
def opencode_meta() -> dict:
    """Return packetforge's OpenCode capability descriptor."""

    return {
        "schema": 1,
        "presets": sorted(PRESETS.keys()),
        "proxy_modes": sorted(PROXY_MODES.keys()),
        "supports_responses_api": True,
        "supports_openai_chat": True,
        "tools": ["read", "edit", "bash", "grep"],
        "version": __version__,
    }
