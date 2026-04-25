#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'lint:commits'
if (-not (Test-CommandExists 'node')) { Write-Host "[skip] Node.js not on PATH." -ForegroundColor DarkGray; exit 0 }
if (-not (Test-CommandExists 'npx'))  { Write-Host "[skip] npx not found." -ForegroundColor DarkGray; exit 0 }
$toRef   = if ($env:TO_REF)   { $env:TO_REF }   else { 'HEAD' }
$fromRef = if ($env:FROM_REF) { $env:FROM_REF } else {
    $candidates = @('origin/dev','origin/main','HEAD~1')
    $found = 'HEAD~1'
    foreach ($c in $candidates) {
        $null = & git rev-parse --verify $c 2>$null
        if ($LASTEXITCODE -eq 0) { $found = $c; break }
    }
    $found
}
Write-CiStep "Linting commits: $fromRef..$toRef"
$config = Join-Path $env:PACKETFORGE_REPO_ROOT '.commitlintrc.json'
Invoke-Ci @('npx', '--yes', 'commitlint', '--config', $config, '--from', $fromRef, '--to', $toRef, '--verbose')
Write-CiDone 'lint:commits'
