# Migration

This guide is for teams bringing an existing systems-engineering corpus into a packetforge-arch DEM. The goal is incremental adoption: never throw away what you have, layer the DEM on top.

## Starting points

| You have | Recommended ingestion |
|---|---|
| DOORS / ReqIF requirements | export to ReqIF, write a one-shot script that emits one `Requirement` YAML per artefact |
| Excel hazard log | one-shot script emitting `Hazard` + `Mitigation` elements |
| Capella / Cameo MBSE model | export each viewpoint to JSON, map to DEM viewpoints (see below) |
| Markdown ADD/SRS in git | wrap auto-sections with `<!-- DEM:BEGIN ... -->` fences and start filling DEM behind them |
| AAS already in use | use the AAS `Identification` IRIs as DEM `Component.id` |

## Recommended order

1. **Stakeholders and concerns** — one afternoon. Captures program intent.
2. **Requirements** — bulk import from ReqIF or Excel; preserve original IDs as DEM `id`.
3. **Components and interfaces** — the structural backbone.
4. **Hazards and zones** — needed for CDR.
5. **Test cases** — the last pass; ties everything to verification evidence.

You can pass the PDR gate after step 1+2; the CDR gate after step 1–5.

## Mapping Capella viewpoints

| Capella | packetforge-arch DEM viewpoint |
|---|---|
| Operational Analysis | `operational` |
| System Analysis | `functional` |
| Logical Architecture | `structural` |
| Physical Architecture | `physical` |

Behavioral, information, and verification viewpoints don't have direct Capella analogues — they are usually documented elsewhere and pulled in during this migration.

## Round-tripping

The DEM is the source of truth going forward. If you must keep ReqIF/AAS/SysML in sync downstream, write a one-way export from the DEM rather than a bidirectional sync — it is dramatically simpler and avoids merge conflicts.

## Common pitfalls

- **ID re-numbering**: don't. Keep original IDs even if they're ugly. Trace stability matters more than aesthetics.
- **Big-bang import**: don't. Migrate one phase's worth of artefacts at a time and validate between each.
- **Ignoring provenance**: every imported element should carry a `provenance` block listing the source system, source ID, and import date. The DEM model has a first-class field for this.

## Tooling

The CLI's `arch add` subcommand accepts `--from <file.json>` for bulk import. Standard adapters ship for ReqIF and AAS JSON; other formats are a few dozen lines of Python.
