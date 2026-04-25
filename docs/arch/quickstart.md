# Quickstart

This guide takes you from zero to a passing CDR gate in about ten minutes, using the shipped aero-composite lay-up cell example.

## Install

```bash
pip install -e ".[dev,arch]"
```

The `arch` extra pulls in `pydantic`, `pyyaml`, `jinja2`, `rdflib`, `pyshacl`, `networkx`. All are runtime-pure Python.

## Verify the install

```bash
packetforge arch --help
```

You should see eight subcommands: `add`, `coverage`, `generate`, `impact`, `init`, `standards-map`, `trace`, `validate`.

## Run against the example

```bash
packetforge arch validate --dem examples/arch/aerocomposite-cell/dem
```

Output ends with `is_valid: true` plus four warnings about test-case coverage gaps that are intentional in the example.

```bash
packetforge arch validate gate CDR --dem examples/arch/aerocomposite-cell/dem
```

Should print `gate: CDR  status: PASS  waivers: 1`.

```bash
packetforge arch generate add --phase 1 --dem examples/arch/aerocomposite-cell/dem --out /tmp/add-out
```

Produces `/tmp/add-out/ADD.md`. Open it; observe the `<!-- DEM:BEGIN ... -->` fences delimiting auto-generated sections.

## Start your own DEM

```bash
mkdir my-system && cd my-system
packetforge arch init --root dem
```

This creates the standard folder layout under `dem/`. Add elements:

```bash
packetforge arch add stakeholder --id STK-001 --name "Plant manager" --root dem
packetforge arch add concern --id CON-001 --description "Cycle time below 90s" --stakeholder STK-001 --root dem
packetforge arch add requirement --id REQ-001 --text "System shall complete one cycle in <=90s" --rationale "Throughput target" --root dem
```

Validate after each meaningful change:

```bash
packetforge arch validate --dem dem
```

When you have enough elements to attempt a gate:

```bash
packetforge arch validate gate PDR --dem dem
```

## Next steps

- [Iteration model](iteration-model.md) — what happens between gates
- [DEM reference](dem-reference.md) — what artifacts you can produce
- [CI/CD integration](cicd-integration.md) — wire the gates into your pipeline
- [Migration guide](migration.md) — bringing existing systems-engineering data in
