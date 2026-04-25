# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2025-01-15

### Added
- Initial TaskPacket models (id, purpose, decomposition_unit, evidence_scope,
  constraints, output_contract, acceptance_criteria, retry_policy, refinement_policy).
- Jinja2 packet templates, schema validators, LLM-as-judge evaluators, compiler.
- Execution core with `ExecutionAdapter` ABC and three implementations:
  `OpenAICompatAdapter` (httpx), `LiteLLMAdapter` (optional), `MockAdapter`.
- Bounded refinement loop — LangGraph-style StateGraph with nodes
  `generate → grade → enrich → retry`, in-house implementation (no hard LangGraph dep).
- AI-SDK-V3-equivalent provider module: `LanguageModelV3`-like protocol, prompt parts,
  stream events, finish reasons, usage accounting, normalized errors.
- FastAPI gateway: `POST /v1/chat/completions` (sync + SSE), `GET /v1/models`,
  `GET /healthz`. Translates OpenAI requests to/from a non-OpenAI internal shape.
- Guards: bearer+HMAC auth, token-bucket rate limit, regex redaction, schema validation,
  circuit breaker, structured logging with trace_id/request_id.
- Mock internal endpoint with deliberately non-OpenAI shape (`POST /infer`).
- OpenAPI 3.1 gateway spec + Spectral ruleset + JSON Schemas for all public contracts.
- MkDocs Material documentation site with architecture diagrams, guides, 10 trade
  studies, 10 ADRs, walked-through examples.
- Docker Compose orchestrating gateway + mock + docs with healthchecks.
- GitHub Actions CI: ruff, mypy, pytest, schemathesis, mkdocs build --strict, spectral.
- CLI: `packetforge packet run | gateway serve | mock serve | docs serve | schemas export`.

[Unreleased]: https://example.com/packetforge/compare/v0.1.0...HEAD
[0.1.0]: https://example.com/packetforge/releases/tag/v0.1.0
