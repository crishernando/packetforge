# packetforge

[![CI](https://example.com/packetforge/actions/workflows/ci.yml/badge.svg)](https://example.com/packetforge/actions)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](pyproject.toml)
[![Platforms](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)](docs/guides/local-dev.md)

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

**Linux / macOS:**
```bash
git clone https://github.com/crishernando/packetforge
cd packetforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
packetforge --help
```

**Windows (PowerShell 7+):**
```powershell
git clone https://github.com/crishernando/packetforge
cd packetforge
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
packetforge --help
```

### Run the CI pipeline locally

| Shell | Command | Notes |
|-------|---------|-------|
| Linux / macOS | `bash ci/run.sh ci-local` | Full local pipeline |
| Windows (pwsh) | `pwsh ci/run.ps1 ci-local` | Full local pipeline — PowerShell 7 native |
| VS Code | `Ctrl+Shift+P` → **Tasks: Run Task** → **ci-local** | Auto-selects shell per OS |

All stages are defined in [`ci/stages.json`](ci/stages.json). Every `ci/scripts/*.sh`
has a `*.ps1` mirror with identical semantics. No WSL required on Windows. # allow-wsl-mention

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

## Cross-platform support

packetforge automation runs natively on Linux, macOS, and Windows — no compatibility
shim (WSL, Cygwin, MSYS2) required. # allow-wsl-mention

| Capability | Linux / macOS | Windows |
|------------|--------------|---------|
| Python / pip / pytest | bash | pwsh |
| CI stage dispatcher | `bash ci/run.sh <stage>` | `pwsh ci/run.ps1 <stage>` |
| Build targets | `bash ci/run.sh <target>` | `.\ci\build.ps1 <target>` |
| Git hooks | `bash` hooks auto-installed | `.cmd` shims → `.ps1` via `pwsh` |
| VS Code tasks | bash override | pwsh override |
| GitHub Actions | ubuntu-latest | windows-latest (shell: pwsh) |

For detailed Windows setup, see [docs/guides/local-dev.md](docs/guides/local-dev.md).
For the design rationale, see [ADR-0020](docs/adrs/0020-cross-platform-shell-parity.md).

---

## Branch workflow

This project uses a GitFlow-lite model. Branches are created automatically from GitHub
issues — no manual branching needed.

```
main  ──────────────────────────────── (protected, always releasable)
         ↑ release PR
dev   ────────────────────────────────
         ↑ feature PR
feature/0042-add-retry-jitter  ───────
```

See [branch-governance.md](docs/guides/branch-governance.md) and
[issue-driven-development.md](docs/guides/issue-driven-development.md).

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
├── ci/
│   ├── scripts/        # *.sh + *.ps1 pairs (all stages) + lib/*.py helpers
│   ├── stages.json     # registry of all 36 stages
│   ├── run.sh          # bash stage dispatcher
│   └── run.ps1         # pwsh stage dispatcher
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
- **GitFlow-lite + issue-driven automation** — `main`/`dev` protected; feature branches
  created automatically from GitHub issues. See
  [ADR-0017](docs/adrs/0017-gitflow-lite.md) and
  [ADR-0018](docs/adrs/0018-issue-driven-branch-automation.md).
- **Windows-native PowerShell 7+** — all `*.sh` scripts have `*.ps1` mirrors; no WSL # allow-wsl-mention
  dependency anywhere. See
  [ADR-0020](docs/adrs/0020-cross-platform-shell-parity.md).

The full list of trade studies lives in [`docs/trades/`](docs/trades/).

---

## Testing

**Linux / macOS:**
```bash
pytest -q                        # unit + provider conformance + integration (all offline)
pytest -m contract               # OpenAPI contract tests via schemathesis
pytest -m regression             # 7-task behavioral corpus
mkdocs build --strict            # self-documented site
bash ci/run.sh lint              # ruff + mypy + openapi
```

**Windows (PowerShell 7+):**
```powershell
pytest -q                        # same — pytest runs via Python directly
pwsh ci/run.ps1 lint             # ruff + mypy + openapi (PS7 native)
pwsh ci/run.ps1 ci-local         # full local pipeline
```

Every test uses the deterministic `MockAdapter` or a local `httpx.ASGITransport` against
an in-process FastAPI app — zero network calls.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

[Apache-2.0](LICENSE).
