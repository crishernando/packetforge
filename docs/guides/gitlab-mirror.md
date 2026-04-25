# GitLab Mirror

This page covers how to mirror this repo to GitLab, how GitLab CI maps to the
GitHub Actions experience, and where intentional divergences exist.

## Push mirror setup

```bash
# Add GitLab as a push mirror from the GitHub repo settings, or:
git remote add gitlab git@gitlab.com:<group>/packetforge.git
git push gitlab --mirror

# For automated mirroring: use GitHub → Settings → Mirrors → Add mirror
# Target: https://oauth2:<GITLAB_TOKEN>@gitlab.com/<group>/packetforge.git
```

GitLab's pull mirroring (GitLab → GitHub direction) is available on GitLab Premium.

## Pipeline parity

Every stage in `.gitlab-ci.yml` calls the same `ci/scripts/*.sh` as GitHub
Actions. The logic is identical — only the YAML orchestration differs.

| GitHub Actions job | GitLab CI job | Script |
|--------------------|---------------|--------|
| `lint` | `lint:python` + `lint:yaml` + `lint:parity` | `lint.sh` / `validate_yaml.sh` / `validate_parity.sh` |
| `test-unit` | `test:unit` | `test_unit.sh` |
| `test-contract` | `test:contract` | `test_contract.sh` |
| `test-provider` | `test:provider` | `test_provider.sh` |
| `test-integration` | `test:integration` | `test_integration.sh` |
| `test-regression` | `test:regression` | `test_regression.sh` |
| `mkdocs-strict` | `build:docs` | `docs.sh` |
| `smoke` | `smoke` | `smoke.sh` |
| `build-package` | `build:package` | `package.sh` |
| `release-gate` | `release:gate` | `release_gate.sh` |
| `publish-release` | `publish:pages` + `release:create-mr` | `release_pr.sh` |
| `lint-windows` | `windows-parity` | `test_unit.ps1` (pwsh runner) |

## Branch-aware rules (GitLab)

```yaml
# MR targeting dev → standard pipeline
rules:
  - if: $CI_MERGE_REQUEST_TARGET_BRANCH_NAME == "dev"

# MR targeting main → add regression + release-gate
rules:
  - if: $CI_MERGE_REQUEST_TARGET_BRANCH_NAME == "main"
```

These are already configured in `.gitlab-ci.yml`. The `test:regression` and
`build:package` jobs use `rules:` to gate on target branch.

## Issue templates

GitLab uses Markdown templates (`.gitlab/issue_templates/*.md`) rather than YAML
forms. The content mirrors the GitHub YAML forms:

| GitHub template | GitLab template |
|----------------|----------------|
| `feature.yml` | `Feature.md` |
| `bug.yml` | `Bug.md` |
| `chore.yml` | `Chore.md` |
| `docs.yml` | `Docs.md` |
| `security.yml` | `Security.md` |
| `release.yml` | `Release.md` |

The GitLab templates use `/label` quick actions to apply labels automatically.

## MR templates

`.gitlab/merge_request_templates/Default.md` and `Release.md` mirror the GitHub
PR templates. Set the default MR template in GitLab project settings.

## Issue-to-branch automation on GitLab

GitLab does not have a native "label added" webhook equivalent to GitHub Actions'
`issues: [labeled]`. Options:

1. **GitLab Webhooks** — configure a webhook on the `Issue Hook` event (includes
   label changes) pointing to a lightweight receiver that triggers a pipeline.
2. **Scheduled pipeline** — run `ci/scripts/issue_to_branch.sh` periodically;
   the script is idempotent (skips if branch already exists).
3. **ChatOps / slash command** — a GitLab ChatOps job that calls the script.

`ci/scripts/issue_to_branch.sh` auto-detects `$GITLAB_TOKEN` vs `$GH_TOKEN` and
switches API backends accordingly.

## CODEOWNERS

`.github/CODEOWNERS` is honoured by GitLab 15.8+ (project settings → Merge
requests → Approval rules → "Code owners"). No separate `.gitlab/CODEOWNERS` is
needed; the file in `.github/` works for both platforms.

## GitHub-specific features that do not translate

| Feature | GitHub | GitLab |
|---------|--------|--------|
| Issue forms (YAML) | `.github/ISSUE_TEMPLATE/*.yml` | Not supported — use Markdown templates |
| `workflow_dispatch` | Native | Use manual pipeline trigger or `trigger:` jobs |
| GitHub Pages deploy | `peaceiris/actions-gh-pages` | GitLab Pages via `publish:pages` job (already in `.gitlab-ci.yml`) |
| Release assets | `softprops/action-gh-release` | GitLab Releases API (`glab release create`) |

## Windows runner registration (GitLab)

To enable the `windows-parity` job:

```powershell
# On the Windows machine:
gitlab-runner register `
  --url https://gitlab.com `
  --token <RUNNER_TOKEN> `
  --executor shell `
  --shell pwsh `
  --tag-list windows `
  --description "Windows PowerShell 7 runner"
```

The job fires only when `$CI_RUNNER_TAGS =~ /windows/` matches.
The runner config (`config.toml`) must set `shell = "pwsh"` so GitLab invokes
scripts via `pwsh -Command` rather than `sh`.

See also: `docs/guides/cicd.md` for full CI documentation.
