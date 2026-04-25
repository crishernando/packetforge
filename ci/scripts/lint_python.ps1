#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'lint:python (ruff + mypy)'
Invoke-CiOptional 'ruff' @('check', 'src', 'tests')
Invoke-CiOptional 'ruff' @('format', '--check', 'src', 'tests')
if (Test-CommandExists 'mypy') {
    try {
        & mypy src
        if ($LASTEXITCODE -ne 0) { Write-Host "`n[warn] mypy reported issues (advisory; not gating)" -ForegroundColor Yellow }
    } catch { Write-Host "`n[warn] mypy failed (advisory)" -ForegroundColor Yellow }
} else {
    Write-Host "[skip] mypy not on PATH" -ForegroundColor DarkGray
}
Write-CiDone 'lint:python'
