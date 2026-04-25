# Architecture overview

packetforge is two cooperating subsystems — the **TaskPacket compiler** and the
**OpenCode-compatible gateway** — that share one execution core, one provider
surface (the AI-SDK-V3-equivalent contract in Python), and one observability model.

```mermaid
graph TD
    subgraph Authoring
        OUT[Outline / spec input] --> CMP[TaskPacket compiler]
        CMP --> PKT[TaskPacket YAML]
    end

    subgraph ExecutionCore
        PKT --> EX[Execution core]
        EX --> ADP[ExecutionAdapter]
        EX --> VAL[Validators + Evaluators]
        EX -. optional .-> RFN[Bounded refinement loop]
    end

    subgraph ProviderSurface
        ADP --> PROV[AI-SDK-V3-equivalent ProviderV3]
        PROV --> LM[LanguageModelV3]
    end

    subgraph GatewayPath
        LM --> GW[Gateway /v1/chat/completions and /v1/responses]
        GW --> AUTH[Auth + guards]
        AUTH --> TR[Translation layer]
        TR --> MOCK[Mock internal endpoint /infer]
    end

    VAL --> PUB[mkdocs publisher]
```

## What each box owns

- **TaskPacket compiler** (`packetforge.packet.compiler`) — takes an outline,
  produces deterministic `TaskPacket` instances with explicit
  `output_contract` JSON Schemas and `acceptance_criteria`.
- **Execution core** (`packetforge.execution.core`) — drives a packet through an
  adapter, validates the response, optionally invokes the refinement loop.
- **Provider surface** (`packetforge.provider`) — Python equivalents of the
  TypeScript AI SDK v3 `ProviderV3` / `LanguageModelV3` types: `Prompt`,
  `PromptPart`, `FinishReason`, `Usage`, `StreamChunk`, error envelope. A
  TypeScript shim can mirror the surface trivially.
- **Gateway** (`packetforge.gateway.app`) — FastAPI app exposing
  `/v1/chat/completions` (OpenAI Chat Completions) and `/v1/responses`
  (OpenAI Responses), plus `/v1/models` and `/healthz`.
- **Auth + guards** — composite of Bearer / OIDC / mTLS, plus per-user
  rate limiting, circuit breaker, redaction, and JSON-schema request validation.
- **Translation layer** — converts between the OpenAI request/response shapes
  and the small internal `prompt_blocks` envelope.
- **Mock internal endpoint** (`packetforge.mock_internal.server`) — a
  deterministic stand-in for the real `GPT-5.4-mini` upstream, with a canned
  responder used by every regression test.

## Two endpoint surfaces, one core

The gateway exposes both `/v1/chat/completions` and `/v1/responses`, sharing the
auth, rate-limit, breaker, redaction, observability, and skill-binding logic.
Only the translation layer differs — see [ADR-0014](../adrs/0014-dual-endpoints-skills.md).

## Why this split

- The execution core never knows whether it is running locally with a `MockAdapter`
  or against the gateway over HTTP. That is the whole point of the AI-SDK-V3-equivalent
  surface.
- The gateway never knows whether the request came from OpenCode, an `openai` Python
  client, or a Python adapter inside this repo. That is the whole point of the
  OpenAI-compatible surface.
- The two halves meet at the *provider contract*, which is small enough to be
  implemented in either language.

See also the [Packet lifecycle](packet-lifecycle.md) and [Gateway flow](gateway-flow.md)
sequence diagrams for request-side detail.
