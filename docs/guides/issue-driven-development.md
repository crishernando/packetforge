# Issue-Driven Development

Every code change in packetforge starts with a GitHub (or GitLab) issue.
This page documents the full lifecycle.

## Lifecycle overview

```
Open issue → label type:* → triage → label state:ready
  → automation creates branch + scaffolding commit
  → developer pushes → PR opened → CI runs → review
  → merge to dev → periodic dev→main release PR
```

## Step 1 — Open an issue

Use one of the issue templates (`.github/ISSUE_TEMPLATE/`):

| Template | Label added | Branch prefix |
|----------|------------|---------------|
| Feature  | `type:feature` | `feature/` |
| Bug      | `type:bug` | `fix/` |
| Chore    | `type:chore` | `chore/` |
| Docs     | `type:docs` | `docs/` |
| Security | `type:security` | `security/` |
| Release  | `type:release` | *(release PR automation handles this)* |

All templates also add the `triage` label.

## Step 2 — Triage

A maintainer reviews the issue, assigns priority/severity labels, and moves it from
`state:triage` → `state:ready` when it is clearly described and ready for work.

Adding `state:ready` is the **trigger** for branch automation.

## Step 3 — Automation creates the branch

The `issue-to-branch.yml` workflow fires within seconds:

1. Reads the issue's `type:*` label to determine the branch prefix.
2. Slugifies the issue title: lowercased, non-alphanumeric → hyphens, max 50 chars.
3. Branch name: `<type>/<NNNN>-<slug>` (zero-padded 4 digits).
4. Creates the branch from `dev` HEAD via the GitHub API.
5. Commits `.issues/<NNNN>.md` (the durable ACID-style state record — see [ADR-0018](../adrs/0018-issue-driven-branch-automation.md)).
6. Posts a comment with the branch name and checkout command.
7. Updates labels: `state:ready` → `state:in-progress`, adds `branch:created`.

All real logic lives in `ci/scripts/issue_to_branch.{sh,ps1}` and
`ci/scripts/lib/issue_to_branch.py`. The workflow is a thin env-setter.

## Step 4 — Developer works

```bash
git fetch origin
git checkout feature/0042-add-streaming-health-endpoint
# ... make changes ...
git add .
git commit -m "feat(gateway): add streaming to health endpoint"
git push
```

The `prepare-commit-msg` hook auto-appends `Refs: #42` to commits on issue
branches. The `commit-msg` hook validates Conventional Commits format.

Before pushing a `feature/*` / `fix/*` branch, the `pre-push` hook runs
`ci/scripts/test_unit.{sh,ps1}` to catch regressions locally.

## Step 5 — Open a PR targeting `dev`

The PR template (`.github/PULL_REQUEST_TEMPLATE.md`) reminds you to:
- Link `Closes #42`
- Confirm the target is `dev` (not `main`)
- Run the CI checklist

On PR open, `issue-state-sync.yml` sets the issue to `state:in-review` and
posts a cross-reference comment.

## Step 6 — CI runs

Required gates for any PR targeting `dev`:

| Check | Script |
|-------|--------|
| lint (ruff + mypy + parity) | `ci/scripts/lint.sh` |
| test:unit | `ci/scripts/test_unit.sh` |
| test:contract | `ci/scripts/test_contract.sh` |
| test:provider | `ci/scripts/test_provider.sh` |
| test:integration | `ci/scripts/test_integration.sh` |
| mkdocs-strict | `ci/scripts/docs.sh` |
| smoke | `ci/scripts/smoke.sh` |

## Step 7 — Review and merge

1 approval required. CODEOWNERS determines who must review based on paths touched.

On merge into `dev`:
- `issue-state-sync.yml` sets issue `state:done`, adds `branch:merged`, closes the issue.

## Step 8 — Periodic dev → main release

When `dev` accumulates enough changes for a release:

```bash
# Via GitHub Actions UI:
# Actions → "Create Release PR" → input version → Run
```

This fires `release-pr.yml`, which:
1. Generates a CHANGELOG entry (`ci/scripts/changelog_update.sh`).
2. Creates a PR `dev → main` with the `release.md` template.
3. The release PR runs the full gate: all standard CI + `test:regression` +
   `build:package` + coverage ≥ 85 % + `release-gate` script.

On merge to `main`: tag is created, wheel/sdist published to GitHub Releases,
docs deployed to GitHub Pages.

## GitLab equivalent

The same scripts run on GitLab CI. Issue automation uses scheduled pipelines or
webhook-triggered jobs calling `ci/scripts/issue_to_branch.sh` (detecting
`$GITLAB_TOKEN`). See [gitlab-mirror.md](gitlab-mirror.md).
