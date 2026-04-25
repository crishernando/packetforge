# ci/scripts/compose_down.ps1 — sibling of compose_down.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "compose:down"

ci_run docker compose down -v

ci_done "compose:down"
