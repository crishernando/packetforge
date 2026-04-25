# ADR-0001: Deterministic packet baseline

- Status: Accepted
- Date: 2025-04-25

## Context

We need a unit of authoring work whose output is reproducible on a fixed seed and adapter.

## Decision

Make the deterministic `TaskPacket` the baseline unit. Autonomous loops are opt-in.

## Consequences

- Every packet declares an `output_contract` JSON Schema and `acceptance_criteria`.
- Refinement is bounded; no unbounded autonomous loops in default execution.
