# Trade Study — Cross-Platform Shell Strategy

## Decision: Parallel `.sh` / `.ps1` with Python helpers for logic

See [ADR-0020](../adrs/0020-cross-platform-shell-parity.md).

## Problem

CI orchestration scripts must work on:
- Linux CI runners (GitHub Actions `ubuntu-latest`, GitLab `python:slim`)
- macOS developer machines
- Windows developer machines (without WSL) # allow-wsl-mention

## Options evaluated

### Option A: Bash-only (require WSL on Windows) # allow-wsl-mention

Keep only `*.sh` scripts. Document WSL as the Windows requirement. # allow-wsl-mention

| Criterion | Assessment |
|-----------|-----------|
| Implementation cost | Low — nothing to add |
| Windows-native experience | Poor — WSL blocked on many corp machines | # allow-wsl-mention
| Corp EDR/AV compatibility | Risky — WSL conflicts with several EDR products | # allow-wsl-mention
| Engineering overhead | Low ongoing |

**Verdict: Rejected.** WSL requires elevated privileges or admin consent on many # allow-wsl-mention
corporate Windows machines. It conflicts with endpoint security stacks (e.g. # allow-wsl-mention
CrowdStrike Falcon, Carbon Black) on certain kernel versions. Adding a second OS # allow-wsl-mention
boundary to support is unacceptable. Git Bash (MINGW64, ships with Git for # allow-wsl-mention
Windows) is the maximum acceptable Windows accommodation for `*.sh` scripts. # allow-wsl-mention

### Option B: Rewrite everything in Python

Replace `*.sh` with `python -m ci.stage_name` equivalents.

| Criterion | Assessment |
|-----------|-----------|
| Cross-platform | Excellent |
| Breaks ADR-0012 (shell-script CI contract) | Yes |
| Subprocess complexity | High — bash one-liners become 20-line Python |
| Familiarity | Mixed — not all engineers want Python CI scripts |
| Logic re-use | Good — Python helpers already used for complex logic |

**Verdict: Partially adopted.** Complex cross-platform logic (slug generation,
YAML parsing, changelog generation, label mapping) lives in `ci/scripts/lib/*.py`.
Shell wrappers remain shell — they just delegate to Python for the hard parts.
Full rewrite rejected because it breaks the shell abstraction contract (ADR-0012).

### Option C: Taskfile or `just`

Replace Make + shell with a cross-platform task runner.

| Criterion | Assessment |
|-----------|-----------|
| Cross-platform | Good (Taskfile has Windows support) |
| Additional binary dep | Yes — `task` or `just` not pre-installed |
| Familiarity | Low — less common than make+bash |
| Does it solve the shell problem? | No — still need shell for complex steps |

**Verdict: Rejected.** Adds a dependency without solving the fundamental issue
(shell scripts still need to run somewhere). The Makefile is kept as a thin
dispatcher; the actual orchestration is in `ci/scripts/*.{sh,ps1}`.

### Option D: Parallel `.sh` / `.ps1` (selected)

Every `ci/scripts/*.sh` has a sibling `ci/scripts/*.ps1`. Logic lives in
`ci/scripts/lib/*.py` (platform-agnostic). The `validate_parity.{sh,ps1}` lint
job enforces that the two directories stay in sync.

| Criterion | Assessment |
|-----------|-----------|
| Windows-native | Excellent — pwsh 7 is first-class |
| Linux/macOS | Unchanged — bash scripts unmodified |
| Logic duplication | Minimal — Python helpers shared by both |
| Maintenance overhead | Low — wrappers are ≤30 lines each |
| Drift prevention | `validate_parity` lint job in CI |
| VS Code integration | Per-OS task overrides auto-select correct shell |

**Verdict: Selected.** Achieves parity without WSL, without rewriting the bash # allow-wsl-mention
scripts, and without adding binary dependencies.
