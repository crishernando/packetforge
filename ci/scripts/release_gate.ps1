#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'release-gate'
$threshold = if ($env:COVERAGE_THRESHOLD) { [int]$env:COVERAGE_THRESHOLD } else { 85 }
$pass = $true
# Derive version
$version = $env:RELEASE_VERSION
if (-not $version -and $env:PR_TITLE) {
    $m = [regex]::Match($env:PR_TITLE, '(?<=v)\d+\.\d+\.\d+')
    if ($m.Success) { $version = $m.Value }
}
if (-not $version) {
    $tag = & git describe --tags --abbrev=0 2>$null
    if ($LASTEXITCODE -eq 0) { $version = $tag -replace '^v','' }
}
if (-not $version) { Write-Error "Could not determine RELEASE_VERSION"; exit 1 }
Write-CiStep "Validating release version: $version"
# 1. pyproject.toml
$tomlContent = Get-Content (Join-Path $env:PACKETFORGE_REPO_ROOT 'pyproject.toml') -Raw
$tomlVersion = [regex]::Match($tomlContent, '(?m)^version\s*=\s*"([\d.]+)"').Groups[1].Value
if ($tomlVersion -ne $version) { Write-Host "FAIL: pyproject.toml '$tomlVersion' != '$version'" -ForegroundColor Red; $pass = $false } else { Write-Host "OK: pyproject.toml = $tomlVersion" -ForegroundColor Green }
# 2. CHANGELOG
$changelog = Get-Content (Join-Path $env:PACKETFORGE_REPO_ROOT 'CHANGELOG.md') -Raw -ErrorAction SilentlyContinue
if (-not ($changelog -match [regex]::Escape("## [$version]") -or $changelog -match [regex]::Escape("## $version"))) {
    Write-Host "FAIL: CHANGELOG.md has no entry for $version" -ForegroundColor Red; $pass = $false
} else { Write-Host "OK: CHANGELOG.md has entry for $version" -ForegroundColor Green }
# 3. WIP labels
if ($env:PR_LABELS_CSV) {
    foreach ($label in $env:PR_LABELS_CSV -split ',') {
        if ($label.ToLower() -match 'wip|do-not-merge') {
            Write-Host "FAIL: blocking label: $label" -ForegroundColor Red; $pass = $false
        }
    }
}
# 4. Coverage
$covXml = Join-Path $env:CI_ARTIFACTS_DIR 'coverage.xml'
if (Test-Path $covXml) {
    [xml]$cov = Get-Content $covXml
    $rate = [double]$cov.coverage.'line-rate'
    $pct  = [int]($rate * 100)
    if ($pct -lt $threshold) { Write-Host "FAIL: Coverage $pct% < $threshold%" -ForegroundColor Red; $pass = $false } else { Write-Host "OK: Coverage $pct%" -ForegroundColor Green }
}
if (-not $pass) { Write-Error "RELEASE GATE FAILED"; exit 1 }
Write-CiDone 'release-gate'
