#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'lint:openapi (Spectral)'
$spec    = Join-Path $env:PACKETFORGE_REPO_ROOT 'specs' 'openapi' 'gateway.yaml'
$ruleset = Join-Path $env:PACKETFORGE_REPO_ROOT 'specs' 'spectral.yaml'
if (-not (Test-Path $spec)) { Write-Error "[fail] OpenAPI spec missing: $spec"; exit 2 }
Write-CiStep "validating $spec parses as YAML"
& $env:PACKETFORGE_PY -c @"
import yaml
with open(r'$spec', encoding='utf-8') as f:
    data = yaml.safe_load(f)
assert isinstance(data, dict), 'OpenAPI doc must be a YAML mapping'
assert data.get('openapi','').startswith('3.'), 'openapi version must be 3.x'
print('[ok] OpenAPI YAML parses; openapi:', data.get('openapi'))
"@
if (Test-CommandExists 'npx') {
    if ((& npx --no-install --yes '@stoplight/spectral-cli' --version 2>$null; $LASTEXITCODE) -eq 0) {
        Invoke-Ci @('npx', '--no-install', '@stoplight/spectral-cli', 'lint', '--ruleset', $ruleset, $spec)
    } else {
        Write-Host "[skip] @stoplight/spectral-cli not installed; run setup_npm.ps1 first." -ForegroundColor DarkGray
    }
} else {
    Write-Host "[skip] npx not on PATH; Spectral lint skipped." -ForegroundColor DarkGray
}
Write-CiDone 'lint:openapi'
