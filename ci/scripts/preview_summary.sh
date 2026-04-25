#!/usr/bin/env bash
# preview_summary.sh — render the sticky PR/MR summary comment.
#
# Detects whether it's running on GitHub or GitLab via env vars and posts to
# the right API.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "preview:summary"

cd "${PACKETFORGE_REPO_ROOT}"

"${PACKETFORGE_PY}" - <<'PY'
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path("ci/scripts/lib").resolve()))
from preview_summary import build_comment, post_comment

context = {
    "lint": os.environ.get("LINT_STATUS", "skipped"),
    "unit": os.environ.get("UNIT_STATUS", "skipped"),
    "modular": os.environ.get("MODULAR_STATUS", "skipped"),
    "opencode": os.environ.get("OPENCODE_STATUS", "skipped"),
    "install": os.environ.get("INSTALL_STATUS", "skipped"),
    "docs": os.environ.get("DOCS_STATUS", "skipped"),
    "preview_url": os.environ.get("PREVIEW_URL", ""),
    "coverage": os.environ.get("COVERAGE", "n/a"),
    "mod_violations": os.environ.get("MOD_VIOLATIONS", "0"),
}
body = build_comment(context)
print(body)

# Post if a token is available — otherwise just print (used for dry-run).
gh_token = os.environ.get("GITHUB_TOKEN")
gl_token = os.environ.get("GITLAB_TOKEN") or os.environ.get("CI_JOB_TOKEN")
if gh_token and os.environ.get("PR_NUMBER") and os.environ.get("REPO"):
    post_comment(
        platform="github",
        token=gh_token,
        repo=os.environ["REPO"],
        pr_number=int(os.environ["PR_NUMBER"]),
        body=body,
    )
elif gl_token and os.environ.get("CI_MERGE_REQUEST_IID"):
    post_comment(
        platform="gitlab",
        token=gl_token,
        repo=os.environ.get("CI_PROJECT_ID", ""),
        pr_number=int(os.environ["CI_MERGE_REQUEST_IID"]),
        body=body,
        api_url=os.environ.get("CI_API_V4_URL", "https://gitlab.com/api/v4"),
    )
else:
    print("[skip] no GITHUB_TOKEN or GITLAB_TOKEN; printed comment only.")
PY

ci_done "preview:summary"
