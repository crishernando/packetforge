# Web framework

## Context

We need a typed Python framework with first-class async, OpenAPI integration, and a reasonable middleware story.

## Options

- **FastAPI** — Mature, large ecosystem, OpenAPI built-in.
- **Litestar** — Newer, opinionated, also typed and async.
- **Starlette only** — Hand-roll routing on bare Starlette.

## Criteria

- Ecosystem
- Type ergonomics
- Maturity
- Middleware story

## Scoring

| Criterion | FastAPI | Litestar | Starlette only |
|---|---|---|---|
| Ecosystem | high | med | med |
| Type ergonomics | high | high | low |
| Maturity | high | med | high |
| Middleware story | high | high | med |

## Decision

**FastAPI**. Starlette is already a transitive dep; Litestar's gains are modest.

## Consequences

- Pydantic v2 is in the request path.
- Middleware is composable via Starlette.
