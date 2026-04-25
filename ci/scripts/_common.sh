#!/usr/bin/env bash
# ci/scripts/_common.sh — shared environment for every CI script.
#
# Single source of truth for CI orchestration. Every entry surface
# (.gitlab-ci.yml, .github/workflows/ci.yml, .vscode/tasks.json, ci/Makefile)
# eventually calls a script that sources this file.
#
# Idempotent. Safe to source multiple times.

# Strict mode is set by the caller (`set -euo pipefail`). We don't enable it
# here so that this file is safe to `source` from interactive shells too.

# Resolve repo root robustly regardless of where the caller cd'd to.
if [[ -z "${PACKETFORGE_REPO_ROOT:-}" ]]; then
  _common_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  PACKETFORGE_REPO_ROOT="$(cd "${_common_dir}/../.." && pwd)"
  export PACKETFORGE_REPO_ROOT
fi

cd "${PACKETFORGE_REPO_ROOT}"

# Artifacts directory — pytest, coverage, mkdocs build all dump here.
export CI_ARTIFACTS_DIR="${CI_ARTIFACTS_DIR:-${PACKETFORGE_REPO_ROOT}/.ci-artifacts}"
mkdir -p "${CI_ARTIFACTS_DIR}"

# Python interpreter (prefer venv, fall back to system).
if [[ -x "${PACKETFORGE_REPO_ROOT}/.venv/bin/python" ]]; then
  export PACKETFORGE_PY="${PACKETFORGE_REPO_ROOT}/.venv/bin/python"
elif [[ -n "${PYTHON:-}" ]]; then
  export PACKETFORGE_PY="${PYTHON}"
else
  export PACKETFORGE_PY="$(command -v python3 || command -v python)"
fi

# Add venv bin to PATH if present (so tools like `pytest`, `ruff`, `mkdocs`
# resolve from the venv).
if [[ -d "${PACKETFORGE_REPO_ROOT}/.venv/bin" ]]; then
  export PATH="${PACKETFORGE_REPO_ROOT}/.venv/bin:${PATH}"
fi

# CI mode flag — surfaces tweak verbosity / retry behavior off this.
export PACKETFORGE_CI="${PACKETFORGE_CI:-1}"

# ANSI banners ---------------------------------------------------------------
_BAR='============================================================'

ci_banner() {
  local title="$1"
  printf '\n%s\n' "$_BAR"
  printf '  %s\n' "$title"
  printf '%s\n\n' "$_BAR"
}

ci_step() {
  printf '\n>>> %s\n' "$*"
}

ci_done() {
  printf '\n<<< %s OK\n' "${1:-stage}"
}

# Tool helpers ---------------------------------------------------------------

# Use a tool from the venv if available, fall back to system-PATH.
ci_run() {
  ci_step "$*"
  "$@"
}

# Skip-if-missing helper: print a clear message instead of failing when an
# optional tool isn't available offline.
ci_optional() {
  local tool="$1"; shift
  if ! command -v "$tool" >/dev/null 2>&1; then
    printf '[skip] %s not on PATH; skipping: %s\n' "$tool" "$*"
    return 0
  fi
  ci_run "$tool" "$@"
}
