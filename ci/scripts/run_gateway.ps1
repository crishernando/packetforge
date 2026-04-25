# ci/scripts/run_gateway.ps1 — sibling of run_gateway.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "run:gateway"

ci_run $env:PACKETFORGE_PY -m packetforge.cli gateway serve

ci_done "run:gateway"
