# Pluggable retrieval with no default

## Context

Retrieval is highly opinionated and stack-specific. Shipping a default would force a dependency choice on every consumer.

## Options

- **In-memory only** — A trivial in-memory store as the default.
- **Haystack default** — Real Haystack pipeline as default.
- **LlamaIndex default** — Real LlamaIndex retriever as default.
- **Pluggable, no default** — Define a `RetrievalAdapter` ABC; ship Haystack and LlamaIndex implementations as extras.

## Criteria

- Footprint
- Flexibility
- Lock-in risk
- Test surface

## Scoring

| Criterion | In-memory only | Haystack default | LlamaIndex default | Pluggable, no default |
|---|---|---|---|---|
| Footprint | low | high | high | low |
| Flexibility | low | med | med | high |
| Lock-in risk | low | high | high | low |
| Test surface | low | high | high | low |

## Decision

**Pluggable** with an in-memory adapter for tests, plus optional `retrieval-haystack` and `retrieval-llamaindex` extras. No retrieval is wired in by default.

## Consequences

- Packets that need retrieval must declare an adapter.
- Small consumers ship with zero retrieval cost.
