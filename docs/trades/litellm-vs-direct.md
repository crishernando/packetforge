# LiteLLM router vs. direct httpx

## Context

We need to talk to one upstream (mock + real GPT-5.4-mini) but consumers may have heterogeneous deployments.

## Options

- **Direct httpx** — Hand-written OpenAI-compatible client.
- **LiteLLM** — Use the LiteLLM router for provider abstraction.

## Criteria

- Footprint
- Determinism
- Multi-provider support
- Debuggability

## Scoring

| Criterion | Direct httpx | LiteLLM |
|---|---|---|
| Footprint | low | high |  |
| Determinism | high | med |  |
| Multi-provider support | low | high |  |
| Debuggability | high | med |  |

## Decision

**Direct httpx** as the default `OpenAICompatAdapter`. LiteLLM is shipped as a `litellm` extra for users who need its multi-provider abstractions.

## Consequences

- The default adapter has no third-party run-time dependency beyond httpx.
- Switching to LiteLLM is a one-line `Adapter` swap.
