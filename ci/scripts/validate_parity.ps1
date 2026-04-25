#!/usr/bin/env pwsh
# Enforce cross-platform parity:
#   - every .sh in ci/scripts/ has a .ps1 sibling
#   - every .ps1 in ci/scripts/ has a .sh sibling
#   - no WSL references anywhere in the repo
$ErrorActionPreference = "Stop"

$ScriptDir = "ci/scripts"
$IgnoreFile = Join-Path $ScriptDir ".parity-ignore"
$Ignored = @()
if (Test-Path $IgnoreFile) {
  $Ignored = Get-Content $IgnoreFile | Where-Object { $_ -and -not $_.StartsWith('#') }
}
$fail = $false

# .sh -> .ps1
Get-ChildItem -Path $ScriptDir -Recurse -File -Filter *.sh | ForEach-Object {
  if ($Ignored -contains $_.Name) { return }
  $sibling = [System.IO.Path]::ChangeExtension($_.FullName, ".ps1")
  if (-not (Test-Path $sibling)) {
    Write-Host "MISSING PowerShell sibling for: $($_.FullName)"
    $fail = $true
  }
}

# .ps1 -> .sh
Get-ChildItem -Path $ScriptDir -Recurse -File -Filter *.ps1 | ForEach-Object {
  $shName = [System.IO.Path]::ChangeExtension($_.Name, ".sh")
  if ($Ignored -contains $shName) { return }
  $sibling = [System.IO.Path]::ChangeExtension($_.FullName, ".sh")
  if (-not (Test-Path $sibling)) {
    Write-Host "MISSING bash sibling for: $($_.FullName)"
    $fail = $true
  }
}

# WSL references
$pattern = '\bwsl\b|\bwsl\.exe\b|\bwsl --'
$matches = Get-ChildItem -Recurse -File -Include *.sh,*.ps1,*.yml,*.yaml,*.md `
  | Where-Object { $_.FullName -notmatch '[\\/]skills[\\/]' -and $_.FullName -notmatch 'validate_parity' } `
  | Select-String -Pattern $pattern -ErrorAction SilentlyContinue

if ($matches) {
  $matches | ForEach-Object { Write-Host $_ }
  Write-Host "FORBIDDEN WSL reference found"
  $fail = $true
}

if ($fail) {
  Write-Host "Parity validation FAILED"
  exit 1
}

Write-Host "Parity validation PASSED"
