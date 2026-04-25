# ADR-0022: Pydantic + SHACL for DEM Constraints

- Status: Accepted
- Date: 2026-04-25

## Context

The DEM needs two layers of validation: (1) per-element field-level checks (types, ranges, enums) and (2) cross-element graph-level checks (every requirement has a verifying test case, every hazard with severity ≥ S2 has a mitigation).

## Decision

Use **Pydantic v2** for layer 1 (field-level). Use **SHACL** shapes for layer 2 (graph-level). Run SHACL via a Python fallback by default (no extra deps in CI hot path) and via `pyshacl` when `PACKETFORGE_USE_PYSHACL=1` is set.

## Consequences

- Both layers are declarative; non-Python authors can read shapes.
- Pydantic gives instant editor feedback; SHACL gives gate-time correctness.
- Two languages to maintain (Python class + TTL file). Mitigated by code-gen hooks.
- The fallback runner is ~250 LoC and covers every shape we ship; pyshacl is the escape hatch for advanced shapes if ever needed.
