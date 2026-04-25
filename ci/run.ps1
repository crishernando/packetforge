#!/usr/bin/env pwsh
#Requires -Version 7.0
# ci/run.ps1 — cross-platform CI stage launcher (PowerShell/Windows).
#
# Usage:  pwsh ci/run.ps1 <stage>
# Stages: see ci/stages.json
#
# Example:
#   pwsh ci/run.ps1 lint
#   pwsh ci/run.ps1 test-unit
#   pwsh ci/run.ps1 ci-local

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

param(
    [Parameter(Position = 0)]
    [string]$Stage = '',
    [Parameter(ValueFromRemainingArguments)]
    [string[]]$ExtraArgs = @()
)

$repoRoot    = Resolve-Path (Join-Path $PSScriptRoot '..')
$stagesFile  = Join-Path $repoRoot 'ci' 'stages.json'
$scriptsDir  = Join-Path $repoRoot 'ci' 'scripts'

$stages = (Get-Content $stagesFile | ConvertFrom-Json).stages

if (-not $Stage) {
    Write-Host "Usage: pwsh ci/run.ps1 <stage>" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Available stages:" -ForegroundColor Cyan
    foreach ($s in $stages) {
        Write-Host ("  {0,-25} {1}" -f $s.name, $s.description)
    }
    exit 0
}

$entry = $stages | Where-Object { $_.name -eq $Stage } | Select-Object -First 1
if (-not $entry) {
    Write-Error "Unknown stage '$Stage'. Run 'pwsh ci/run.ps1' for a list of available stages."
    exit 1
}

$script = Join-Path $scriptsDir "$($entry.script).ps1"
if (-not (Test-Path $script)) {
    Write-Error "Script not found: $script"
    exit 1
}

& pwsh -NoProfile -File $script @ExtraArgs
exit $LASTEXITCODE
