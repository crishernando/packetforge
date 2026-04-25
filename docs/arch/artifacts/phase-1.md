# Phase 1 — Architecture (PDR)

Phase 1 produces the **Architecture Description Document (ADD)** plus the supporting viewpoint diagrams that anchor a Preliminary Design Review (PDR).

## Inputs

- DEM root populated through Phase 0 (concept).
- Stakeholder list (from `Stakeholder` elements).
- Concerns and required viewpoints (from the `concerns/` folder if present).
- Standards profile selected for the program (e.g. INCOSE + IEC 62443 + IEC 62061).

## Generators run

| Generator | Mode | Output |
|---|---|---|
| `generate add --phase 1` | TEMPLATE_PLUS_DEM | `ADD.md` with viewpoint sections |
| `generate srs` | AUTOMATED | `SRS.md` table of system-level requirements |
| `generate icd --interface <id>` | AUTOMATED | `ICD-<id>.md` per external interface |
| `generate n_squared` | AUTOMATED | `N2-matrix.md` interface coupling matrix |
| `generate rtm` | AUTOMATED | `RTM.md` requirements traceability matrix |
| `generate adoc` | AUTOMATED | architecture decision overview |

## Gate validated

`packetforge arch validate gate PDR --dem <root>` checks:

- every `Stakeholder` has at least one `Concern`
- every `Concern` is addressed by at least one `Viewpoint`
- every `Requirement` has a non-empty rationale
- every external interface has a draft `ICD` reference
- the operational viewpoint contains at least one `Mission` element
- the functional viewpoint defines the top-level `FunctionalDecomposition`

Any failures block PDR sign-off; waivers are explicit DEM elements stored under `waivers/`.

## Exit criteria

- ADD reviewed and committed under `docs/`.
- All N² couplings documented with provisional ICDs.
- Open issues captured as `Risk` elements with owners and target phases.

## Handoff to Phase 2

Phase 2 (CDR) consumes the ADD plus all `Subsystem`, `Interface`, and `Requirement` elements created here. The change-impact engine begins enforcing zone routing once Phase 1 is closed.
