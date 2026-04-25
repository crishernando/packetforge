#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'test:integration'
$junit = Join-Path $env:CI_ARTIFACTS_DIR 'junit-integration.xml'
Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'pytest', 'tests/integration', '-m', 'integration', "--junitxml=$junit", '-q')
Write-CiDone 'test:integration'
