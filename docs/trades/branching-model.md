# Trade Study — Branching Model

## Decision: GitFlow-Lite (main + dev)

See [ADR-0017](../adrs/0017-gitflow-lite.md).

## Options evaluated

### Option A: Trunk-Based Development (TBD)

All commits land on `main`. Feature flags control incomplete work.

| Criterion | Assessment |
|-----------|-----------|
| Simplicity | High — one branch to rule them all |
| Release control | Low — every commit could be a release |
| Feature flag overhead | High — every in-progress feature needs a flag |
| Team size fit | Optimal for teams ≥ 10 with mature flag infrastructure |
| CI gate burden | Very high — every commit must pass full production gate |

**Verdict: Rejected.** Feature flags add significant complexity for a project at
this scale. CI gates on every commit to `main` slow down the developer feedback loop.

### Option B: GitHub Flow (main + short-lived branches)

Branches cut from `main`, merged directly to `main` via PR. No integration branch.

| Criterion | Assessment |
|-----------|-----------|
| Simplicity | High |
| Release control | Medium — tags on main commits |
| Integration risk | Medium-High — no buffer to catch cross-branch conflicts |
| Hotfix complexity | Low — always branch from main |
| CI overhead | Medium — same gate for all PRs |

**Verdict: Rejected.** No integration buffer means incompatible feature branches
can reach `main` before mutual testing. The lack of a `dev` integration branch
makes it harder to batch changes into a cohesive release.

### Option C: Full GitFlow

`main`, `develop`, `release/*`, `hotfix/*`, `support/*`.

| Criterion | Assessment |
|-----------|-----------|
| Ceremony | High — multiple branch types, complex merge rules |
| Suited for | Large teams, long-lived parallel releases |
| Overhead at current scale | Excessive |
| Automation complexity | High |

**Verdict: Rejected.** `release/*` and `hotfix/*` branches add process overhead
without benefit at the current team size (1-5 engineers). The `dev` buffer in
GitFlow-Lite captures 90% of the value at 20% of the ceremony.

### Option D: GitFlow-Lite (selected)

`main` (protected, tagged) + `dev` (integration). All feature/fix branches merge
to `dev`. Periodic `dev → main` release PR.

| Criterion | Assessment |
|-----------|-----------|
| Simplicity | Medium — two long-lived branches |
| Release control | High — explicit `dev → main` release PR with full gate |
| Integration buffer | Yes — `dev` absorbs cross-branch conflicts |
| Hotfix complexity | Low — branch from `main`, merge to both |
| Automation fit | Excellent — `release-pr.yml` + branch-protection automation |
| CI overhead | Tiered — lighter gate on `dev`, full gate on `main` |

**Verdict: Selected.** Best balance of control, simplicity, and automation
compatibility for a project at this maturity level.
