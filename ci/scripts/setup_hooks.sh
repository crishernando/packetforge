#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "setup:hooks"

# Wire core.hooksPath → .githooks/ so git uses our custom hooks.
ci_step "Setting core.hooksPath = .githooks"
git -C "${PACKETFORGE_REPO_ROOT}" config core.hooksPath .githooks

# Make hook files executable
chmod +x "${PACKETFORGE_REPO_ROOT}"/.githooks/commit-msg \
         "${PACKETFORGE_REPO_ROOT}"/.githooks/prepare-commit-msg \
         "${PACKETFORGE_REPO_ROOT}"/.githooks/pre-push 2>/dev/null || true

if command -v pre-commit >/dev/null 2>&1; then
  ci_run pre-commit install --overwrite
else
  echo "[skip] pre-commit not installed; run setup:venv first."
fi
ci_done "setup:hooks"
