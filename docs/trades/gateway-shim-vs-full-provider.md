# Gateway shim vs. full provider implementation

## Context

OpenCode and `openai-py` both speak OpenAI Chat Completions and Responses. We can either build a full provider implementation or a thin shim that re-exposes our internal endpoint behind the OpenAI surface.

## Options

- **Thin shim** — Translate OpenAI requests to the internal envelope and back.
- **Full provider** — Implement OpenAI's full feature set, including embeddings, files, fine-tunes.

## Criteria

- Coverage of clients
- Code size
- Maintenance burden
- Time to first byte

## Scoring

| Criterion | Thin shim | Full provider |
|---|---|---|
| Coverage of clients | high | high |  |
| Code size | low | high |  |
| Maintenance burden | low | high |  |
| Time to first byte | low | med |  |

## Decision

**Thin shim**. We expose only `/v1/chat/completions`, `/v1/responses`, `/v1/models`, and `/healthz`. Embeddings and other endpoints are out of scope for v0.1.

## Consequences

- OpenCode works out of the box with a one-line config.
- Clients that need embeddings or fine-tunes must talk to a different surface.
