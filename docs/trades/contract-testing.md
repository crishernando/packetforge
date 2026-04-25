# Contract testing strategy

## Context

We need to lock the OpenAPI spec to actual server behaviour. Schemathesis 4.x' loader strongly recommends real HTTP, which is awkward for ASGI tests.

## Options

- **Schemathesis full fuzz** — Property-based fuzzing against the spec.
- **In-house contract harness** — Hand-pick request shapes; validate response payloads against referenced schemas with `jsonschema`.
- **No contract tests** — Rely on unit tests.

## Criteria

- Coverage
- Stability
- ASGI compatibility

## Scoring

| Criterion | Schemathesis full fuzz | In-house contract harness | No contract tests |
|---|---|---|---|
| Coverage | high | med | low |
| Stability | med | high | high |
| ASGI compatibility | low | high | high |

## Decision

**In-house harness** at `tests/contract/test_openapi_contract.py`. Schemathesis remains in `dev` extras for ad-hoc fuzzing against a running gateway.

## Consequences

- Contract tests run inside the same pytest process with `httpx.ASGITransport`.
- Fuzz coverage is a manual `pytest --fuzz` step against a running gateway.
