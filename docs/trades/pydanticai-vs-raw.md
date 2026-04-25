# PydanticAI vs. raw provider calls

## Context

We need typed structured-output handling. We can either depend on PydanticAI for the orchestration or implement the small slice we need ourselves on top of raw provider calls.

## Options

- **PydanticAI as orchestrator** — Use PydanticAI for tool calling, structured output, retry.
- **Raw provider + thin wrapper** — Implement the small subset we need over the AI-SDK-V3-equivalent surface.
- **LangChain** — Use LangChain Expression Language.

## Criteria

- Footprint
- Type safety
- Lock-in risk
- Test surface
- Long-term maintenance

## Scoring

| Criterion | PydanticAI as orchestrator | Raw provider + thin wrapper | LangChain |
|---|---|---|---|
| Footprint | med | low | high |
| Type safety | high | med | med |
| Lock-in risk | med | low | high |
| Test surface | med | low | high |
| Long-term maintenance | med | low | med |

## Decision

**Raw default**, with PydanticAI available as an optional execution path (`pydantic-ai` extra). The core does not import PydanticAI.

## Consequences

- Consumers who want PydanticAI install `packetforge[pydantic-ai]`.
- The provider surface stays minimal and is easy to mirror in TypeScript.
