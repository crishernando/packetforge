#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'issue-to-branch'

# All slug/label logic lives in the Python helper (platform-agnostic).
$pyHelper = Join-Path $env:PACKETFORGE_REPO_ROOT 'ci' 'scripts' 'lib' 'issue_to_branch.py'

if (-not $env:ISSUE_NUMBER)    { Write-Error 'ISSUE_NUMBER must be set';    exit 1 }
if (-not $env:ISSUE_TITLE)     { Write-Error 'ISSUE_TITLE must be set';     exit 1 }
if (-not $env:ISSUE_LABELS_CSV){ Write-Error 'ISSUE_LABELS_CSV must be set';exit 1 }
if (-not $env:REPO)            { Write-Error 'REPO must be set';            exit 1 }

# Compute branch name via Python helper
$branchName = & $env:PACKETFORGE_PY $pyHelper $env:ISSUE_NUMBER $env:ISSUE_TITLE $env:ISSUE_LABELS_CSV
if ($LASTEXITCODE -ne 0 -or -not $branchName) {
    Write-Error "Could not compute branch name. Ensure the issue has a type:* label."
    exit 1
}
Write-CiStep "Branch name: $branchName"

$baseBranch = if ($env:BASE_BRANCH) { $env:BASE_BRANCH } else { 'dev' }

if ($env:GH_TOKEN) {
    $env:GH_TOKEN = $env:GH_TOKEN

    # Check if branch already exists
    & gh api "repos/$($env:REPO)/git/ref/heads/$branchName" 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Branch '$branchName' already exists — skipping creation."
        exit 0
    }

    # Get base SHA
    $baseRef  = & gh api "repos/$($env:REPO)/git/ref/heads/$baseBranch" | ConvertFrom-Json
    $baseSha  = $baseRef.object.sha

    Write-CiStep "Creating branch $branchName from $baseBranch @ $baseSha"
    & gh api --method POST "repos/$($env:REPO)/git/refs" `
        --field "ref=refs/heads/$branchName" `
        --field "sha=$baseSha"

    # Scaffolding commit content (uses .NET string, no POSIX tools)
    $scaffoldLines = @(
        "# Issue #$($env:ISSUE_NUMBER) — $($env:ISSUE_TITLE)",
        "",
        "> **Scaffolding file — do not delete.**",
        "> Created by issue-to-branch automation on $(Get-Date -Format 'yyyy-MM-ddTHH:mmZ' -AsUTC).",
        "> Branch: ``$branchName``",
        "> This file proves the branch was created from automation (ACID-style state record).",
        "> See ADR-0018.",
        "",
        "## Issue body",
        "",
        ($env:ISSUE_BODY ?? '*(no body provided)*')
    )
    $scaffoldContent = $scaffoldLines -join "`n"
    $encoded = [Convert]::ToBase64String([System.Text.Encoding]::UTF8.GetBytes($scaffoldContent))

    Write-CiStep "Creating scaffolding commit: .issues/$($env:ISSUE_NUMBER).md"
    & gh api --method PUT "repos/$($env:REPO)/contents/.issues/$($env:ISSUE_NUMBER).md" `
        --field "message=chore(automation): scaffold issue #$($env:ISSUE_NUMBER) [skip ci]" `
        --field "content=$encoded" `
        --field "branch=$branchName"

    # Comment on issue — use markdown code fence for checkout cmd
    $commentLines = @(
        "## Branch created",
        "",
        "Branch ``$branchName`` has been created from ``$baseBranch``.",
        "",
        "**Checkout:**",
        '```',
        "git fetch origin",
        "git checkout $branchName",
        '```',
        "",
        "A scaffolding file has been added at ``.issues/$($env:ISSUE_NUMBER).md`` as the durable state record (see ADR-0018).",
        "",
        "When you open a PR, target **``$baseBranch``** — not ``main``."
    )
    $commentBody = $commentLines -join "`n"

    Write-CiStep "Commenting on issue #$($env:ISSUE_NUMBER)"
    & gh api --method POST "repos/$($env:REPO)/issues/$($env:ISSUE_NUMBER)/comments" `
        --field "body=$commentBody"

    # Update labels via Python (JSON manipulation — platform-agnostic)
    $currentLabelsJson = & gh api "repos/$($env:REPO)/issues/$($env:ISSUE_NUMBER)" | ConvertFrom-Json
    $currentLabels = @($currentLabelsJson.labels | ForEach-Object { $_.name })
    $removeSet     = @('state:ready', 'triage')
    $addSet        = @('branch:created', 'state:in-progress')
    $newLabels     = @($currentLabels | Where-Object { $_ -notin $removeSet })
    foreach ($lbl in $addSet) {
        if ($lbl -notin $newLabels) { $newLabels += $lbl }
    }
    $labelsJson = $newLabels | ConvertTo-Json -Compress
    & gh api --method PATCH "repos/$($env:REPO)/issues/$($env:ISSUE_NUMBER)" `
        --field "labels=$labelsJson"

    Write-Host "Branch created and issue updated: $branchName" -ForegroundColor Green
}

Write-CiDone 'issue-to-branch'
