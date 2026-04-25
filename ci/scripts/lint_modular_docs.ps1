# ci/scripts/lint_modular_docs.ps1 — sibling of lint_modular_docs.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.
[CmdletBinding()] param([string]$Path = 'docs/modular/')

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "lint:modular-docs"

ci_run $env:PACKETFORGE_PY -m packetforge.cli docs lint $Path --format text

ci_done "lint:modular-docs"
