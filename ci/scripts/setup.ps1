#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'setup:all'
$s = Join-Path $PSScriptRoot
Invoke-Ci @('pwsh', '-NoProfile', '-File', (Join-Path $PSScriptRoot 'setup_venv.ps1'))
Invoke-Ci @('pwsh', '-NoProfile', '-File', (Join-Path $PSScriptRoot 'setup_npm.ps1'))
Invoke-Ci @('pwsh', '-NoProfile', '-File', (Join-Path $PSScriptRoot 'setup_hooks.ps1'))
Write-CiDone 'setup:all'
