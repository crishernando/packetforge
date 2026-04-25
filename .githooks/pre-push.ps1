#!/usr/bin/env pwsh
#Requires -Version 7.0
# .githooks/pre-push.ps1 — run unit tests before pushing (PowerShell 7+).
#
# Mirrors pre-push (bash). See ADR-0020.

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

$branch = & git symbolic-ref --short HEAD 2>$null
if ($LASTEXITCODE -ne 0) { exit 0 }

# Only gate on feature/issue branches
if ($branch -notmatch '^(feature|fix|chore|docs|security)/') { exit 0 }

# Bypass flag
if ($env:GIT_PRE_PUSH_SKIP -eq '1') {
    Write-Host "[pre-push] Skipped via GIT_PRE_PUSH_SKIP=1" -ForegroundColor Yellow
    exit 0
}

Write-Host "[pre-push] Running unit tests before push to $branch..." -ForegroundColor Cyan

$repoRoot   = & git rev-parse --show-toplevel
$testScript = Join-Path $repoRoot 'ci' 'scripts' 'test_unit.ps1'
& pwsh -NoProfile -File $testScript
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[pre-push] Unit tests passed. Proceeding with push." -ForegroundColor Green
exit 0
