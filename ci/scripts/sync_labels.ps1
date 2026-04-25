#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'sync-labels'
if (-not $env:GH_TOKEN) { Write-Error 'GH_TOKEN must be set'; exit 1 }
if (-not $env:REPO)     { Write-Error 'REPO must be set'; exit 1 }
$env:GH_TOKEN = $env:GH_TOKEN
$labelsFile = Join-Path $env:PACKETFORGE_REPO_ROOT '.github' 'labels.yml'
& $env:PACKETFORGE_PY - @"
import yaml, subprocess, sys
with open(r'$labelsFile') as f:
    data = yaml.safe_load(f)
errors = []
for label in data.get('labels', []):
    r = subprocess.run(['gh','label','create',label['name'],'--repo','$($env:REPO)','--color',label.get('color','ededed'),'--description',label.get('description',''),'--force'], capture_output=True, text=True)
    if r.returncode == 0: print(f"  ok: {label['name']}")
    else: print(f"  fail: {label['name']}: {r.stderr.strip()}", file=sys.stderr); errors.append(label['name'])
if errors: sys.exit(1)
"@
Write-CiDone 'sync-labels'
