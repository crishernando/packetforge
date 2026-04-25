# ADR-0016: OTEL hooks with no-op default

- Status: Accepted
- Date: 2025-04-25

## Context

Observability dependencies are not always wanted, but the hooks must be present.

## Decision

Define instrumentation hooks (spans, metrics) with no-op implementations by default. Activating real OTEL or Prometheus requires the `observability` extra.

## Consequences

- Default install stays small.
- Production deploys enable the `observability` extra.
