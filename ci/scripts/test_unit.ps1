# ci/scripts/test_unit.ps1 — sibling of test_unit.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "test:unit"

ci_run $env:PACKETFORGE_PY -m pytest tests/unit --junitxml="$env:CI_ARTIFACTS_DIR/junit-unit.xml" --cov=packetforge --cov-report=term-missing --cov-report="xml:$env:CI_ARTIFACTS_DIR/coverage-unit.xml" --cov-report="html:$env:CI_ARTIFACTS_DIR/htmlcov-unit" -q

ci_done "test:unit"
