# Deterministic packets vs. autonomous agents

## Context

Authoring technical documents and specifications by LLM tends to drift between runs. We need a unit of work whose output is constrained, validated, and replayable on a fixed seed and adapter.

## Options

- **Deterministic TaskPacket** — Declarative packet with explicit output contract, acceptance criteria, optional bounded refinement.
- **Autonomous agent loop** — An agent decides its own steps, tools, and stop conditions.
- **Static template only** — Plain string templates with no validation.

## Criteria

- Reproducibility
- Auditability
- Validation strength
- Authoring effort
- Tool compatibility

## Scoring

| Criterion | Deterministic TaskPacket | Autonomous agent loop | Static template only |
|---|---|---|---|
| Reproducibility | high | low | high |
| Auditability | high | low | med |
| Validation strength | high | med | low |
| Authoring effort | med | low | low |
| Tool compatibility | high | med | high |

## Decision

**Deterministic TaskPacket** as the baseline. Autonomous loops are not banned but live behind an opt-in adapter or refinement strategy — never as the default.

## Consequences

- All packets must declare an `output_contract` JSON Schema.
- Refinement is bounded by a max-iterations knob.
- Free-form generation is a non-goal of the packet path; use the gateway directly for that.
