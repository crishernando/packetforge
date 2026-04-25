#!/usr/bin/env bash
set -euo pipefail
# ci/scripts/issue_to_branch.sh
#
# Issue → branch automation.
# Called by .github/workflows/issue-to-branch.yml (GitHub Actions) and
# the equivalent GitLab scheduled job.
#
# Environment variables consumed (set by the workflow wrapper):
#   GH_TOKEN          — GitHub token with repo+issues+contents write scope
#   ISSUE_NUMBER      — numeric issue ID
#   ISSUE_TITLE       — issue title string
#   ISSUE_BODY        — full issue body text (may be multi-line, base64 if needed)
#   ISSUE_LABELS_CSV  — comma-separated list of label names on the issue
#   ISSUE_TEMPLATE    — basename of the YAML template used (e.g. "feature.yml")
#   REPO              — owner/repo  (e.g. crishernando/packetforge)
#   BASE_BRANCH       — branch to cut from (default: dev)
#
# For GitLab: replace GH_TOKEN with GITLAB_TOKEN and adjust the API calls below.

source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "issue-to-branch"

# ── Defaults ────────────────────────────────────────────────────────────────
BASE_BRANCH="${BASE_BRANCH:-dev}"
PYTHON_BIN="${PACKETFORGE_PY:-python3}"
LIB_DIR="${PACKETFORGE_REPO_ROOT}/ci/scripts/lib"

# ── Validate inputs ──────────────────────────────────────────────────────────
: "${ISSUE_NUMBER:?ISSUE_NUMBER must be set}"
: "${ISSUE_TITLE:?ISSUE_TITLE must be set}"
: "${ISSUE_LABELS_CSV:?ISSUE_LABELS_CSV must be set}"
: "${REPO:?REPO must be set}"

ci_step "Computing branch name for issue #${ISSUE_NUMBER}: '${ISSUE_TITLE}'"

BRANCH_NAME="$( \
  "${PYTHON_BIN}" "${LIB_DIR}/issue_to_branch.py" \
    "${ISSUE_NUMBER}" \
    "${ISSUE_TITLE}" \
    "${ISSUE_LABELS_CSV}" \
)"

if [[ -z "${BRANCH_NAME}" ]]; then
  echo "ERROR: Could not compute branch name. Does the issue have a type:* label?"
  exit 1
fi
ci_step "Branch name: ${BRANCH_NAME}"

# ── Detect platform ──────────────────────────────────────────────────────────
if [[ -n "${GH_TOKEN:-}" ]]; then
  PLATFORM="github"
elif [[ -n "${GITLAB_TOKEN:-}" ]]; then
  PLATFORM="gitlab"
else
  echo "ERROR: Neither GH_TOKEN nor GITLAB_TOKEN is set."
  exit 1
fi

# ── GitHub path ──────────────────────────────────────────────────────────────
if [[ "${PLATFORM}" == "github" ]]; then
  export GH_TOKEN

  # Check if branch already exists
  if gh api "repos/${REPO}/git/ref/heads/${BRANCH_NAME}" >/dev/null 2>&1; then
    echo "Branch '${BRANCH_NAME}' already exists — skipping creation."
    exit 0
  fi

  ci_step "Fetching base SHA for ${BASE_BRANCH}"
  BASE_SHA="$(gh api "repos/${REPO}/git/ref/heads/${BASE_BRANCH}" --jq '.object.sha')"

  ci_step "Creating branch ${BRANCH_NAME} from ${BASE_BRANCH} @ ${BASE_SHA}"
  gh api \
    --method POST \
    "repos/${REPO}/git/refs" \
    --field "ref=refs/heads/${BRANCH_NAME}" \
    --field "sha=${BASE_SHA}"

  # ── Scaffolding commit ────────────────────────────────────────────────────
  SCAFFOLD_DIR=".issues"
  SCAFFOLD_FILE="${SCAFFOLD_DIR}/${ISSUE_NUMBER}.md"
  TEMPLATE_CONTENT=""
  TEMPLATE_FILE="${PACKETFORGE_REPO_ROOT}/.github/ISSUE_TEMPLATE/${ISSUE_TEMPLATE:-feature.yml}"
  if [[ -f "${TEMPLATE_FILE}" ]]; then
    TEMPLATE_CONTENT="$(cat "${TEMPLATE_FILE}")"
  fi

  SCAFFOLD_CONTENT="$(cat <<EOF
# Issue #${ISSUE_NUMBER} — ${ISSUE_TITLE}

> **Scaffolding file — do not delete.**
> Created by issue-to-branch automation on $(date -u +%Y-%m-%dT%H:%MZ).
> Branch: \`${BRANCH_NAME}\`
> This file proves the branch was created from automation (ACID-style state record).
> See ADR-0018.

## Issue body

${ISSUE_BODY:-*(no body provided)*}

## Template used

\`\`\`yaml
${TEMPLATE_CONTENT}
\`\`\`
EOF
)"

  # Encode content as base64 for the GitHub API
  ENCODED_CONTENT="$(printf '%s' "${SCAFFOLD_CONTENT}" | base64 -w 0)"

  ci_step "Creating scaffolding commit: ${SCAFFOLD_FILE}"
  gh api \
    --method PUT \
    "repos/${REPO}/contents/${SCAFFOLD_FILE}" \
    --field "message=chore(automation): scaffold issue #${ISSUE_NUMBER} [skip ci]" \
    --field "content=${ENCODED_CONTENT}" \
    --field "branch=${BRANCH_NAME}"

  # ── Comment on issue ──────────────────────────────────────────────────────
  ci_step "Commenting on issue #${ISSUE_NUMBER}"
  COMMENT_BODY="## 🌿 Branch created

Branch \`${BRANCH_NAME}\` has been created from \`${BASE_BRANCH}\`.

**Checkout:**
\`\`\`bash
git fetch origin
git checkout ${BRANCH_NAME}
\`\`\`

A scaffolding file has been added at \`.issues/${ISSUE_NUMBER}.md\` as the durable state record (see ADR-0018).

When you open a PR, target **\`${BASE_BRANCH}\`** — not \`main\`."

  gh api \
    --method POST \
    "repos/${REPO}/issues/${ISSUE_NUMBER}/comments" \
    --field "body=${COMMENT_BODY}"

  # ── Update labels ──────────────────────────────────────────────────────────
  ci_step "Updating labels on issue #${ISSUE_NUMBER}"
  # Add branch:created, state:in-progress; remove state:ready
  CURRENT_LABELS="$(gh api "repos/${REPO}/issues/${ISSUE_NUMBER}" --jq '[.labels[].name]')"
  NEW_LABELS="$(echo "${CURRENT_LABELS}" | \
    python3 -c "
import sys, json
labels = json.load(sys.stdin)
labels = [l for l in labels if l not in ('state:ready', 'triage')]
for add in ('branch:created', 'state:in-progress'):
    if add not in labels:
        labels.append(add)
print(json.dumps(labels))
")"

  gh api \
    --method PATCH \
    "repos/${REPO}/issues/${ISSUE_NUMBER}" \
    --field "labels=${NEW_LABELS}"

fi

# ── GitLab path ───────────────────────────────────────────────────────────────
if [[ "${PLATFORM}" == "gitlab" ]]; then
  : "${GITLAB_PROJECT_ID:?GITLAB_PROJECT_ID must be set for GitLab}"
  GITLAB_API="${GITLAB_API_URL:-https://gitlab.com}/api/v4"

  ci_step "Creating branch via GitLab API"
  curl -sf \
    --header "PRIVATE-TOKEN: ${GITLAB_TOKEN}" \
    --request POST \
    "${GITLAB_API}/projects/${GITLAB_PROJECT_ID}/repository/branches" \
    --form "branch=${BRANCH_NAME}" \
    --form "ref=${BASE_BRANCH}"

  ci_step "Creating scaffolding commit via GitLab API"
  SCAFFOLD_CONTENT="# Issue #${ISSUE_NUMBER} — ${ISSUE_TITLE}

> Scaffolding file created by automation. Branch: \`${BRANCH_NAME}\`
> See ADR-0018.

## Issue body

${ISSUE_BODY:-*(no body provided)*}
"
  ENCODED_CONTENT="$(printf '%s' "${SCAFFOLD_CONTENT}" | base64 -w 0)"

  curl -sf \
    --header "PRIVATE-TOKEN: ${GITLAB_TOKEN}" \
    --header "Content-Type: application/json" \
    --request POST \
    "${GITLAB_API}/projects/${GITLAB_PROJECT_ID}/repository/commits" \
    --data "{
      \"branch\": \"${BRANCH_NAME}\",
      \"commit_message\": \"chore(automation): scaffold issue #${ISSUE_NUMBER} [skip ci]\",
      \"actions\": [{
        \"action\": \"create\",
        \"file_path\": \".issues/${ISSUE_NUMBER}.md\",
        \"content\": \"$(printf '%s' "${SCAFFOLD_CONTENT}" | python3 -c 'import sys,json; print(json.dumps(sys.stdin.read()))'  | tr -d '"')\"
      }]
    }"

  echo "GitLab branch created: ${BRANCH_NAME}"
fi

ci_done "issue-to-branch"
