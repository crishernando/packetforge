# ci/scripts/validate_yaml.ps1 — sibling of validate_yaml.sh.
# Auto-generated thin wrapper; keeps Windows in lock-step with bash CI.

. (Join-Path $PSScriptRoot '_common.ps1')
ci_banner "lint:yaml"

$files = Get-ChildItem -Recurse -Include *.yml, *.yaml -File | Where-Object { $_.FullName -notmatch "\.venv|node_modules|site|dist" }
foreach ($f in $files) { ci_run $env:PACKETFORGE_PY -c "import sys, yaml; yaml.safe_load(open(sys.argv[1], encoding='utf-8').read())" $f.FullName }

ci_done "lint:yaml"
