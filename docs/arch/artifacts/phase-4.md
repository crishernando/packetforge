# Phase 4 — Acceptance (FAT/SAT)

Phase 4 generates the Factory Acceptance Test (FAT) and Site Acceptance Test (SAT) plans, executes them, and produces the evidence package.

## Inputs

- Phase 3 implementation, with all `TestCase` elements linked to executable runners.
- Open `Risk` and `Hazard` elements with current mitigation status.

## Generators run

| Generator | Mode | Output |
|---|---|---|
| `generate fat-plan` | TEMPLATE_PLUS_DEM | `FAT-Plan.md` with procedures per requirement |
| `generate sat-plan` | TEMPLATE_PLUS_DEM | `SAT-Plan.md` field-acceptance procedures |
| `generate rtm` | AUTOMATED | final `RTM.md` with verification status column |
| `generate hazard_log` | AUTOMATED | residual-risk view |

## Gates validated

- `validate gate FAT` — every Phase-3 requirement has a passing or waived `TestCase` result.
- `validate gate SAT` — site-specific test cases pass under the documented site `Configuration`.

Both gates produce machine-readable JUnit XML reports plus a human-readable markdown summary; both are surfaced in CI as job artifacts.

## Exit criteria

- FAT closure memo signed (captured as a DEM `Decision` element).
- SAT closure memo signed.
- RTM shows ≥ 100 % of in-scope requirements with verified status.
- Final AAS submodel exported as the digital twin handoff to operations.

## After Phase 4

Operational changes after acceptance follow a smaller continuous loop: Zone A/B/C changes flow through CI; Zone D changes require formal Engineering Change Orders that link back to the original DEM provenance.
