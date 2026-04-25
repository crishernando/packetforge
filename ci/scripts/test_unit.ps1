#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'test:unit'
$junit   = Join-Path $env:CI_ARTIFACTS_DIR 'junit-unit.xml'
$covXml  = Join-Path $env:CI_ARTIFACTS_DIR 'coverage-unit.xml'
$covHtml = Join-Path $env:CI_ARTIFACTS_DIR 'htmlcov-unit'
Invoke-Ci @(
    $env:PACKETFORGE_PY, '-m', 'pytest', 'tests/unit',
    "--junitxml=$junit",
    '--cov=packetforge',
    '--cov-report=term-missing',
    "--cov-report=xml:$covXml",
    "--cov-report=html:$covHtml",
    '-q'
)
Write-CiDone 'test:unit'
