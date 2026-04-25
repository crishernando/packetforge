# Phase 2 — Detailed Design (CDR)

Phase 2 produces the subsystem specifications, the safety case skeleton, and the security zone/conduit model that anchor a Critical Design Review (CDR).

## Inputs

- Closed ADD from Phase 1.
- Refined `Component` and `Interface` elements with full attribute coverage.
- Hazard list seeded under `hazard/`.
- Security `Zone` and `Conduit` elements aligned with IEC 62443-3-2.

## Generators run

| Generator | Mode | Output |
|---|---|---|
| `generate subsystem-spec --component <id>` | TEMPLATE_PLUS_DEM | `SS-<id>.md` per subsystem |
| `generate hazard_log` | AUTOMATED | `HazardLog.md` with hazards, severities, mitigations |
| `generate zone_conduit` | AUTOMATED | `ZoneConduit.md` IEC 62443 model |
| `generate signal_list` | AUTOMATED | `SignalList.md` ISA-88/95 tag dictionary |
| `generate aas` | AUTOMATED | `AAS.json` IEC 63278 submodel |
| `generate statecharts` | AUTOMATED | mermaid statechart per `StateMachine` |

## Gate validated

`packetforge arch validate gate CDR --dem <root>` checks (in addition to PDR):

- every `Requirement` has a `verified_by` `TestCase`
- every `Hazard` with severity ≥ S2 has a documented `Mitigation`
- every `Component` lists its allocated `Function`s
- every external `Interface` has a frozen ICD revision
- every `Zone` has at least one `Conduit` and a documented SL-T target
- safety functions have a SIL/PL assignment with rationale

## Exit criteria

- All subsystem specs reviewed.
- Hazard log baselined; remaining hazards have mitigation owners.
- Security zone/conduit model approved and traced to requirements.
- Change-impact engine fully enforced — no DEM mutation outside the four-zone routing.

## Handoff to Phase 3

Phase 3 freezes interfaces and begins implementation. CDR closure is the trigger for ECO discipline on any DEM change classified as Zone D.
