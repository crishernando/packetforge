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

---

## Windows native development

PowerShell 7+ is the supported Windows shell for packetforge. Every `*.sh`
script has a sibling `*.ps1` that produces identical output and artifacts.

### Prerequisites

1. **PowerShell 7+** — download from [github.com/PowerShell/PowerShell](https://github.com/PowerShell/PowerShell/releases). Verify: `pwsh --version` should show `7.x`.
2. **Python 3.12+** — [python.org/downloads](https://www.python.org/downloads/).
3. **Git for Windows** — [gitforwindows.org](https://gitforwindows.org/). Includes Git Bash (MINGW64) as a bonus.
4. **Node.js 20+** (optional, for Spectral OpenAPI linting) — [nodejs.org](https://nodejs.org/).
5. **Docker Desktop** (optional, for `compose-up`) — [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/).

### Getting started (PowerShell)

```powershell
# Clone and set up
git clone https://github.com/crishernando/packetforge.git
cd packetforge

# Full bootstrap (venv + npm + hooks)
pwsh ci/run.ps1 setup

# Or use the build.ps1 target dispatcher:
.\ci\build.ps1 setup
```

### Running tasks

| Goal | PowerShell | Linux/macOS |
|------|-----------|-------------|
| Run unit tests | `.\ci\build.ps1 test-unit` | `make -C ci test-unit` |
| Run linter | `.\ci\build.ps1 lint` | `make -C ci lint` |
| Build docs | `.\ci\build.ps1 docs` | `make -C ci docs` |
| Full pipeline | `.\ci\build.ps1 ci-local` | `make -C ci ci-local` |
| Stage dispatcher | `pwsh ci/run.ps1 <stage>` | `bash ci/run.sh <stage>` |

All stages are listed in `ci/stages.json`.

### VS Code on Windows

The task picker (`Ctrl+Shift+P → Tasks: Run Task`) works identically on all OSes.
VS Code auto-selects the `windows` override (pwsh) or `linux`/`osx` override (bash)
based on your OS. No manual configuration needed.

### Git hooks on Windows

```powershell
# Installs .git/hooks/*.cmd shims that delegate to the .ps1 hooks via pwsh
pwsh -NoProfile -File .githooks/install.ps1

# Or run as part of full setup:
.\ci\build.ps1 setup
```

### Git Bash on Windows (acceptable alternative)

**PowerShell 7+ is the supported Windows shell.** Git Bash (MINGW64, included
with Git for Windows) will also run the `*.sh` scripts as-is and is acceptable
for contributors who prefer a bash-style workflow on Windows. No WSL is # allow-wsl-mention
required or supported.

### Docker Desktop prerequisite

The `compose-up` / `compose-down` tasks require Docker Desktop for Windows.
This is the only task with an additional Windows prerequisite beyond pwsh +
Python + Git.
