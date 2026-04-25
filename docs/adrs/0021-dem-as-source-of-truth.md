# ADR-0021: Domain Engineering Model as Single Source of Truth

- Status: Accepted
- Date: 2026-04-25

## Context

A 42010 architecture description must serve many audiences (stakeholders, designers, safety, security, test) and drive many artefacts (ADD, SRS, ICDs, hazard log, AAS submodel). Without a single backing data model, these artefacts diverge within weeks.

## Decision

Adopt a **Domain Engineering Model (DEM)** as the only authoritative store of architectural facts. All generators read from the DEM, all gates validate the DEM, all change-impact analysis runs over DEM diffs. Markdown artefacts are renderings, never sources.

Implementation: Pydantic v2 models per element kind, persisted as YAML files on disk, validated by SHACL shapes.

## Consequences

- Tooling complexity moves into the DEM layer; downstream artefacts get simpler.
- Round-tripping with external tools is one-way (export only) by default.
- Authoring workflow shifts: humans edit YAML or call `arch add`, not markdown.
- Trade study captured in `trades/dem-storage.md` covers the YAML-vs-graph-database decision.
