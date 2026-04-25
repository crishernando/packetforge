# ci/scripts/test_integration.ps1 — sibling of test_integration.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:integration"

ci_run $env:PACKETFORGE_PY -m pytest tests/integration -q

ci_done "test:integration"
