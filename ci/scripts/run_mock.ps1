# ci/scripts/run_mock.ps1 — sibling of run_mock.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "run:mock"

ci_run $env:PACKETFORGE_PY -m packetforge.cli mock serve

ci_done "run:mock"
