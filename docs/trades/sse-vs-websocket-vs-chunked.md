# Streaming transport

## Context

OpenAI clients expect streaming over SSE. Browsers, OpenCode, and `openai-py` all assume SSE for chat completions.

## Options

- **SSE (text/event-stream)** — OpenAI-compatible default.
- **WebSocket** — Full duplex; requires a different client.
- **HTTP chunked transfer** — Plain chunked body; non-standard for chat completions.

## Criteria

- Client compatibility
- Server complexity
- Reverse-proxy friendliness

## Scoring

| Criterion | SSE (text/event-stream) | WebSocket | HTTP chunked transfer |
|---|---|---|---|
| Client compatibility | high | low | low |
| Server complexity | low | med | low |
| Reverse-proxy friendliness | high | med | high |

## Decision

**SSE** for `/v1/chat/completions` and `/v1/responses` streaming.

## Consequences

- Existing OpenAI tooling works unmodified.
- WebSocket support is a non-goal for v0.1.
