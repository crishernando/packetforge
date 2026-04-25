# Trade Study: Constraint Language

## Question

How should cross-element graph-level constraints (gate checks) be expressed?

## Options

| Option | Pros | Cons |
|---|---|---|
| **SHACL** (chosen) | W3C standard, declarative, diffable TTL files, tool ecosystem, aligns with RDF if needed later | learning curve, tooling installation friction (mitigated by Python fallback) |
| OCL (Object Constraint Language) | UML-native, well known in MBSE | Python tooling weak, harder to diff |
| Hand-written Python | full power, easy to start | drifts, hard to review, no standard |
| JSON Schema | simple, ubiquitous | no graph traversal — single-element only |
| Cypher / SPARQL queries | expressive | requires running a graph database |

## Decision

SHACL with a Python fallback runner. The fallback covers every shape we ship. The optional `pyshacl` dependency is the escape hatch for future advanced shapes (recursion, custom validators).

## Drivers

- Gates are the most-reviewed artefact; readability of the constraint corpus matters more than runtime perf.
- W3C standardisation gives long-term portability.

## See also

- [ADR-0022: Pydantic + SHACL for DEM constraints](../adrs/0022-pydantic-shacl-constraints.md)
