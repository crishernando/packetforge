#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'release-pr'
if (-not $env:RELEASE_VERSION) { Write-Error 'RELEASE_VERSION must be set'; exit 1 }
if (-not $env:REPO)            { Write-Error 'REPO must be set'; exit 1 }
$headBranch = if ($env:HEAD_BRANCH) { $env:HEAD_BRANCH } else { 'dev' }
$baseBranch = if ($env:BASE_BRANCH) { $env:BASE_BRANCH } else { 'main' }
$releaseTag = "v$($env:RELEASE_VERSION)"
$prTitle    = "release: $releaseTag"
Write-CiStep "Generating changelog"
$changelogScript = Join-Path $PSScriptRoot 'changelog_update.ps1'
$changelog = & pwsh -NoProfile -File $changelogScript -Stdout
Write-CiStep "Creating release PR: $prTitle"
if ($env:GH_TOKEN) {
    $env:GH_TOKEN = $env:GH_TOKEN
    $templateFile = Join-Path $env:PACKETFORGE_REPO_ROOT '.github' 'PULL_REQUEST_TEMPLATE' 'release.md'
    $prBody = (Get-Content $templateFile -Raw -ErrorAction SilentlyContinue) -replace '\(auto-populated\)', $changelog
    $prBody = $prBody -replace 'vX\.Y\.Z', $releaseTag -replace 'X\.Y\.Z', $env:RELEASE_VERSION
    $prUrl = & gh pr create --repo $env:REPO --base $baseBranch --head $headBranch --title $prTitle --body $prBody --label 'type:release' --label 'release-candidate'
    Write-Host "Release PR created: $prUrl"
} elseif ($env:GITLAB_TOKEN) {
    if (Test-CommandExists 'glab') {
        & glab mr create --title $prTitle --source-branch $headBranch --target-branch $baseBranch --label 'type:release,release-candidate'
    } else {
        Write-Host "[info] glab not available. Use curl or the GitLab web UI to create the MR." -ForegroundColor Yellow
    }
}
Write-CiDone 'release-pr'
