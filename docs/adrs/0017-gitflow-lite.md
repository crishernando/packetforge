# ADR-0017 — GitFlow-Lite: main + dev Branching Model

| Field      | Value          |
|------------|----------------|
| Status     | Accepted       |
| Date       | 2026-04-25     |
| Deciders   | @crishernando  |

## Context

The project needed a branching strategy that:
- Keeps `main` always production-ready and protected.
- Provides an integration buffer (`dev`) where features accumulate before a release.
- Scales from a solo maintainer to a small team without excessive ceremony.
- Integrates cleanly with GitHub Actions and GitLab CI branch-aware rules.

## Decision

**GitFlow-Lite**: two long-lived branches.

| Branch | Role | Protection |
|--------|------|------------|
| `main` | Public-ready, tagged releases only | Full (signed commits, linear history, 1 approval, all CI gates) |
| `dev`  | Integration, may drift from main | Lighter (1 approval, standard CI gates, no linear-history requirement) |

Feature/fix/chore branches are cut from `dev`, merged back to `dev` via PR.
Releases flow from `dev` → `main` via a release PR created by `release-pr.yml`.

**Naming conventions**:
- `feature/<NNNN>-<slug>` — new functionality
- `fix/<NNNN>-<slug>` — bug fixes
- `chore/<NNNN>-<slug>` — maintenance
- `docs/<NNNN>-<slug>` — documentation
- `security/<NNNN>-<slug>` — security patches
- `release/<version>` — release preparation (rare; usually automated)

## Alternatives considered

| Model | Verdict |
|-------|---------|
| Trunk-Based Development | No release buffer; requires feature flags at scale. Too much discipline overhead for current team size. |
| Full GitFlow | `release/*`, `hotfix/*`, `support/*` branches add ceremony without benefit at this scale. |
| GitHub Flow (main-only) | No integration buffer; direct merges to main require all CI to gate every small change at production level. |

## Consequences

- Hotfixes: cut from `main`, merge to both `main` and `dev`.
- Releases: automated via `workflow_dispatch` → `release-pr.yml` → PR `dev`→`main`.
- The `dev` branch is allowed to drift from `main` between releases; the release PR reconciles them.
- Branch protection scripts in `ci/scripts/setup_branch_protection.{sh,ps1}` automate the enforcement.
- Documented in `docs/guides/branch-governance.md`.
