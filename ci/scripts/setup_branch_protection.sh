#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/setup_branch_protection.sh
#
# Applies GitHub branch protection rules to `main` and `dev` via `gh api`.
# Idempotent. Accepts --dry-run to print the payload without applying.
#
# Environment variables:
#   GH_TOKEN  — GitHub token with repo admin scope
#   REPO      — owner/repo (e.g. crishernando/packetforge)
#
# Usage:
#   bash ci/scripts/setup_branch_protection.sh
#   bash ci/scripts/setup_branch_protection.sh --dry-run

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "setup-branch-protection"

: "${GH_TOKEN:?GH_TOKEN must be set}"
: "${REPO:?REPO must be set}"
export GH_TOKEN

DRY_RUN=false
for arg in "$@"; do
  [[ "$arg" == "--dry-run" ]] && DRY_RUN=true
done

ci_step "Applying branch protection (dry-run=${DRY_RUN})"

apply_protection() {
  local branch="$1"
  local payload="$2"

  printf '\n[payload] %s:\n%s\n' "$branch" "$payload"

  if [[ "${DRY_RUN}" == "true" ]]; then
    printf '[dry-run] Would apply above protection to branch %s\n' "$branch"
  else
    echo "${payload}" | gh api \
      --method PUT \
      "repos/${REPO}/branches/${branch}/protection" \
      --input -
    printf '[ok] Applied protection to %s\n' "$branch"
  fi
}

# ── main ──────────────────────────────────────────────────────────────────────
MAIN_PAYLOAD="$(cat <<'JSON'
{
  "required_status_checks": {
    "strict": true,
    "contexts": [
      "lint", "test:unit", "test:contract", "test:provider",
      "test:integration", "test:regression", "mkdocs-strict",
      "smoke", "release-gate", "lint-windows", "test-unit-windows"
    ]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "dismiss_stale_reviews": true
  },
  "restrictions": null,
  "required_linear_history": true,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON
)"

# ── dev ───────────────────────────────────────────────────────────────────────
DEV_PAYLOAD="$(cat <<'JSON'
{
  "required_status_checks": {
    "strict": false,
    "contexts": [
      "lint", "test:unit", "test:contract", "test:provider",
      "test:integration", "mkdocs-strict", "smoke"
    ]
  },
  "enforce_admins": false,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1
  },
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON
)"

apply_protection "main" "${MAIN_PAYLOAD}"
apply_protection "dev"  "${DEV_PAYLOAD}"

ci_done "setup-branch-protection"
