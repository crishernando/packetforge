#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'test:provider-conformance'
$junit = Join-Path $env:CI_ARTIFACTS_DIR 'junit-provider.xml'
Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'pytest', 'tests/provider_conformance', "--junitxml=$junit", '-q')
Write-CiDone 'test:provider-conformance'
