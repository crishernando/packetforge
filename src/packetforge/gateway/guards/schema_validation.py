"""Validate request bodies against the OpenAPI request schema.

We don't pull in a full OpenAPI runtime here; for the chat-completions request
we maintain a hand-curated JSON Schema (the canonical one lives in
``specs/schemas/chat_completion_request.json``) and validate via ``jsonschema``.

The validator returns a list of errors so the caller can include them in the
HTTP 400 envelope.
"""

from __future__ import annotations

from typing import Any

from jsonschema import Draft202012Validator

_CHAT_REQUEST_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "ChatCompletionRequest",
    "type": "object",
    "required": ["model", "messages"],
    "properties": {
        "model": {"type": "string", "minLength": 1},
        "messages": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["role"],
                "properties": {
                    "role": {"enum": ["system", "user", "assistant", "tool"]},
                    "content": {
                        "oneOf": [
                            {"type": "string"},
                            {"type": "array"},
                            {"type": "null"},
                        ]
                    },
                    "name": {"type": "string"},
                    "tool_call_id": {"type": "string"},
                    "tool_calls": {"type": "array"},
                },
            },
        },
        "stream": {"type": "boolean"},
        "temperature": {"type": "number", "minimum": 0, "maximum": 2},
        "top_p": {"type": "number", "minimum": 0, "maximum": 1},
        "max_tokens": {"type": "integer", "minimum": 1},
        "n": {"type": "integer", "minimum": 1, "maximum": 1},  # we only support 1
        "stop": {"oneOf": [{"type": "string"}, {"type": "array"}]},
        "tools": {"type": "array"},
        "tool_choice": {
            "oneOf": [
                {"enum": ["auto", "none", "required"]},
                {"type": "object"},
            ]
        },
        "response_format": {"type": "object"},
        "seed": {"type": "integer"},
        "user": {"type": "string"},
        "metadata": {"type": "object"},
    },
    "additionalProperties": True,
}


class SchemaValidator:
    """Validate JSON bodies against a schema."""

    def __init__(self, schema: dict[str, Any] | None = None) -> None:
        self.schema = schema or _CHAT_REQUEST_SCHEMA
        self._validator = Draft202012Validator(self.schema)

    def validate(self, body: dict[str, Any]) -> list[str]:
        return [
            f"{'/'.join(str(p) for p in e.absolute_path)}: {e.message}"
            for e in self._validator.iter_errors(body)
        ]


def chat_request_schema() -> dict[str, Any]:
    """Public accessor for the schema (used by docs/OpenAPI export)."""
    return _CHAT_REQUEST_SCHEMA
