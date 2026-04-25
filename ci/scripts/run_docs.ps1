#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'run:docs-serve'
$port = if ($env:PACKETFORGE_DOCS_PORT) { $env:PACKETFORGE_DOCS_PORT } else { '8000' }
& mkdocs serve --dev-addr "127.0.0.1:$port"
