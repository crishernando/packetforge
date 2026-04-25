# Trade study — documentation modularity

## Question

Which documentation structuring discipline should packetforge adopt for new
content?

## Options

| Option | Strengths | Weaknesses |
|--------|-----------|------------|
| Pure markdown (status quo) | Lowest barrier; ubiquitous | No machine-checkable structure; large corpora drift |
| [Diátaxis](https://diataxis.fr/) | Clear four-quadrant taxonomy | Quadrants are advisory only; no validation tooling |
| [C4 model](https://c4model.com/) | Excellent for architecture diagrams | Doesn't address content structure beyond architecture |
| RHEL Modular | Enforceable rules, mature ecosystem, user-story rooted | New convention; AsciiDoc surface area for authors |

## Decision

**RHEL Modular**, captured in ADR-0029 and ADR-0030. Drivers:

- Public Red Hat ecosystem alignment (downstream packaging, RHEL-style PRs)
- Rigorous user-story basis
- Enforceability: 20-rule linter integrated into CI
- Scaling: single-purpose modules + assemblies prevent the "one-giant-page"
  drift seen in pure-markdown corpora

## Trade-offs

- AsciiDoc tooling has a learning curve for authors used to GitHub-flavor
  Markdown. Mitigation: scaffold via `packetforge docs new`, lint catches
  most rule violations in CI, modular-docs-authoring.md walks new
  contributors through the workflow.
- Two parallel trees (markdown + adoc) means we have to keep cross-link
  hygiene; mitigated by the audit's broken-xref check.

## Links

- [ADR-0029](../adrs/0029-rhel-modular-docs.md)
- [ADR-0030](../adrs/0030-modular-markdown-coexistence.md)
