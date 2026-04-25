# ci/scripts/lint_python.ps1 — sibling of lint_python.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "lint:python"

ci_run $env:PACKETFORGE_PY -m ruff check src tests

ci_done "lint:python"
