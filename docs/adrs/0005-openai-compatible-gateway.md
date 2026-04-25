# ADR-0005: OpenAI-compatible gateway

- Status: Accepted
- Date: 2025-04-25

## Context

OpenCode and the broad OpenAI client ecosystem expect `/v1/chat/completions`, `/v1/responses`, `/v1/models`.

## Decision

Implement an OpenAI-compatible thin shim that exposes our internal endpoint behind those routes.

## Consequences

- OpenCode works with a one-line `opencode.json` change.
- Embeddings, files, and fine-tunes are out of scope.
