# ci/scripts/compose_up.ps1 — sibling of compose_up.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "compose:up"

ci_run docker compose up -d

ci_done "compose:up"
