# ci/scripts/test_watch.ps1 — sibling of test_watch.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:watch"

ci_run $env:PACKETFORGE_PY -m pytest_watch

ci_done "test:watch"
