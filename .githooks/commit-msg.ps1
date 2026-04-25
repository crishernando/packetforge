#!/usr/bin/env pwsh
#Requires -Version 7.0
# .githooks/commit-msg.ps1 — Conventional Commits validator (PowerShell 7+).
#
# Installed on Windows via .githooks/install.ps1. Mirrors commit-msg (bash).
# See docs/adrs/0019-conventional-commits.md and ADR-0020.

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

param([string]$CommitMsgFile = '')

if (-not $CommitMsgFile -and $args.Count -gt 0) { $CommitMsgFile = $args[0] }
if (-not $CommitMsgFile) { Write-Error "Usage: commit-msg.ps1 <commit-msg-file>"; exit 1 }

$commitMsg = Get-Content $CommitMsgFile -Raw -ErrorAction Stop
$firstLine = ($commitMsg -split "`n")[0].Trim()

# Skip merge/revert/squash commits
if ($firstLine -match '^(Merge |Revert |Squash )') { exit 0 }

# Bypass flag
if ($env:GIT_COMMIT_MSG_SKIP -eq '1') { exit 0 }

$pattern = '^(feat|fix|chore|docs|refactor|test|ci|build|perf|revert|security|release)(\([^)]+\))?(!)?: .{1,100}'

if ($firstLine -notmatch $pattern) {
    Write-Host ""
    Write-Host "ERROR: Commit message does not follow Conventional Commits format." -ForegroundColor Red
    Write-Host ""
    Write-Host "  Expected:  <type>[(<scope>)][!]: <description>"
    Write-Host "  Received:  $firstLine"
    Write-Host ""
    Write-Host "  Valid types: feat fix chore docs refactor test ci build perf revert security release"
    Write-Host ""
    Write-Host "  Example:   feat(gateway): add streaming support"
    Write-Host "  To skip:   `$env:GIT_COMMIT_MSG_SKIP=1 git commit ..."
    Write-Host ""
    exit 1
}

exit 0
