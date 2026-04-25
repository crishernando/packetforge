# Trade Study: Diagram Format

## Question

What diagram format should generators emit for ADD/SRS/ICDs?

## Options

| Option | Pros | Cons |
|---|---|---|
| **Mermaid** (chosen) | renders in mkdocs-material out of the box, GitHub/GitLab native, text source diffs cleanly | limited diagram types, occasional layout quirks |
| PlantUML | richer diagram set, mature | requires a Java runtime in CI |
| Graphviz / DOT | layout quality | grayscale aesthetic, less appealing for stakeholders |
| Drawio / OmniGraffle | beautiful | binary files, not generatable from DEM |
| SVG hand-drawn | beautiful, scriptable | high authoring cost |

## Decision

Mermaid for all generated diagrams (zone graphs, N², state machines). Hand-drawn SVG/PNG remains an option for the title page of the ADD where a polished hero illustration is desired.

## Drivers

- Generators must produce diffable text from DEM diffs.
- mkdocs-material renders mermaid natively — no extra plugin.
- GitHub markdown previews mermaid in PRs — reviewers see diagram changes inline.

## See also

- [ADR-0008: MkDocs Material](../adrs/0008-mkdocs-material.md)
