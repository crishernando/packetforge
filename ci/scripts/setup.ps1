# ci/scripts/setup.ps1 — sibling of setup.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "setup:all"

& (Join-Path $PSScriptRoot "setup_venv.ps1")
& (Join-Path $PSScriptRoot "setup_npm.ps1")
& (Join-Path $PSScriptRoot "setup_hooks.ps1")

ci_done "setup:all"
