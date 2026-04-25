# ci/scripts/preview_summary.ps1 — sibling of preview_summary.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "preview:summary"

ci_run $env:PACKETFORGE_PY -m ci.scripts.lib.preview_summary

ci_done "preview:summary"
