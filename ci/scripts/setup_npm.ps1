#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'setup:npm'
if (-not (Test-CommandExists 'npm')) {
    Write-Host "[skip] npm not on PATH; Node-based linters will be skipped." -ForegroundColor DarkGray
    exit 0
}
$lockFile = Join-Path $env:PACKETFORGE_REPO_ROOT 'package-lock.json'
if (Test-Path $lockFile) {
    Invoke-Ci @('npm', 'ci', '--no-audit', '--no-fund')
} else {
    Invoke-Ci @('npm', 'install', '--no-audit', '--no-fund')
}
Write-CiDone 'setup:npm'
