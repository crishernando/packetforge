"""Contract tests — gateway responses must match the OpenAPI spec.

We do NOT use schemathesis ASGI here because schemathesis 4.x' loader
emits a strong recommendation to lift the spec via real HTTP. Instead we:

1. Load the YAML spec.
2. Validate response payloads from canonical happy-path requests against
   the schemas referenced under each path's responses.

This is a faithful in-house contract check rather than full fuzzing —
documented as a deliberate trade in trades/contract-testing.md.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import jsonschema
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SPEC_PATH = ROOT / "specs" / "openapi" / "gateway.yaml"


pytestmark = pytest.mark.contract


@pytest.fixture(scope="module")
def spec() -> dict[str, Any]:
    return yaml.safe_load(SPEC_PATH.read_text())


def _resolve_ref(spec: dict[str, Any], ref: str) -> dict[str, Any]:
    assert ref.startswith("#/")
    cur: Any = spec
    for part in ref.removeprefix("#/").split("/"):
        cur = cur[part]
    return cur


def _inline_refs(spec: dict[str, Any], schema: Any) -> Any:
    """Recursively replace $ref pointers with their target objects.

    Sufficient for the small, self-contained gateway.yaml we ship.
    """
    if isinstance(schema, dict):
        if "$ref" in schema and isinstance(schema["$ref"], str):
            return _inline_refs(spec, _resolve_ref(spec, schema["$ref"]))
        return {k: _inline_refs(spec, v) for k, v in schema.items()}
    if isinstance(schema, list):
        return [_inline_refs(spec, v) for v in schema]
    return schema


def _response_schema(spec: dict[str, Any], path: str, method: str, status: str) -> dict[str, Any]:
    op = spec["paths"][path][method.lower()]
    resp = op["responses"][status]
    # Top-level $ref on a response object — resolve it before reading content.
    if isinstance(resp, dict) and "$ref" in resp:
        resp = _resolve_ref(spec, resp["$ref"])
    media = resp["content"]["application/json"]["schema"]
    return _inline_refs(spec, media)


def test_spec_is_valid_yaml_and_has_required_paths(spec):
    paths = spec["paths"]
    assert "/v1/chat/completions" in paths
    assert "/healthz" in paths
    # Spec must declare modern openapi >= 3.1
    assert spec["openapi"].startswith("3.1")


@pytest.mark.asyncio
async def test_chat_response_matches_spec(gateway_client, spec):
    r = await gateway_client.post(
        "/v1/chat/completions",
        json={"model": "m", "messages": [{"role": "user", "content": "hello"}]},
    )
    assert r.status_code == 200
    schema = _response_schema(spec, "/v1/chat/completions", "post", "200")
    jsonschema.validate(instance=r.json(), schema=schema)


@pytest.mark.asyncio
async def test_health_response_matches_spec(gateway_client, spec):
    r = await gateway_client.get("/healthz")
    assert r.status_code == 200
    schema = _response_schema(spec, "/healthz", "get", "200")
    jsonschema.validate(instance=r.json(), schema=schema)


@pytest.mark.asyncio
async def test_chat_400_envelope_matches_spec(gateway_client, spec):
    r = await gateway_client.post("/v1/chat/completions", json={"model": "m"})
    assert r.status_code == 400
    schema = _response_schema(spec, "/v1/chat/completions", "post", "400")
    jsonschema.validate(instance=r.json(), schema=schema)
