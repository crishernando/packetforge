#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'coverage:report'
$covXml  = Join-Path $env:CI_ARTIFACTS_DIR 'coverage.xml'
$covHtml = Join-Path $env:CI_ARTIFACTS_DIR 'htmlcov'
Invoke-Ci @(
    $env:PACKETFORGE_PY, '-m', 'pytest', 'tests/unit',
    '--cov=packetforge',
    '--cov-report=term',
    "--cov-report=xml:$covXml",
    "--cov-report=html:$covHtml",
    '-q'
)
& $env:PACKETFORGE_PY -m coverage report --skip-empty
Write-CiDone 'coverage:report'
