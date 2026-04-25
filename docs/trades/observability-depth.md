# Observability depth

## Context

Observability adds dependencies (`opentelemetry-*`, `prometheus-client`, `structlog`) that not every consumer wants.

## Options

- **Always-on, all deps** — Ship full observability by default.
- **Hooks with no-op default** — Define interfaces; opt-in implementations behind extras.
- **Logs only** — Plain stdlib logging, no metrics/spans.

## Criteria

- Footprint
- Production fit
- Test cost

## Scoring

| Criterion | Always-on, all deps | Hooks with no-op default | Logs only |
|---|---|---|---|
| Footprint | high | low | low |
| Production fit | high | high | med |
| Test cost | med | low | low |

## Decision

**Hooks with no-op default**. Structured logs are always on, but OTEL spans and Prometheus metrics activate only when the `observability` extra is installed and `enable_metrics=true`.

## Consequences

- Default install stays small.
- Production deployments enable the `observability` extra.
