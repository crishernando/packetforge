# ADR-0019 — Conventional Commits + Commitlint

| Field      | Value          |
|------------|----------------|
| Status     | Accepted       |
| Date       | 2026-04-25     |
| Deciders   | @crishernando  |

## Context

Without a commit message convention, generating changelogs requires manual effort
and grouping is inconsistent. We also wanted automated CHANGELOG generation for
release PRs.

## Decision

Adopt the **Conventional Commits 1.0.0** specification enforced at two points:

1. **Commit-msg hook** (`.githooks/commit-msg` on Linux/macOS/Git Bash,
   `.githooks/commit-msg.ps1` on Windows via `.git/hooks/commit-msg.cmd` shim).
2. **CI lint job** (`lint:commits`) calling `ci/scripts/lint_commits.sh` (or `.ps1`)
   which uses `npx commitlint` with `.commitlintrc.json`. Skips gracefully if Node
   is absent.

**Allowed types** (match label taxonomy):

| Type | Use |
|------|-----|
| `feat` | New feature |
| `fix` | Bug fix |
| `chore` | Maintenance, deps |
| `docs` | Documentation |
| `refactor` | Refactor (no behaviour change) |
| `test` | Test additions/changes |
| `ci` | CI/CD configuration |
| `build` | Build system |
| `perf` | Performance improvement |
| `revert` | Revert a previous commit |
| `security` | Security patch |
| `release` | Release commit (automated) |

**CHANGELOG automation**: `ci/scripts/changelog_update.{sh,ps1}` delegates to
`ci/scripts/lib/changelog_update.py`. This pure-Python script parses `git log`
and groups entries by type, producing a CHANGELOG section. Invoked automatically
by `release-pr.yml`.

## Consequences

- Machine-generated commits (automation scaffolding) use `chore(automation):` prefix
  and `[skip ci]` to avoid triggering redundant pipelines.
- The hook is bypassable with `GIT_COMMIT_MSG_SKIP=1` for genuine edge cases
  (e.g. GitHub's automated dependency update commits).
- Merge commits are automatically skipped by the validator.
