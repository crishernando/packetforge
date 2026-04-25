#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'lint:all'
Invoke-Ci @('pwsh', '-NoProfile', '-File', (Join-Path $PSScriptRoot 'lint_python.ps1'))
Invoke-Ci @('pwsh', '-NoProfile', '-File', (Join-Path $PSScriptRoot 'lint_openapi.ps1'))
Write-CiDone 'lint:all'
