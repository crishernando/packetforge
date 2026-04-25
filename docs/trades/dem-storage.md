# Trade Study: DEM Storage Backend

## Question

Where should the DEM live at rest?

## Options

| Option | Pros | Cons |
|---|---|---|
| **YAML files on disk** (chosen) | git-friendly diffs, human-readable, no server, easy backup, trivial CI | slower on huge models (>10k elements), no native query language |
| SQLite | fast queries, single-file, embedded | binary diffs in git, requires SQL skill for ad-hoc inspection |
| Neo4j / JanusGraph | rich graph queries, native traversal | server to operate, license cost, opaque to reviewers |
| RDF triplestore | aligns with SHACL natively, semantic web standards | learning curve, tooling immature for engineering teams |

## Decision

YAML on disk. A 5000-element model loads in ~0.5 s; that envelope covers >95% of expected programs. If a program crosses 50k elements we revisit (likely picking SQLite as a derived index, keeping YAML as source of truth).

## Drivers

- Reviewability in PRs is non-negotiable.
- No database operations team should be needed to adopt the extension.
- SHACL works fine over an RDF graph derived in-memory from YAML.

## See also

- [ADR-0026: YAML-on-disk DEM storage](../adrs/0026-yaml-disk-storage.md)
