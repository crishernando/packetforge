# ci/scripts/test_provider.ps1 — sibling of test_provider.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:provider"

ci_run $env:PACKETFORGE_PY -m pytest tests/provider -q

ci_done "test:provider"
