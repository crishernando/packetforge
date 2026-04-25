# ci/scripts/coverage.ps1 — sibling of coverage.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "coverage"

ci_run $env:PACKETFORGE_PY -m pytest --cov=packetforge --cov-report=term-missing --cov-report="xml:$env:CI_ARTIFACTS_DIR/coverage.xml" -q

ci_done "coverage"
