#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'issue-state-sync'
if (-not $env:GH_TOKEN)    { Write-Error 'GH_TOKEN must be set';   exit 1 }
if (-not $env:REPO)        { Write-Error 'REPO must be set';        exit 1 }
if (-not $env:PR_NUMBER)   { Write-Error 'PR_NUMBER must be set';   exit 1 }
if (-not $env:PR_ACTION)   { Write-Error 'PR_ACTION must be set';   exit 1 }
$env:GH_TOKEN = $env:GH_TOKEN
# Extract issue numbers from PR body
$issueNumbers = [regex]::Matches($env:PR_BODY ?? '', '(?i)(?:closes|fixes|resolves)\s+#(\d+)') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique
if (-not $issueNumbers) { Write-Host "No linked issues found."; exit 0 }
Write-CiStep "Linked issues: $($issueNumbers -join ' ')"
foreach ($issue in $issueNumbers) {
    Write-CiStep "Processing issue #$issue -- action: $($env:PR_ACTION)"
    switch ($env:PR_ACTION) {
        { $_ -in 'opened','ready_for_review' } {
            & gh api --method POST "repos/$($env:REPO)/issues/$issue/comments" --field "body=PR #$($env:PR_NUMBER) opened. Issue moved to state:in-review."
        }
        'closed' {
            if ($env:PR_MERGED -eq 'true') {
                & gh api --method PATCH "repos/$($env:REPO)/issues/$issue" --field 'state=closed' --field 'state_reason=completed'
                Write-Host "Issue #$issue closed (merged)."
            } else {
                Write-Host "Issue #$issue reverted to state:ready (PR closed without merge)."
            }
        }
    }
}
Write-CiDone 'issue-state-sync'
