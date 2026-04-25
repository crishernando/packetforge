#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'test:all'
foreach ($stage in @('test_unit','test_contract','test_provider','test_integration','test_regression')) {
    Invoke-Ci @('pwsh', '-NoProfile', '-File', (Join-Path $PSScriptRoot "$stage.ps1"))
}
Write-CiDone 'test:all'
