# ADR-0018 — Issue-Driven Branch Automation with ACID-Style State

| Field      | Value          |
|------------|----------------|
| Status     | Accepted       |
| Date       | 2026-04-25     |
| Deciders   | @crishernando  |

## Context

Manual branch creation from issues is error-prone: wrong base branch, wrong naming
convention, missing issue cross-references. We wanted automation that is durable
enough to survive partial failures and auditable without querying external APIs.

## Decision

When a `state:ready` label is added to an issue that has a `type:*` label and
does **not** already have `branch:created`:

1. `issue-to-branch.yml` fires and calls `ci/scripts/issue_to_branch.{sh,ps1}`.
2. Branch name is computed: `<type>/<NNNN>-<slug-of-title>` via `ci/scripts/lib/issue_to_branch.py`.
3. Branch is created from `dev` HEAD via the GitHub / GitLab API.
4. A scaffolding file `.issues/<NNNN>.md` is committed on the new branch containing
   the issue body and template. This file serves as the **durable state record**:
   its existence on the branch proves the branch was created from automation,
   without requiring an API call to verify.
5. Bot comments on the issue with the branch name + checkout command.
6. Labels updated: `branch:created` added, `state:ready` → `state:in-progress`.

**ACID properties of `.issues/<NNNN>.md`**:
- **Atomic**: created in a single commit that either succeeds or fails entirely.
- **Consistent**: the file's presence ↔ the branch was created by automation.
- **Isolated**: each issue gets its own file; no shared state.
- **Durable**: committed to git — survives API outages, runner restarts, label resets.

PR lifecycle syncs issue state via `issue-state-sync.yml` (calls
`ci/scripts/issue_state_sync.{sh,ps1}`):
- PR opened → `state:in-review`
- PR merged → `state:done`, `branch:merged`, issue closed
- PR closed unmerged → `state:ready`

## Alternatives considered

- **GitHub Projects automation only**: no durable state, API-dependent.
- **External state DB** (e.g. Redis, Postgres): too much infrastructure for the use case.
- **Label-only state**: labels can be manually added/removed; scaffolding file cannot.

## Consequences

- Every automated branch has a non-empty first commit (the scaffolding file) — CI
  status checks always have a commit to run against.
- The `.issues/` directory in the repo root is a lightweight audit log of every
  issue that reached `state:ready`.
- GitLab back-port: `ci/scripts/issue_to_branch.sh` detects `$GITLAB_TOKEN` and
  switches to the GitLab API. Scheduled pipelines or webhook triggers cover the
  GitLab path (documented in `docs/guides/gitlab-mirror.md`).
