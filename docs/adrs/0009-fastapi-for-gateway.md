# ADR-0009: FastAPI for gateway

- Status: Accepted
- Date: 2025-04-25

## Context

We need a typed Python web framework with first-class async, OpenAPI integration, and a reasonable middleware story.

## Decision

Use FastAPI on Starlette + Pydantic v2.

## Consequences

- Pydantic v2 is in the request path.
- Middleware is composable via Starlette.
