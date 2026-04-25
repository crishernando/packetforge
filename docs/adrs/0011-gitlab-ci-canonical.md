# ADR-0011: GitLab CI canonical with GitHub mirror

- Status: Accepted
- Date: 2025-04-25

## Context

We need one CI source of truth that mirrors cleanly. We also want `gitlab-runner exec docker` parity for local debugging.

## Decision

Make GitLab CI canonical; mirror to GitHub Actions byte-for-byte by calling the same shell scripts.

## Consequences

- All CI logic is in `ci/scripts/*.sh`.
- Either YAML can be rewritten without touching the scripts.
