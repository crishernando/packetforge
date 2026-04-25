# ci/scripts/test_contract.ps1 — sibling of test_contract.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:contract"

ci_run $env:PACKETFORGE_PY -m pytest tests/contract -q

ci_done "test:contract"
