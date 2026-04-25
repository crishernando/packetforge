# ADR-0031: MR/PR preview pipelines

**Status:** Accepted
**Date:** 2026-04-25

## Context

Branch governance (ADR-0011) makes `dev` the integration branch and `main`
the release branch. Both deserve a preview pipeline that shows the full
test pyramid, the docs site, and a Pages preview before merge.

## Decision

A single workflow definition (`.github/workflows/preview.yml`) runs on PRs
to both `dev` and `main`. `main` activates extra `release:*` gates via
`if: github.base_ref == 'main'` — same job graph, stricter gates.

GitLab CI mirrors via `merge_request_event` rules and the same scripts
under `ci/scripts/`. The summary comment is posted by
`ci/scripts/preview_summary.sh`, which auto-detects platform via
`$GITHUB_TOKEN` vs `$GITLAB_TOKEN`.

## Consequences

- Zero pipeline duplication between `dev` and `main`.
- Pages previews live at `/preview/pr-<N>/` with cleanup-on-close.
- Both platforms get the sticky comment with status, preview link,
  coverage, and MOD-rule violation count.

## Links

- [Preview pipelines guide](../guides/preview-pipelines.md)
- [Pages deployment](../guides/pages-deployment.md)
