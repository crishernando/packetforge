#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'docs:build (mkdocs --strict)'
$out = Join-Path $env:CI_ARTIFACTS_DIR 'site'
Invoke-Ci @('mkdocs', 'build', '--strict', '--site-dir', $out)
Write-CiDone "docs:build -> $out"
