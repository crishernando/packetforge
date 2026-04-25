# Branch Governance

## Model overview

packetforge uses **GitFlow-Lite**: two long-lived branches.

| Branch | Role | Who merges |
|--------|------|-----------|
| `main` | Public-ready. Every commit is tagged and released. | Release PRs only (from `dev`). Admins for hotfixes. |
| `dev`  | Integration. Feature/fix/chore branches target this. | Any contributor via PR with 1 approval. |

See [ADR-0017](../adrs/0017-gitflow-lite.md) for the rationale.

## Branch naming

All working branches are created **automatically** from issues by the automation
layer (see [Issue-Driven Development](issue-driven-development.md)):

```
<type>/<NNNN>-<slug-of-issue-title>
```

| Prefix | Label | Example |
|--------|-------|---------|
| `feature/` | `type:feature` | `feature/0042-add-streaming-health-endpoint` |
| `fix/` | `type:bug` | `fix/0043-handle-empty-system-prompt` |
| `chore/` | `type:chore` | `chore/0044-bump-pydantic-2.7` |
| `docs/` | `type:docs` | `docs/0045-update-local-dev-guide` |
| `security/` | `type:security` | `security/0046-csrf-protection` |

## Protection rules

### `main`

| Rule | Value |
|------|-------|
| Require PR | Yes — no direct pushes |
| Required approvals | 1 |
| Dismiss stale reviews | Yes |
| Required status checks | `lint`, `test:unit`, `test:contract`, `test:provider`, `test:integration`, `test:regression`, `mkdocs-strict`, `smoke`, `release-gate`, `lint-windows`, `test-unit-windows` |
| Branches up to date | Yes (strict) |
| Signed commits | Yes (configurable) |
| Linear history | Yes |
| Force pushes | Blocked |
| Deletions | Blocked |

### `dev`

| Rule | Value |
|------|-------|
| Require PR | Yes |
| Required approvals | 1 |
| Required status checks | `lint`, `test:unit`, `test:contract`, `test:provider`, `test:integration`, `mkdocs-strict`, `smoke` |
| Force pushes | Blocked |
| Deletions | Blocked |

Apply via: `bash ci/scripts/setup_branch_protection.sh` (or `.ps1` on Windows).
Use `--dry-run` to preview changes before applying.

## Hotfix flow

When a critical bug is found in `main`:

```
git checkout -b fix/0000-critical-hotfix main
# fix it
git push origin fix/0000-critical-hotfix
# PR → main (bypass dev integration)
# After merge: cherry-pick or rebase into dev
git checkout dev && git cherry-pick <sha>
```

## Release flow

```mermaid
flowchart LR
    A([issue opened]) --> B[label state:ready]
    B --> C{automation}
    C --> D[branch created from dev]
    D --> E[developer works]
    E --> F[PR → dev]
    F --> G{CI gates}
    G -->|pass| H[merge to dev]
    H --> I{release ready?}
    I -->|yes| J[release-pr.yml dispatch]
    J --> K[PR: dev → main]
    K --> L{full CI + release-gate}
    L -->|pass| M[merge to main]
    M --> N[tag + publish]
```

## Issue → branch → PR → merge pipeline (detailed)

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant Bot as Automation
    participant CI as CI Pipeline

    Dev->>GH: Open issue with type:* label
    Dev->>GH: Add state:ready label
    GH->>Bot: issue.labeled event
    Bot->>GH: Create branch feature/NNNN-slug from dev
    Bot->>GH: Commit .issues/NNNN.md (ACID state record)
    Bot->>GH: Comment branch name + checkout cmd
    Bot->>GH: Add branch:created, state:in-progress; remove state:ready
    Dev->>GH: git checkout feature/NNNN-slug && push commits
    Dev->>GH: Open PR targeting dev
    GH->>Bot: pull_request.opened
    Bot->>GH: Set issue state:in-review
    GH->>CI: Run lint + test:unit + contract + provider + integration + mkdocs-strict + smoke
    CI-->>GH: All gates green
    Dev->>GH: Request review, merge
    GH->>Bot: pull_request.closed (merged=true)
    Bot->>GH: Set issue state:done + branch:merged + close issue
```

## CODEOWNERS

`.github/CODEOWNERS` maps path prefixes to required reviewers.
`@crishernando` owns all paths currently. Update as the team grows.
GitLab 15.8+ honours CODEOWNERS in `.github/`.
