#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'setup-branch-protection'

param([switch]$DryRun)

if (-not $env:GH_TOKEN) { Write-Error 'GH_TOKEN must be set'; exit 1 }
if (-not $env:REPO)     { Write-Error 'REPO must be set';     exit 1 }

$dryRun = $DryRun.IsPresent
Write-CiStep "Applying branch protection to main and dev (dry-run=$dryRun)"

# Build protection payloads as native PowerShell objects then serialise to JSON.
# No bash, no POSIX tools — pure .NET + gh CLI.

$mainChecks = @('lint', 'test:unit', 'test:contract', 'test:provider',
                'test:integration', 'test:regression', 'mkdocs-strict',
                'smoke', 'release-gate', 'lint-windows', 'test-unit-windows')

$devChecks  = @('lint', 'test:unit', 'test:contract', 'test:provider',
                'test:integration', 'mkdocs-strict', 'smoke')

$branchRules = [ordered]@{
    main = [ordered]@{
        required_status_checks = [ordered]@{
            strict   = $true
            contexts = $mainChecks
        }
        enforce_admins = $true
        required_pull_request_reviews = [ordered]@{
            required_approving_review_count = 1
            dismiss_stale_reviews           = $true
        }
        restrictions              = $null
        required_linear_history   = $true
        allow_force_pushes        = $false
        allow_deletions           = $false
    }
    dev  = [ordered]@{
        required_status_checks = [ordered]@{
            strict   = $false
            contexts = $devChecks
        }
        enforce_admins = $false
        required_pull_request_reviews = [ordered]@{
            required_approving_review_count = 1
        }
        restrictions       = $null
        allow_force_pushes = $false
        allow_deletions    = $false
    }
}

foreach ($branch in @('main', 'dev')) {
    $payload = $branchRules[$branch] | ConvertTo-Json -Depth 10
    Write-CiStep "Protection payload for '$branch':"
    Write-Host $payload -ForegroundColor DarkGray

    if ($dryRun) {
        Write-Host "[dry-run] Would apply above protection to branch '$branch'" -ForegroundColor Yellow
    } else {
        $payload | & gh api --method PUT `
            "repos/$($env:REPO)/branches/$branch/protection" `
            --input -
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Failed to apply branch protection to '$branch'"
            exit 1
        }
        Write-Host "Applied protection to '$branch'" -ForegroundColor Green
    }
}

Write-CiDone 'setup-branch-protection'
