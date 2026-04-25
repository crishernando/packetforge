# ci/scripts/lint.ps1 — sibling of lint.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "lint:all"

& (Join-Path $PSScriptRoot "lint_python.ps1")
& (Join-Path $PSScriptRoot "lint_openapi.ps1")

ci_done "lint:all"
