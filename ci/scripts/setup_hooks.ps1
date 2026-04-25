# ci/scripts/setup_hooks.ps1 — sibling of setup_hooks.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "setup:hooks"

if (Test-Path ".githooks/install.ps1") { & .githooks/install.ps1 } else { Write-Host "no hooks installer — skipping" }

ci_done "setup:hooks"
