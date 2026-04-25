# Modular doc authoring

This guide walks through creating, linting, and assembling modular
AsciiDoc content for packetforge.

## Layout

```
docs/modular/
├── _attributes.adoc      # shared attributes (not a module)
├── modules/
│   ├── concepts/  con-*.adoc      # "Understand" modules
│   ├── procedures/ proc-*.adoc    # "Do" modules
│   └── references/ ref-*.adoc     # "Look up" modules
├── assemblies/
│   └── assembly-*.adoc            # one user story per file
└── snippets/
    └── snip-*.adoc                # reusable text fragments (no H1, no ID)
```

## Workflow

### Scaffold

```bash
packetforge docs new concept   architecture-overview
packetforge docs new procedure installing-foo
packetforge docs new reference cli-commands
packetforge docs new assembly  getting-started
packetforge docs new snippet   prerequisites-python
```

### Lint

```bash
packetforge docs lint docs/modular/
```

Outputs:
- `text` (default), `json`, or `junit` for CI ingestion.

### Audit

```bash
packetforge docs audit docs/modular/
```

Reports orphan modules, broken cross-references, and the most-reused
modules. CI fails on orphan or broken-xref counts.

### Assemble

```bash
packetforge docs assemble docs/modular/assemblies/assembly-getting-started.adoc
```

Resolves every `include::` directive recursively into a single flat output
suitable for piping into `asciidoctor` or for manual review.

## Linter

The 20 `MOD###` rules cover file naming, ID conventions, sentence-case
titles, gerund vs noun-phrase title rules, allowed procedure section
headings, snippet constraints, no-module-nesting, no-duplicate-IDs,
deprecated-tag detection, and more.

See [the rules reference](../modular/modules/references/ref-modular-doc-rules.adoc)
for the full catalog.

## CI integration

Both GitHub Actions and GitLab CI run `bash ci/scripts/lint_modular_docs.sh`
on every PR. The job is required-status-check eligible.

## Related

- [ADR-0029 RHEL Modular Documentation](../adrs/0029-rhel-modular-docs.md)
- [ADR-0030 Markdown coexistence](../adrs/0030-modular-markdown-coexistence.md)
- [Trade study — docs modularity](../trades/docs-modularity.md)
