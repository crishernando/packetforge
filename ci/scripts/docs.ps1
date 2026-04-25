# ci/scripts/docs.ps1 — sibling of docs.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "docs:build"

if ($env:PAGES_PREFIX) { Write-Host "PAGES_PREFIX=$($env:PAGES_PREFIX)" }
ci_run $env:PACKETFORGE_PY -m mkdocs build --strict

ci_done "docs:build"
