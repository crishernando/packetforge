# ADR-0004: LangGraph optional refinement

- Status: Accepted
- Date: 2025-04-25

## Context

The bounded refinement loop benefits from a state-machine library, but LangGraph adds weight.

## Decision

Default refinement is a small `for` loop. LangGraph is wired behind the `langgraph` extra.

## Consequences

- Refinement remains trivial to mock and reason about.
- Power users opt into LangGraph without a fork.
