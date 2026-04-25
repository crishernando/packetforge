#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'format (ruff format)'
Invoke-CiOptional 'ruff' @('format', 'src', 'tests', 'examples')
Invoke-CiOptional 'ruff' @('check', '--fix', 'src', 'tests')
Write-CiDone 'format'
