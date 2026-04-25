# ci/scripts/ci_local.ps1 — sibling of ci_local.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "ci:local"

& (Join-Path $PSScriptRoot "lint.ps1")
& (Join-Path $PSScriptRoot "test_all.ps1")
& (Join-Path $PSScriptRoot "docs.ps1")

ci_done "ci:local"
