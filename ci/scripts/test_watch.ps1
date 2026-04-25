#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'test:watch'
if (Test-CommandExists 'ptw') {
    Invoke-Ci @('ptw', 'tests/unit', '--', '-q')
} else {
    Write-Host "[info] pytest-watch (ptw) not installed; running once." -ForegroundColor DarkGray
    Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'pytest', 'tests/unit', '-q')
}
