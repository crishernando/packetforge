# Phase 3 — Implementation

Phase 3 turns the frozen architecture into running software, hardware bring-up, and integrated test harnesses. The DEM continues to evolve but only through controlled change zones.

## Inputs

- CDR-closed DEM with all `Subsystem`, `Interface`, `Requirement`, `Hazard`, and `Zone` elements baselined.
- Test cases drafted in Phase 2 attached to each verifiable requirement.

## Generators run

| Generator | Mode | Output |
|---|---|---|
| `generate srs` | AUTOMATED | refreshed `SRS.md` (regression baseline) |
| `generate icd` | AUTOMATED | refreshed ICDs (only Zone B sections regen) |
| `generate signal_list` | AUTOMATED | refreshed tag dictionary |
| `generate aas` | AUTOMATED | refreshed `AAS.json` |
| `generate rtm` | AUTOMATED | live `RTM.md` showing implementation status |

## Gate validated

There is no formal gate at the end of Phase 3 in this extension; instead the change-impact engine runs on every PR to enforce:

- Zone A changes auto-regenerate artifacts.
- Zone B changes regenerate fenced sections and flag the PR for reviewer attention.
- Zone C changes notify owners listed on affected DEM elements.
- Zone D changes block the PR until an `ECO` element is present and approved.

## Exit criteria

- All `Component`s have implementation pointers (`source_file`, repo path, or container image).
- All test cases linked to executable test IDs.
- RTM shows ≥ 80 % requirement implementation coverage.

## Handoff to Phase 4

Phase 4 executes Factory Acceptance Tests against the implemented system; the DEM is the source of truth for what must pass.
