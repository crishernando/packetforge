# ci/scripts/test_all.ps1 — sibling of test_all.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:all"

ci_run $env:PACKETFORGE_PY -m pytest -q

ci_done "test:all"
