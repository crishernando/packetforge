# ci/scripts/lint_openapi.ps1 — sibling of lint_openapi.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "lint:openapi"

if (Get-Command npx -ErrorAction SilentlyContinue) { ci_run npx --yes @stoplight/spectral-cli lint openapi/openapi.yaml }
else { Write-Host "npx not found — spectral is advisory, skipping" }

ci_done "lint:openapi"
