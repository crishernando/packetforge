#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'setup:venv'
$venv = Join-Path $env:PACKETFORGE_REPO_ROOT '.venv'
if (-not (Test-Path $venv)) {
    Write-CiStep "creating .venv"
    Invoke-Ci @('python', '-m', 'venv', $venv)
}
Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'pip', 'install', '--upgrade', 'pip', 'wheel', 'setuptools')
Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'pip', 'install', '-e', '.[dev]')
Write-CiDone 'setup:venv'
