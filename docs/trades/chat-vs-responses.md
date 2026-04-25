# Chat vs. Responses

## Context

OpenAI is migrating clients from `/v1/chat/completions` to `/v1/responses`. Both surfaces remain in production use.

## Options

- **Chat only** — Stable, widely supported.
- **Responses only** — Newer, what new clients prefer.
- **Both** — Two routers, one core.

## Criteria

- Client coverage
- Future fit
- Maintenance burden

## Scoring

| Criterion | Chat only | Responses only | Both |
|---|---|---|---|
| Client coverage | med | low | high |
| Future fit | low | high | high |
| Maintenance burden | low | low | med |

## Decision

**Both**, sharing one auth + guard chain and one internal envelope.

## Consequences

- Two translation modules.
- All guards run identically for both endpoints.
