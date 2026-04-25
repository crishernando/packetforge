# ADR-0010: SSE for streaming

- Status: Accepted
- Date: 2025-04-25

## Context

OpenAI clients (browsers, OpenCode, `openai-py`) all assume SSE for chat-completion streaming.

## Decision

Implement streaming as `text/event-stream` SSE for both `/v1/chat/completions` and `/v1/responses`.

## Consequences

- Existing OpenAI tooling works unmodified.
- WebSocket streaming is a non-goal.
