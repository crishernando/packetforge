# ci/scripts/test_install.ps1 — sibling of test_install.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:install"

ci_run $env:PACKETFORGE_PY -m pytest tests/install -q

ci_done "test:install"
