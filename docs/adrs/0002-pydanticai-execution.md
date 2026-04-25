# ADR-0002: PydanticAI execution path

- Status: Accepted
- Date: 2025-04-25

## Context

Typed structured-output handling and tool calling are useful but introduce a hard dependency.

## Decision

Ship a thin native execution core; expose PydanticAI behind a `pydantic-ai` extra.

## Consequences

- Default install does not require PydanticAI.
- Power users `pip install packetforge[pydantic-ai]`.
