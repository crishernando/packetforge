#!/usr/bin/env pwsh
#Requires -Version 7.0
# .githooks/prepare-commit-msg.ps1 — auto-prepend issue number (PowerShell 7+).
#
# Mirrors prepare-commit-msg (bash). See ADR-0020.

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

param(
    [string]$CommitMsgFile = '',
    [string]$CommitSource  = ''
)
if (-not $CommitMsgFile -and $args.Count -gt 0) { $CommitMsgFile = $args[0] }
if (-not $CommitSource  -and $args.Count -gt 1) { $CommitSource  = $args[1] }

if ($CommitSource -in @('merge', 'squash')) { exit 0 }

# Parse issue number from branch name: <type>/<NNNN>-<slug>
$branch = & git symbolic-ref --short HEAD 2>$null
if ($LASTEXITCODE -ne 0 -or -not $branch) { exit 0 }

$issueMatch = [regex]::Match($branch, '(?<=/)\d{4}(?=-)')
if (-not $issueMatch.Success) { exit 0 }

$issueNum         = $issueMatch.Value
$issueNumStripped = $issueNum.TrimStart('0')

$currentMsg = Get-Content $CommitMsgFile -Raw
$firstLine  = ($currentMsg -split "`n")[0].Trim()

$alreadyRefs = $firstLine -match "#$issueNumStripped|^(feat|fix|chore|docs|refactor|test|ci|build|perf|revert|security|release)"
if ($alreadyRefs) { exit 0 }

$newMsg = "$currentMsg`n`nRefs: #$issueNumStripped`n"
Set-Content -Path $CommitMsgFile -Value $newMsg -Encoding UTF8 -NoNewline

exit 0
