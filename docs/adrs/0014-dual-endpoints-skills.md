# ADR-0014: Dual endpoint surfaces + Skills

- Status: Accepted
- Date: 2025-04-25

## Context

OpenAI is migrating clients from `/v1/chat/completions` to `/v1/responses`; both remain in production.

## Decision

Implement both surfaces sharing one auth + guard chain. Add a `Skill` bundle (system prompt, tools, schema, defaults) bindable via header or body.

## Consequences

- Two translation modules, one core.
- Skills are portable across both surfaces and across local adapter calls.
