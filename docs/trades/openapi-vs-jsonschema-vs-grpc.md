# Contract format

## Context

We need a single source of truth for the gateway HTTP surface and for the TaskPacket data shape.

## Options

- **OpenAPI 3.1 + JSON Schema 2020-12** — OpenAPI 3.1 references JSON Schema natively.
- **OpenAPI 3.0 only** — Older but more tool support.
- **gRPC + protobuf** — Strong typing, but not OpenAI-compatible.

## Criteria

- Client compatibility
- Schema reuse
- Tooling
- Future fit

## Scoring

| Criterion | OpenAPI 3.1 + JSON Schema 2020-12 | OpenAPI 3.0 only | gRPC + protobuf |
|---|---|---|---|
| Client compatibility | high | high | low |
| Schema reuse | high | low | high |
| Tooling | high | high | med |
| Future fit | high | med | med |

## Decision

**OpenAPI 3.1** for the gateway HTTP surface; JSON Schema 2020-12 for `TaskPacket` and per-packet `output_contract`s.

## Consequences

- One schema vocabulary across both halves of the project.
- OpenAPI 3.0-only tools (e.g. some clients) need an upgrade.
