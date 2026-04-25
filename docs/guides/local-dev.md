# Local development

packetforge ships a complete VS Code workflow: every CI step is also a Task,
every long-running service has a launch config, and every HTTP endpoint has
a sample `.http` file.

## VS Code Tasks

Open the command palette and run **Tasks: Run Task** to see the full picker.
The tasks live in `.vscode/tasks.json` and call into `ci/scripts/`:

| Task                         | Backing script                       |
|------------------------------|--------------------------------------|
| `pf: setup`                  | `ci/scripts/setup.sh`                |
| `pf: lint`                   | `ci/scripts/lint.sh`                 |
| `pf: format`                 | `ci/scripts/format.sh`               |
| `pf: test:unit`              | `ci/scripts/test_unit.sh`            |
| `pf: test:contract`          | `ci/scripts/test_contract.sh`        |
| `pf: test:integration`       | `ci/scripts/test_integration.sh`     |
| `pf: test:provider`          | `ci/scripts/test_provider.sh`        |
| `pf: test:regression`        | `ci/scripts/test_regression.sh`      |
| `pf: test:all`               | `ci/scripts/test_all.sh`             |
| `pf: ci:local`               | `ci/scripts/ci_local.sh`             |
| `pf: docs:build`             | `ci/scripts/docs.sh`                 |
| `pf: docs:serve`             | `ci/scripts/run_docs.sh`             |
| `pf: run gateway`            | `ci/scripts/run_gateway.sh`          |
| `pf: run mock`               | `ci/scripts/run_mock.sh`             |

The task picker doubles as a discovery surface — every CI step is reachable
without a terminal.

## Debug configurations

`.vscode/launch.json` includes:

- **Debug: gateway (uvicorn)** — runs the FastAPI app under the debugger
  with hot reload. Breakpoints in `packetforge.gateway.routes.chat`
  fire on every request.
- **Debug: mock_internal (uvicorn)** — same, against the mock upstream.
- **Debug: pytest (current file)** — runs the open test file under the
  debugger, asyncio mode auto.
- **Debug: packetforge CLI (--help)** — quick smoke-debug of the click
  entry point.

## `.http` files

Under `examples/`:

- `06_gateway_requests.http` — REST Client snippets for `/v1/chat/completions`,
  streaming and non-streaming, plus error cases.
- `07_skill_invocation.http` — header-bound and body-bound skill examples.

Open them in VS Code with the **REST Client** extension installed
(see `.vscode/extensions.json`) and click *Send Request* above each block.

## Hot reload

Both `packetforge gateway serve` and `packetforge mock serve` accept
`--reload` for `uvicorn`'s file-watcher:

```bash
packetforge gateway serve --reload
```

The default ports are `:8080` (gateway) and `:9090` (mock).

## Pre-commit

```bash
pre-commit install
```

This wires `ruff format`, `ruff check`, and a YAML/JSON linter into your
git commit hook, all delegating to the same `ci/scripts/*.sh` used by CI.
