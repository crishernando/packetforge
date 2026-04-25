# ci/scripts/format.ps1 — sibling of format.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "format"

ci_run $env:PACKETFORGE_PY -m ruff format src tests

ci_done "format"
