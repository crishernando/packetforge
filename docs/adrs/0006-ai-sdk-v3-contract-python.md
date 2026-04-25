# ADR-0006: AI-SDK-V3-equivalent contract in Python

- Status: Accepted
- Date: 2025-04-25

## Context

We need a small provider surface in Python that mirrors the TypeScript AI SDK v3 `ProviderV3` / `LanguageModelV3` types so a TS shim round-trips trivially.

## Decision

Define `Prompt`, `PromptPart`, `FinishReason`, `Usage`, `StreamChunk`, `ProviderError` in `packetforge.provider`.

## Consequences

- TypeScript shim is trivial.
- The Python surface is small enough to keep stable across minor versions.
