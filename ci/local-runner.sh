#!/usr/bin/env bash
# ci/local-runner.sh — convenience wrapper. Runs the entire pipeline that
# GitLab CI runs by sourcing the same scripts the GitLab jobs use.
set -euo pipefail
exec bash "$(dirname "$0")/scripts/ci_local.sh" "$@"
