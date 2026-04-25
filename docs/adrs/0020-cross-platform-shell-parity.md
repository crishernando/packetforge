# ADR-0020 — Cross-Platform Shell Parity (PowerShell 7+ and Bash)

| Field       | Value                                   |
|-------------|------------------------------------------|
| Status      | Accepted                                |
| Date        | 2026-04-25                              |
| Deciders    | @crishernando                           |
| Supersedes  | —                                       |

## Context

packetforge has Windows-native engineers on the team. Every developer touchpoint
— cloning the repo, running the full pipeline locally, installing hooks, running
individual test stages — must work natively on Windows without any POSIX
compatibility layer.

The existing CI orchestration (everything under `ci/scripts/*.sh`) runs perfectly
on Linux, macOS, and Git Bash on Windows. The constraint to address is:
Windows engineers who do not use Git Bash need a fully supported path.

## Decision

**Maintain parallel `*.sh` and `*.ps1` siblings for every script under
`ci/scripts/`.**

- `*.sh` scripts are the canonical Linux/macOS path. They also run on Git Bash on Windows.
- `*.ps1` scripts (PowerShell 7+) are the canonical Windows path. They must be
  self-sufficient on a vanilla `Windows + pwsh 7 + Python + Node` install with no
  POSIX layer.
- All real logic that needs to be cross-platform (slug generation, YAML parsing,
  changelog generation, label mapping) lives in `ci/scripts/lib/*.py`. The shell
  wrappers delegate to Python.
- A `ci/scripts/validate_parity.{sh,ps1}` lint job enforces parity in CI on
  every push. It checks: every `.sh` has a `.ps1` peer, every `.ps1` has a `.sh`
  peer, no `.ps1` contains forbidden tokens (`wsl`, `wsl.exe`, `bash.exe`, `grep`, # allow-wsl-mention
  `sed`, `awk` as commands), no docs mention WSL except for the whitelisted # allow-wsl-mention
  rejection block in this ADR.
- `ci/stages.json` is the single registry of all stage names; `ci/run.{sh,ps1}`
  and `ci/build.ps1` dispatch to it.

## Allowable Windows runtimes

1. **PowerShell 7+ (pwsh)** — first-class, the canonical Windows path.
2. **Git Bash (MINGW64, ships with Git for Windows)** — accepted fallback for
   `*.sh` scripts. No special accommodations needed; Git Bash runs bash scripts
   as-is. No extra install required beyond Git for Windows.
3. Nothing else. No Cygwin, no MSYS2 standalone, no Busybox-w32.

## Alternatives considered and rejected

| Alternative | Rejection reason |
|-------------|-----------------|
| **Bash-only + require WSL** | WSL requirement — # allow-wsl-mention — conflicts with corporate EDR/AV stacks on many Windows machines, requires elevated privileges or admin consent to enable, adds a second OS boundary to support, and fragments the Windows experience. Rejected entirely. |
| **Rewrite all CI scripts in Python** | Viable but heavy: Python scripts have more startup overhead for trivial wrapper tasks, break the existing bash-script contract (ADR-0012), and require every contributor to understand Python `subprocess` patterns for what are fundamentally shell tasks. |
| **Taskfile / `just`** | Additional binary dependency, not pre-installed anywhere, less familiar than make+bash+pwsh. Adds complexity without eliminating the shell problem. |
| **Pure pwsh everywhere (drop bash)** | Linux CI runners are bash-native; dropping bash would require installing pwsh on every runner image, adding ~100 MB to image layers and breaking the lean CI contract. |

## Consequences

### Positive
- Windows-native engineers (no Git Bash, no Cygwin) have a fully supported workflow.
- `pwsh ci/run.ps1 <stage>` and `bash ci/run.sh <stage>` are equivalent from a
  user perspective — same banner format, same exit codes, same artifacts.
- VS Code tasks auto-select the correct shell per OS via `windows`/`linux`/`osx`
  overrides, so the task picker is identical for all engineers.
- `validate_parity` catches drift between `.sh` and `.ps1` immediately in CI.

### Negative / mitigations
- Every new CI script must be added twice (`.sh` + `.ps1`). Mitigated by:
  keeping logic in Python helpers, making the shell wrappers ≤30 lines, and
  enforcing parity via `lint:parity` in both GitHub Actions and GitLab CI.
- `.ps1` CRLF vs `.sh` LF requires careful `.gitattributes` configuration
  (already in place).

## Compliance

The `validate_parity.{sh,ps1}` scripts enforce this ADR on every CI run:

```
lint:parity     GitHub Actions  ubuntu-latest   bash ci/scripts/validate_parity.sh
lint:parity     GitLab CI       python:slim     bash ci/scripts/validate_parity.sh
```
