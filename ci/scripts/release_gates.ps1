# ci/scripts/release_gates.ps1 — sibling of release_gates.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "release:gates"

& (Join-Path $PSScriptRoot "test_all.ps1")
& (Join-Path $PSScriptRoot "lint.ps1")
& (Join-Path $PSScriptRoot "docs.ps1")

ci_done "release:gates"
