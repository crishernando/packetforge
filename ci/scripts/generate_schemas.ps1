# ci/scripts/generate_schemas.ps1 — sibling of generate_schemas.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "schemas"

ci_run $env:PACKETFORGE_PY -m packetforge.cli schemas export ./schemas

ci_done "schemas"
