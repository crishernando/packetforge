# ci/scripts/package.ps1 — sibling of package.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "package"

ci_run $env:PACKETFORGE_PY -m build

ci_done "package"
