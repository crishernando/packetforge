#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/lint_commits.sh
#
# Lint commit messages with commitlint (Conventional Commits).
# Uses `npx commitlint` if Node.js is available; skips gracefully if not.
#
# Environment variables:
#   FROM_REF  — start ref for range (default: origin/dev or origin/main)
#   TO_REF    — end ref (default: HEAD)

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "lint:commits"

if ! command -v node >/dev/null 2>&1; then
  echo "[skip] Node.js not on PATH — commitlint requires Node. Skipping."
  exit 0
fi

if ! command -v npx >/dev/null 2>&1; then
  echo "[skip] npx not found — skipping commitlint."
  exit 0
fi

# Determine commit range
TO_REF="${TO_REF:-HEAD}"
if [[ -z "${FROM_REF:-}" ]]; then
  if git rev-parse --verify origin/dev >/dev/null 2>&1; then
    FROM_REF="origin/dev"
  elif git rev-parse --verify origin/main >/dev/null 2>&1; then
    FROM_REF="origin/main"
  else
    # Single branch / first run — lint only the last commit
    FROM_REF="HEAD~1"
  fi
fi

ci_step "Linting commits: ${FROM_REF}..${TO_REF}"

# Run commitlint
COMMITLINT_CONFIG="${PACKETFORGE_REPO_ROOT}/.commitlintrc.json"
npx --yes commitlint \
  --config "${COMMITLINT_CONFIG}" \
  --from "${FROM_REF}" \
  --to "${TO_REF}" \
  --verbose

ci_done "lint:commits"
