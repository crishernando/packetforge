# ci/scripts/setup_npm.ps1 — sibling of setup_npm.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "setup:npm"

if (Get-Command npm -ErrorAction SilentlyContinue) { ci_run npm install --no-audit --no-fund }
else { Write-Host "npm not found — skipping (spectral is advisory)" }

ci_done "setup:npm"
