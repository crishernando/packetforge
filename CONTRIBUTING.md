# Contributing to packetforge

Thank you for your interest in contributing! This project exists as a reference
implementation and welcomes issues, PRs, and trade-study challenges.

## Ground rules

1. **Deterministic behavior is a feature.** Tests must not depend on a live LLM. Use
   `MockAdapter` or `httpx.ASGITransport` against the in-process FastAPI app.
2. **Every public change updates docs.** If you add a public symbol, add a docstring that
   mkdocstrings can surface. If you change a contract, update `specs/openapi/gateway.yaml`
   and the affected JSON Schema in `specs/schemas/`.
3. **Every major design choice gets a trade study + ADR.** We use MADR format under
   `docs/adrs/`. Trade studies go in `docs/trades/` with Context, Options, Criteria,
   Scoring, Decision, Consequences.
4. **No WSL dependency.** All automation must run natively on Linux/macOS bash OR # allow-wsl-mention
   Windows PowerShell 7+ without requiring WSL, Cygwin, or MSYS2. # allow-wsl-mention
   See [ADR-0020](docs/adrs/0020-cross-platform-shell-parity.md).

---

## Prerequisites

### Linux / macOS

| Tool | Minimum version | Notes |
|------|----------------|-------|
| Python | 3.11 | `python --version` |
| Node.js | 20 | Optional — Spectral OpenAPI lint |
| Docker | any | Optional — `compose-up` / `compose-down` |

### Windows

| Tool | Minimum version | Notes |
|------|----------------|-------|
| **PowerShell 7+** | 7.4 | `pwsh --version`. Download from [github.com/PowerShell/PowerShell](https://github.com/PowerShell/PowerShell/releases). **Primary Windows shell.** |
| Python | 3.11 | `python --version` |
| Git for Windows | any | [gitforwindows.org](https://gitforwindows.org/). Git Bash (MINGW64) included as an acceptable alternative for `*.sh` scripts. |
| Node.js | 20 | Optional — Spectral OpenAPI lint |
| Docker Desktop | any | Optional — `compose-up` / `compose-down` |

> **WSL is not required and not supported.** All `*.ps1` scripts are self-sufficient on # allow-wsl-mention
> a vanilla Windows + PowerShell 7 + Python + Node install. No POSIX compatibility layer
> is needed.

---

## Dev setup

### Linux / macOS

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
bash ci/run.sh setup          # installs npm deps + git hooks
```

### Windows (PowerShell 7+)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pwsh ci/run.ps1 setup          # installs npm deps + git hooks (PS7 native)
```

Git hooks are installed as `.git/hooks/*.cmd` shims that delegate to the `.ps1`
hook mirrors via `pwsh`. No Git Bash or bash.exe required.

---

## Running the checks locally

### Linux / macOS

```bash
bash ci/run.sh lint            # ruff + mypy + openapi
bash ci/run.sh test-unit       # pytest unit suite
bash ci/run.sh docs            # mkdocs build --strict
bash ci/run.sh ci-local        # full local pipeline
```

Or use individual scripts directly:

```bash
ruff check src tests
ruff format --check src tests
mypy src
pytest -q
mkdocs build --strict
```

### Windows (PowerShell 7+)

```powershell
pwsh ci/run.ps1 lint           # ruff + mypy + openapi
pwsh ci/run.ps1 test-unit      # pytest unit suite
pwsh ci/run.ps1 docs           # mkdocs build --strict
pwsh ci/run.ps1 ci-local       # full local pipeline
```

Or use the build dispatcher:

```powershell
.\ci\build.ps1 lint
.\ci\build.ps1 test-unit
.\ci\build.ps1 docs
.\ci\build.ps1 ci-local
```

All stages are defined in `ci/stages.json`. Every `ci/scripts/*.sh` has a `*.ps1`
mirror with identical semantics. Complex cross-platform logic lives in
`ci/scripts/lib/*.py` and is called by both shells.

---

## Branch workflow

This project uses a GitFlow-lite model:

- **`main`** — protected, always releasable. Direct pushes are blocked.
- **`dev`** — integration branch. Feature/fix/chore branches merge here via PR.
- **`feature/*`, `fix/*`, `chore/*`** — short-lived, created automatically from
  GitHub issues labeled `state:ready`.

For the full workflow, see [branch-governance.md](docs/guides/branch-governance.md)
and [issue-driven-development.md](docs/guides/issue-driven-development.md).

---

## Pull-request checklist

- [ ] Branch created from `dev` (never directly from `main`)
- [ ] `ruff check` clean
- [ ] `mypy` clean
- [ ] `pytest -q` green (add/update tests for your change)
- [ ] `mkdocs build --strict` green
- [ ] Windows parity: `pwsh ci/run.ps1 ci-local` green (or CI `test-unit-windows` job passes)
- [ ] If a public contract changed: OpenAPI + JSON Schema updated, Spectral passes
- [ ] If a new major choice was made: ADR + trade study added
- [ ] CHANGELOG entry under `[Unreleased]`
- [ ] PR title follows Conventional Commits format

---

## Commit style

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(gateway): add circuit-breaker cooldown jitter
fix(packet): strict-mode Jinja undefined raises, not silently renders
docs(adrs): add ADR-0011 on retry backoff strategy
chore(ci): update parity validator to check PS1 forbidden tokens
```

Valid types: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `perf`, `ci`,
`build`, `style`, `revert`, `release`. See `.commitlintrc.json` for the full list.

The `commit-msg` hook validates format locally. On Windows, it runs via the
`.git/hooks/commit-msg.cmd` shim → `.githooks/commit-msg.ps1`.

---

## Parity validator

To verify that every `*.sh` script has a `*.ps1` mirror and no PS1 file
contains forbidden tokens (bash utilities, WSL references, heredocs): # allow-wsl-mention

```bash
bash ci/scripts/validate_parity.sh
```

```powershell
pwsh ci/scripts/validate_parity.ps1
```

Both scripts exit 0 on success and print a detailed issue list on failure.

---

## Reporting bugs

Please include: packetforge version, Python version, OS + shell (e.g., "Windows /
PowerShell 7.4"), a minimal reproduction (ideally a `pytest` case using
`MockAdapter`), and expected vs. observed behavior.

Open an issue using the [Bug Report template](.github/ISSUE_TEMPLATE/bug.yml).
