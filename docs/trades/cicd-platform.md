# CI/CD platform

## Context

We want one canonical CI definition that mirrors cleanly to both GitLab and GitHub.

## Options

- **GitLab CI canonical, GitHub mirror** — All logic in shared shell scripts.
- **GitHub Actions canonical, GitLab mirror** — Same approach, opposite direction.
- **CircleCI / Travis / Drone** — Single platform.

## Criteria

- Pages support
- Mirror parity
- Shell-script reuse
- Local exec

## Scoring

| Criterion | GitLab CI canonical, GitHub mirror | GitHub Actions canonical, GitLab mirror | CircleCI / Travis / Drone |
|---|---|---|---|
| Pages support | high | high | varies |
| Mirror parity | high | high | varies |
| Shell-script reuse | high | high | high |
| Local exec | high (gitlab-runner exec) | med (act) | varies |

## Decision

**GitLab CI canonical** because of `gitlab-runner exec docker` parity and built-in Pages. GitHub Actions mirrors via `.github/workflows/ci.yml` calling the same scripts.

## Consequences

- All CI logic is in `ci/scripts/*.sh`.
- Either YAML can be rewritten without touching the scripts.
