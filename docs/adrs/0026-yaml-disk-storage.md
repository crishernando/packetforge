# ADR-0026: YAML-on-Disk DEM Storage

- Status: Accepted
- Date: 2026-04-25

## Context

The DEM needs durable storage that is (a) git-friendly, (b) human-readable, (c) compatible with offline review, and (d) free of database server requirements.

## Decision

Persist the DEM as YAML files on disk: one element per file, one folder per element kind (snake-cased). Atomic writes via temp file + rename. No indexing layer at rest; the DEM store builds an in-memory index on load.

## Consequences

- Reviewers see DEM diffs in PRs without a special viewer.
- No external database to operate, secure, or back up.
- Loads on a 5000-element DEM take ~0.5 s in benchmark — fast enough for CI; slower than a graph database but acceptable.
- Trade study `trades/dem-storage.md` captures the alternatives considered (SQLite, Neo4j, JanusGraph, RDF triplestore).
