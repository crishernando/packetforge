#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'build:schemas'
$out = Join-Path $env:CI_ARTIFACTS_DIR 'schemas'
New-Item -ItemType Directory -Force -Path $out | Out-Null
Invoke-Ci @($env:PACKETFORGE_PY, '-m', 'packetforge.cli', 'schemas', 'export', $out)
Get-ChildItem $out | Format-Table Name
Write-CiDone "build:schemas -> $out"
