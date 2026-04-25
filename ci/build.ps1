#!/usr/bin/env pwsh
#Requires -Version 7.0
# ci/build.ps1 — PowerShell mirror of ci/Makefile.
#
# Usage:  .\ci\build.ps1 <target>
#
# Internally dispatches to ci/scripts/<target>.ps1 so that
# `make lint` and `.\ci\build.ps1 lint` execute identical logic.
#
# Available targets (matches Makefile):
#   setup  setup-venv  setup-npm  setup-hooks
#   lint  lint-python  lint-openapi  format
#   test-unit  test-contract  test-provider  test-integration  test-regression  test-all
#   coverage  docs  package  schemas  smoke
#   run-gateway  run-mock  run-docs  compose-up  compose-down
#   validate-yaml  validate-parity  ci-local  lint-commits  changelog
#   release-pr  release-gate  sync-labels  issue-to-branch  branch-protection
#   help

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

param(
    [Parameter(Position = 0)]
    [string]$Target = 'help',
    [Parameter(ValueFromRemainingArguments)]
    [string[]]$ExtraArgs = @()
)

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot '..')

if ($Target -eq 'help' -or $Target -eq '') {
    Write-Host "packetforge CI build targets (PowerShell mirror of ci/Makefile):" -ForegroundColor Cyan
    Write-Host ""
    $helpText = @"
  setup              Full dev environment (venv + npm + hooks)
  setup-venv         Python venv + pip install -e .[dev]
  setup-npm          Node tooling (Spectral)
  setup-hooks        pre-commit hooks

  lint               ruff + mypy + Spectral
  lint-python        ruff + mypy
  lint-openapi       Spectral on specs/openapi/gateway.yaml
  lint-commits       commitlint (Conventional Commits)
  format             ruff format + ruff --fix

  test-unit          pytest unit + coverage
  test-contract      schemathesis contract tests
  test-provider      provider conformance matrix
  test-integration   gateway + mock end-to-end
  test-regression    behavioral regression corpus
  test-all           every test stage
  test-watch         pytest-watch hot reload

  coverage           coverage XML + HTML to .ci-artifacts/
  docs               mkdocs build --strict
  package            python -m build (wheel + sdist)
  schemas            export JSON schemas
  smoke              lightweight import + CLI smoke test

  run-gateway        uvicorn dev server :8080
  run-mock           mock internal endpoint :9090
  run-docs           mkdocs serve :8000
  compose-up         docker compose up -d
  compose-down       docker compose down

  validate-yaml      parse all CI YAML/JSON config
  validate-parity    assert every .sh has a .ps1 peer
  ci-local           full pipeline mirror (same as 'make ci-local')

  changelog          generate CHANGELOG entry from commits
  release-pr         create dev->main release PR
  release-gate       validate release gate conditions
  sync-labels        sync GitHub labels from .github/labels.yml
  branch-protection  apply GitHub branch protection rules
"@
    Write-Host $helpText
    exit 0
}

# Map target name → script stem (hyphens to underscores where needed)
$targetMap = @{
    'setup'             = 'setup'
    'setup-venv'        = 'setup_venv'
    'setup-npm'         = 'setup_npm'
    'setup-hooks'       = 'setup_hooks'
    'lint'              = 'lint'
    'lint-python'       = 'lint_python'
    'lint-openapi'      = 'lint_openapi'
    'lint-commits'      = 'lint_commits'
    'format'            = 'format'
    'test-unit'         = 'test_unit'
    'test-contract'     = 'test_contract'
    'test-provider'     = 'test_provider'
    'test-integration'  = 'test_integration'
    'test-regression'   = 'test_regression'
    'test-all'          = 'test_all'
    'test-watch'        = 'test_watch'
    'coverage'          = 'coverage'
    'docs'              = 'docs'
    'package'           = 'package'
    'schemas'           = 'generate_schemas'
    'smoke'             = 'smoke'
    'run-gateway'       = 'run_gateway'
    'run-mock'          = 'run_mock'
    'run-docs'          = 'run_docs'
    'compose-up'        = 'compose_up'
    'compose-down'      = 'compose_down'
    'validate-yaml'     = 'validate_yaml'
    'validate-parity'   = 'validate_parity'
    'ci-local'          = 'ci_local'
    'changelog'         = 'changelog_update'
    'release-pr'        = 'release_pr'
    'release-gate'      = 'release_gate'
    'sync-labels'       = 'sync_labels'
    'issue-to-branch'   = 'issue_to_branch'
    'issue-state-sync'  = 'issue_state_sync'
    'branch-protection' = 'setup_branch_protection'
}

if (-not $targetMap.ContainsKey($Target)) {
    Write-Error "Unknown target '$Target'. Run '.\ci\build.ps1 help' for a list of available targets."
    exit 1
}

$stem   = $targetMap[$Target]
$script = Join-Path $repoRoot 'ci' 'scripts' "$stem.ps1"

if (-not (Test-Path $script)) {
    Write-Error "Script not found: $script"
    exit 1
}

& pwsh -NoProfile -File $script @ExtraArgs
exit $LASTEXITCODE
