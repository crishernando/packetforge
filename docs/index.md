# packetforge

[![latest](https://img.shields.io/badge/docs-latest-3f51b5)](https://crishernando.github.io/packetforge/)
[![dev](https://img.shields.io/badge/docs-dev_preview-ff9800)](https://crishernando.github.io/packetforge/staging/)
[![GitHub](https://img.shields.io/badge/source-GitHub-181717?logo=github)](https://github.com/crishernando/packetforge)

**What's deployed**: production at the latest tag, dev preview under `/staging/`,
per-PR previews under `/preview/pr-<N>/`. See
[Pages deployment guide](guides/pages-deployment.md).

**packetforge** unifies two complementary ideas in a single Apache-2.0 Python codebase:

1. A **deterministic TaskPacket architecture** for programmatic technical-document and
   specification scaffolding. Packets are declarative units of work with explicit
   acceptance criteria, output contracts, and an optional bounded refinement loop.
2. An **OpenCode-compatible compatibility gateway** that exposes any internal LLM endpoint
   behind an OpenAI-compatible `/v1/chat/completions` and `/v1/responses` surface, with
   SSE streaming, Skills, observability hooks, and AI-SDK-V3-equivalent semantics in
   Python so a TypeScript shim can round-trip trivially.

The two halves share one type system, one observability model, and one docs site.

---

## The two specs it unifies

| Spec                          | What it defines                                                                  | Where it lives                                  |
|-------------------------------|----------------------------------------------------------------------------------|-------------------------------------------------|
| TaskPacket Architecture       | Packet schema, decomposition, validators, refinement, publishing                 | `specs/schemas/taskpacket.json`, `src/packetforge/packet/` |
| OpenCode Gateway Surface      | OpenAI-compatible chat-completions + responses, auth, guards, streaming, skills  | `specs/openapi/gateway.yaml`, `src/packetforge/gateway/`  |

Both surfaces speak the same internal contract: a small JSON shape with `prompt_blocks`,
`tool_invocations`, `stop_signal`, and `token_counts`. Translation layers map
`/v1/chat/completions` and `/v1/responses` onto it.

---

## Four-way orchestration matrix

The same canonical step is callable from four surfaces, all backed by one shell script
per step. This guarantees parity between local dev, GitLab CI, GitHub mirror, and the
VS Code Tasks UX.

| Step              | GitLab CI job              | GitHub Actions step              | VS Code Task                    | Make target          | Backing script               |
|-------------------|----------------------------|----------------------------------|---------------------------------|----------------------|------------------------------|
| Bootstrap venv    | `setup`                    | `setup`                          | `pf: setup`                     | `setup`              | `ci/scripts/setup.sh`        |
| Lint              | `lint`                     | `lint`                           | `pf: lint`                      | `lint`               | `ci/scripts/lint.sh`         |
| Unit tests        | `test:unit`                | `test-unit`                      | `pf: test:unit`                 | `test-unit`          | `ci/scripts/test_unit.sh`    |
| Contract tests    | `test:contract`            | `test-contract`                  | `pf: test:contract`             | `test-contract`      | `ci/scripts/test_contract.sh`|
| Integration tests | `test:integration`         | `test-integration`               | `pf: test:integration`          | `test-integration`   | `ci/scripts/test_integration.sh` |
| Provider conf.    | `test:provider`            | `test-provider`                  | `pf: test:provider`             | `test-provider`      | `ci/scripts/test_provider.sh`|
| Regression        | `test:regression`          | `test-regression`                | `pf: test:regression`           | `test-regression`    | `ci/scripts/test_regression.sh` |
| Build docs        | `pages`                    | `build-docs`                     | `pf: docs:build`                | `docs`               | `ci/scripts/docs.sh`         |
| Run gateway       | n/a                        | n/a                              | `pf: run gateway`               | n/a                  | `ci/scripts/run_gateway.sh`  |
| Run mock          | n/a                        | n/a                              | `pf: run mock`                  | n/a                  | `ci/scripts/run_mock.sh`     |
| Full pipeline     | full pipeline              | full pipeline                    | `pf: ci:local`                  | `ci-local`           | `ci/scripts/ci_local.sh`     |

See [ADR-0011](adrs/0011-gitlab-ci-canonical.md) and [ADR-0012](adrs/0012-shell-script-ci.md).

---

## Quickstart

```bash
pip install -e ".[dev]"
packetforge mock serve &
packetforge gateway serve &
curl -s http://localhost:8080/v1/chat/completions \
    -H 'content-type: application/json' \
    -d '{"model":"gpt-5.4-mini","messages":[{"role":"user","content":"hello"}]}'
```

See the full [Quickstart guide](guides/quickstart.md).

---

## Where to go next

- [Architecture overview](architecture/overview.md) — the system end-to-end.
- [Packet lifecycle](architecture/packet-lifecycle.md) — how a packet flows.
- [Gateway flow](architecture/gateway-flow.md) — request-side traceback.
- [API reference](reference/api.md) — auto-generated from docstrings.
- [ADRs](adrs/index.md) — the 16 decisions that shape the codebase.
- [Trades](trades/index.md) — every fork in the road and why we chose this branch.
