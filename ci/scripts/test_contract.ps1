#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'test:contract'
$junit = Join-Path $env:CI_ARTIFACTS_DIR 'junit-contract.xml'
Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'pytest', 'tests/contract', '-m', 'contract', "--junitxml=$junit", '-q')
Write-CiDone 'test:contract'
