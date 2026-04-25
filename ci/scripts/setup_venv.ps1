# ci/scripts/setup_venv.ps1 — sibling of setup_venv.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "setup:venv"

if (-not (Test-Path ".venv")) { & $env:PACKETFORGE_PY -m venv .venv }
ci_run $env:PACKETFORGE_PY -m pip install --upgrade pip
ci_run $env:PACKETFORGE_PY -m pip install -e ".[dev,docs]"

ci_done "setup:venv"
