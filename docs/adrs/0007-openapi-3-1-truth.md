# ADR-0007: OpenAPI 3.1 as gateway truth

- Status: Accepted
- Date: 2025-04-25

## Context

We need a single source of truth for the gateway HTTP surface that also references our JSON Schemas.

## Decision

Use OpenAPI 3.1 + JSON Schema 2020-12. The spec at `specs/openapi/gateway.yaml` is canonical; contract tests assert behaviour matches it.

## Consequences

- `TaskPacket` and gateway envelopes share one schema vocabulary.
- OpenAPI 3.0-only tools must upgrade.
