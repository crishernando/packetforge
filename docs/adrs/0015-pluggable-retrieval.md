# ADR-0015: Pluggable retrieval with no default

- Status: Accepted
- Date: 2025-04-25

## Context

Retrieval is highly stack-specific; a default would force a dependency choice on every consumer.

## Decision

Define a `RetrievalAdapter` ABC; ship Haystack and LlamaIndex implementations as extras. The default install has no retrieval at all.

## Consequences

- Packets that need retrieval declare an adapter.
- Small consumers ship with zero retrieval cost.
