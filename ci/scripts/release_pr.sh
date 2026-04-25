#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/release_pr.sh
#
# Creates a release PR from dev → main.
# Polymorphic: honours GH_TOKEN (GitHub) or GITLAB_TOKEN (GitLab).
#
# Environment variables:
#   RELEASE_VERSION   — e.g. "0.4.0" (without leading v)
#   REPO              — owner/repo (GitHub) or project path (GitLab)
#   GH_TOKEN          — GitHub token (optional if using GitLab)
#   GITLAB_TOKEN      — GitLab token (optional if using GitHub)
#   GITLAB_PROJECT_ID — GitLab project ID (required if using GitLab)
#   HEAD_BRANCH       — source branch (default: dev)
#   BASE_BRANCH       — target branch (default: main)

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "release-pr"

: "${RELEASE_VERSION:?RELEASE_VERSION must be set (e.g. 0.4.0)}"
: "${REPO:?REPO must be set}"

HEAD_BRANCH="${HEAD_BRANCH:-dev}"
BASE_BRANCH="${BASE_BRANCH:-main}"
RELEASE_TAG="v${RELEASE_VERSION}"
PR_TITLE="release: ${RELEASE_TAG}"

ci_step "Generating changelog since last tag"
CHANGELOG_ENTRY="$("${PACKETFORGE_REPO_ROOT}/ci/scripts/changelog_update.sh" --stdout)"

# Load the release PR template body
TEMPLATE_FILE="${PACKETFORGE_REPO_ROOT}/.github/PULL_REQUEST_TEMPLATE/release.md"
PR_BODY="$(cat "${TEMPLATE_FILE}" 2>/dev/null || echo "Release PR for ${RELEASE_TAG}")"
# Inject the auto-generated changelog
PR_BODY="${PR_BODY/\(auto-populated\)/${CHANGELOG_ENTRY}}"
# Fill in version placeholder
PR_BODY="${PR_BODY/vX.Y.Z/${RELEASE_TAG}}"
PR_BODY="${PR_BODY/X.Y.Z/${RELEASE_VERSION}}"

# ── GitHub ────────────────────────────────────────────────────────────────────
if [[ -n "${GH_TOKEN:-}" ]]; then
  export GH_TOKEN

  ci_step "Creating GitHub release PR: ${PR_TITLE}"
  PR_URL="$(gh pr create \
    --repo "${REPO}" \
    --base "${BASE_BRANCH}" \
    --head "${HEAD_BRANCH}" \
    --title "${PR_TITLE}" \
    --body "${PR_BODY}" \
    --label "type:release" \
    --label "release-candidate" \
  )"
  echo "Release PR created: ${PR_URL}"
fi

# ── GitLab ────────────────────────────────────────────────────────────────────
if [[ -n "${GITLAB_TOKEN:-}" ]]; then
  : "${GITLAB_PROJECT_ID:?GITLAB_PROJECT_ID must be set}"
  GITLAB_API="${GITLAB_API_URL:-https://gitlab.com}/api/v4"

  # Try glab first, fall back to curl
  if command -v glab >/dev/null 2>&1; then
    ci_step "Creating GitLab MR via glab: ${PR_TITLE}"
    glab mr create \
      --title "${PR_TITLE}" \
      --description "${PR_BODY}" \
      --source-branch "${HEAD_BRANCH}" \
      --target-branch "${BASE_BRANCH}" \
      --label "type:release" \
      --label "release-candidate"
  else
    ci_step "Creating GitLab MR via API: ${PR_TITLE}"
    MR_BODY_JSON="$(python3 -c "
import json, sys
body = sys.stdin.read()
print(json.dumps({
    'source_branch': '${HEAD_BRANCH}',
    'target_branch': '${BASE_BRANCH}',
    'title': '${PR_TITLE}',
    'description': body,
    'labels': 'type:release,release-candidate',
    'remove_source_branch': False
}))
" <<< "${PR_BODY}")"

    curl -sf \
      --header "PRIVATE-TOKEN: ${GITLAB_TOKEN}" \
      --header "Content-Type: application/json" \
      --request POST \
      "${GITLAB_API}/projects/${GITLAB_PROJECT_ID}/merge_requests" \
      --data "${MR_BODY_JSON}"
  fi
fi

ci_done "release-pr"
