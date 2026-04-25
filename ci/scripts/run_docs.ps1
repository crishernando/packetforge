# ci/scripts/run_docs.ps1 — sibling of run_docs.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "run:docs"

ci_run $env:PACKETFORGE_PY -m mkdocs serve

ci_done "run:docs"
