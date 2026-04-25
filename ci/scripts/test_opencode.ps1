# ci/scripts/test_opencode.ps1 — sibling of test_opencode.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:opencode"

ci_run $env:PACKETFORGE_PY -m pytest tests/opencode -q

ci_done "test:opencode"
