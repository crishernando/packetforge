# ci/scripts/test_modular_docs.ps1 — sibling of test_modular_docs.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:modular-docs"

ci_run $env:PACKETFORGE_PY -m pytest tests/modular_docs -q

ci_done "test:modular-docs"
