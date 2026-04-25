# packetforge

[![CI](https://example.com/packetforge/actions/workflows/ci.yml/badge.svg)](https://example.com/packetforge/actions)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)

**packetforge** is an Apache-2.0 Python project that unifies two complementary ideas into a
single coherent codebase:

1. A **deterministic TaskPacket architecture** for programmatic technical-document and
   specification scaffolding: packets are declarative units of work with explicit
   acceptance criteria, output contracts, and an optional bounded refinement loop.
2. An **OpenCode-compatible compatibility gateway** that exposes any internal LLM endpoint
   (here: `GPT-5.4-mini`) behind an OpenAI-compatible `/v1/chat/completions` surface, with
   SSE streaming and semantics mirrored from the TypeScript **AI SDK V3** provider contract
   (`ProviderV3` / `LanguageModelV3`) so a TS shim can round-trip trivially.

The two halves share one type system, one observability model, and one docs site.

> **Why both?** Authoring deterministic packets requires a *callable, contract-stable*
> model endpoint. The gateway provides exactly that. The gateway in turn benefits from
> packet-driven regression tests that exercise real request/response shapes.

---

## Quickstart

### Install from source

```bash
git clone https://example.com/packetforge
cd packetforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
packetforge --help
```

### Run the end-to-end demo (no Docker)

```bash
# terminal 1 — mock "internal" GPT-5.4-mini endpoint on :9090
packetforge mock serve

# terminal 2 — OpenAI-compatible gateway on :8080, pointing at the mock
PACKETFORGE_INTERNAL_ENDPOINT=http://localhost:9090/infer packetforge gateway serve

# terminal 3 — hit it like any OpenAI-compatible API
bash examples/03_gateway_curl.sh
```

### Run everything in Docker

```bash
docker compose up --build
# gateway:   http://localhost:8080/v1/chat/completions
# mock:      http://localhost:9090/infer
# docs:      http://localhost:8000
```

### Run a TaskPacket

```bash
packetforge packet run examples/packet_summarize.yaml
```

### Point OpenCode at it

Drop [`examples/05_opencode_config.json`](examples/05_opencode_config.json) into
`~/.config/opencode/opencode.json`. It registers the gateway as a provider with base URL
`http://localhost:8080/v1` and model alias `gpt-5.4-mini`.

---

## Architecture at a glance

```mermaid
flowchart LR
    A[TaskPacket YAML] --> B[compiler]
    B --> C[execution core]
    C -->|adapter| D[openai_compat httpx client]
    D --> E[gateway :8080]
    E -->|translation| F[mock_internal :9090]
    C -->|optional| G[bounded refinement loop]
    C --> H[validators + evaluators]
    H -->|accepted| I[mkdocs publisher]
```

See [`docs/architecture/`](docs/architecture/) for full diagrams.

---

## Layout

```
packetforge/
├── src/packetforge/
│   ├── packet/         # TaskPacket, templates, validators, evaluators, compiler
│   ├── execution/      # core + adapters (openai_compat, litellm, mock) + refinement
│   ├── provider/       # AI-SDK-V3-equivalent semantics in Python
│   ├── gateway/        # FastAPI app, routes, guards, translation, streaming
│   ├── mock_internal/  # non-OpenAI-shaped reference endpoint
│   ├── publishing/     # MkDocs output publisher
│   └── cli.py
├── specs/              # OpenAPI 3.1 + JSON Schemas + Spectral ruleset
├── tests/              # unit, contract, provider_conformance, integration, regression
├── docs/               # MkDocs Material site (architecture, guides, trades, ADRs)
└── examples/
```

---

## Key design decisions

- **Deterministic packets over autonomous agents** — every unit of work declares its
  acceptance criteria and output contract; non-conforming outputs are retried or
  rejected, never silently accepted. See
  [ADR-0001](docs/adrs/ADR-0001-deterministic-packets.md).
- **PydanticAI-style validation** at the boundary — outputs are parsed into strict
  Pydantic models before anything downstream sees them. See
  [ADR-0002](docs/adrs/ADR-0002-pydantic-ai.md).
- **Gateway shim, not a custom TS AI SDK provider** — we mirror the `LanguageModelV3`
  contract in Python so any OpenAI-compatible client (including OpenCode, LangChain,
  Vercel AI SDK with `@ai-sdk/openai-compatible`) works unmodified. See
  [ADR-0005](docs/adrs/ADR-0005-gateway-shim.md).
- **SSE, not WebSockets** — matches the OpenAI surface and `ai-sdk` streaming semantics.
  See [ADR-0008](docs/adrs/ADR-0008-sse.md).
- **OpenAPI 3.1 as the contract** — Spectral-linted, schemathesis-tested, vendored as
  [`specs/openapi/gateway.yaml`](specs/openapi/gateway.yaml). See
  [ADR-0010](docs/adrs/ADR-0010-openapi.md).

The full list of trade studies lives in [`docs/trades/`](docs/trades/).

---

## Testing

```bash
pytest -q                 # unit + provider conformance + integration (all offline)
pytest -m contract        # OpenAPI contract tests via schemathesis
pytest -m regression      # 7-task behavioral corpus
mkdocs build --strict     # self-documented site
bash scripts/lint_openapi.sh   # Spectral (requires npx if available)
```

Every test uses the deterministic `MockAdapter` or a local `httpx.ASGITransport` against
an in-process FastAPI app — zero network calls.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

[Apache-2.0](LICENSE).
