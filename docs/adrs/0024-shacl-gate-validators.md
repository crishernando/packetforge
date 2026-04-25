# ADR-0024: SHACL-based Gate Validators

- Status: Accepted
- Date: 2026-04-25

## Context

Phase gates (PDR/CDR/FAT/SAT) need to be machine-checkable, version-controlled, and auditable. Hand-written Python checks would drift; SQL-style queries on DEM YAML would not be reusable for human inspection.

## Decision

Express each gate as a collection of SHACL shapes (TTL files under `src/packetforge_arch/shacl/`). The gate runner loads the appropriate shape file, validates the DEM, classifies failures vs. waivers, and emits both markdown and JUnit XML reports.

## Consequences

- Gates are textually diffable and reviewable in PRs.
- Adding a new check is a TTL edit + a unit test; no Python required.
- Programs that want stricter or laxer gates fork the TTL files in their own repo.
- The Python fallback runner means CI doesn't need RDF tooling installed by default.
