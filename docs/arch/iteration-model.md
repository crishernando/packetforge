# Iteration Model

packetforge-arch follows a **phase-gated, change-routed** model. Phases are linear at first issue (Concept → PDR → CDR → Implementation → FAT/SAT) but the DEM lives forever — after acceptance, all changes flow through the same four-zone change-impact engine that enforced discipline during development.

## The five phases

| Phase | Name | Gate | Primary artifacts |
|---|---|---|---|
| 0 | Concept | — | concept brief, stakeholders, missions |
| 1 | Architecture | PDR | ADD, SRS, RTM, ICDs, N² |
| 2 | Detailed design | CDR | subsystem specs, hazard log, zone/conduit, AAS |
| 3 | Implementation | — | code, refreshed RTM, signal list |
| 4 | Acceptance | FAT/SAT | FAT/SAT plans + results, evidence package |

## Iteration inside a phase

Each phase is an iteration of the same loop:

1. **Author DEM elements** (or update existing ones) using `packetforge arch add`.
2. **Validate** structurally (`arch validate --dem ...`) — this runs Pydantic + SHACL.
3. **Run the gate** for the phase (`arch validate gate <PHASE> --dem ...`).
4. **Generate artifacts** (`arch generate <kind> ...`).
5. **Review and merge** through PR; the change-impact engine annotates the PR with zone classification.

## Iteration after acceptance

The phase machine retires; only the change-impact engine remains. Each PR:

- classifies every DEM mutation into Zone A/B/C/D,
- regenerates Zone A artifacts automatically,
- patches Zone B fenced sections and flags the PR,
- emails Zone C owners,
- blocks Zone D unless an ECO element is committed.

## Why phases are not waterfall

Inside a phase, the DEM is mutated freely. Across phase gates, the gate validator is a hard quality bar — but the *content* of the DEM keeps growing, never gets thrown away, and never needs to be re-keyed into a different tool. The same DEM that passes PDR is the one that passes FAT.
