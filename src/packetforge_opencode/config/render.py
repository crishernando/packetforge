"""Serialize OpencodeConfig to JSON / JSONC strings."""

from __future__ import annotations

import json

from packetforge_opencode.config.models import OpencodeConfig


def render_json(config: OpencodeConfig) -> str:
    """Render the canonical JSON form (sorted keys, two-space indent)."""

    return json.dumps(config.to_dict(), indent=2, sort_keys=True) + "\n"


def render_jsonc(config: OpencodeConfig, *, header_comment: str | None = None) -> str:
    """Render JSONC with an optional ``//`` header comment.

    OpenCode accepts JSONC, which is helpful for embedding the preset
    name and provenance directly in the file users will edit.
    """

    body = render_json(config)
    if not header_comment:
        return body
    lines = ["// " + line for line in header_comment.splitlines() if line.strip()]
    return "\n".join(lines) + "\n" + body
