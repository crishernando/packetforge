# ci/scripts/test_regression.ps1 — sibling of test_regression.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:regression"

ci_run $env:PACKETFORGE_PY -m pytest tests/regression -q

ci_done "test:regression"
