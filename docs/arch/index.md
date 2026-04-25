# Architecture description extension

`packetforge-arch` is an **ISO/IEC/IEEE 42010:2022** architecture description
extension for packetforge. It lets engineers describe complex discrete
automation production cells from a single **Domain Engineering Model (DEM)**,
and derives every viewpoint artifact, change-impact zone, and gate validator
from it.

## DEM-as-truth

```mermaid
graph LR
  DEM[Domain Engineering Model<br/>YAML in git]
  subgraph Views
    V1[Operational]
    V2[Functional]
    V3[Structural]
    V4[Behavioral]
    V5[Physical]
    V6[Information]
    V7[Network/Security]
    V8[Safety]
    V9[Verification]
    V10[Implementation]
  end
  subgraph Artifacts
    A1[ADD]
    A2[SRS]
    A3[ICDs]
    A4[RTM]
    A5[AAS submodels]
    A6[Hazard log]
    A7[Statecharts]
  end
  DEM --> V1
  DEM --> V2
  DEM --> V3
  DEM --> V4
  DEM --> V5
  DEM --> V6
  DEM --> V7
  DEM --> V8
  DEM --> V9
  DEM --> V10
  DEM --> A1
  DEM --> A2
  DEM --> A3
  DEM --> A4
  DEM --> A5
  DEM --> A6
  DEM --> A7
```

The DEM is the **only** thing humans hand-author. Views and artefacts are
derived. SHACL shapes constrain the DEM. Gates run those shapes. Change-impact
analysis classifies DEM diffs into Zones A-D.

## How it fits packetforge

`packetforge` is the deterministic TaskPacket / gateway core. `packetforge-arch`
is an **optional extra** (`pip install -e ".[arch]"`) that bolts on:

- A new top-level package `packetforge_arch/` with no required code dependency
  on the rest of packetforge.
- A new CLI subcommand group `packetforge arch ...` mounted into the existing
  `click` CLI.
- A new docs tab "Architecture" in the mkdocs site.
- Optional CI jobs (`lint:dem`, `arch:gate:CDR`, `arch:impact`,
  `arch:generate-preview`).

If you don't install the `arch` extra, packetforge's behaviour is unchanged.

## Read next

- [Quickstart](quickstart.md) — clone → init → ADD in 30 minutes.
- [DEM reference](dem-reference.md) — every Pydantic element with its fields.
- [Viewpoints](viewpoints/operational.md) — the ten ISO 42010 viewpoints.
- [Iteration model](iteration-model.md) — the four-zone change pattern.
- [Gates](gates.md) — PDR / CDR / FAT / SAT validators.
