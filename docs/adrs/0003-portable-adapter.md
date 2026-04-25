# ADR-0003: Portable adapter via LiteLLM + direct

- Status: Accepted
- Date: 2025-04-25

## Context

We need a portable adapter that works against any OpenAI-compatible endpoint, with optional LiteLLM routing.

## Decision

Default `OpenAICompatAdapter` uses direct httpx calls. `LiteLLMAdapter` is shipped behind the `litellm` extra.

## Consequences

- Default has no third-party run-time dependency beyond httpx.
- LiteLLM is a one-line swap when needed.
