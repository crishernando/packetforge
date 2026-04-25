#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'ci:local -- full pipeline mirror'
foreach ($stage in @('lint','test_unit','test_provider','test_integration','test_regression','test_contract','coverage','docs','package','generate_schemas','validate_yaml')) {
    Invoke-Ci @('pwsh', '-NoProfile', '-File', (Join-Path $PSScriptRoot "$stage.ps1"))
}
Write-CiBanner "ci:local OK -- artifacts in $env:CI_ARTIFACTS_DIR"
Get-ChildItem $env:CI_ARTIFACTS_DIR -ErrorAction SilentlyContinue | Format-Table Name
