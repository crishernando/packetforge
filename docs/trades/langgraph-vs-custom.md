# LangGraph vs. custom refinement loop

## Context

The packet refinement loop needs branching, retries, and bounded steps. LangGraph provides this off-the-shelf; we can also write the small loop ourselves.

## Options

- **LangGraph** — Use LangGraph for the refinement state machine.
- **Custom loop** — Hand-written bounded for-loop with critique injection.

## Criteria

- Footprint
- Determinism
- Observability
- Flexibility

## Scoring

| Criterion | LangGraph | Custom loop |
|---|---|---|
| Footprint | low | high |  |
| Determinism | high | med |  |
| Observability | high | med |  |
| Flexibility | med | high |  |

## Decision

**Custom loop** as the default; LangGraph is wired as an optional adapter behind the `langgraph` extra. The default is one short `for` loop in `packetforge.execution.refinement`.

## Consequences

- Refinement remains trivial to reason about and to mock.
- Power users can opt into LangGraph for richer state machines without forking.
