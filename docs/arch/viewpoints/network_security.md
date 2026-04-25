# Viewpoint — Network / Security

- **Viewpoint ID:** `network_security`
- **Stakeholders:** IT/OT security, Controls engineering
- **Concerns:**
  - How are zones segmented?
  - Which conduits cross which boundaries?
  - What SL-T applies?
- **Standards:**
  - IEC-62443-3-2 §4 — Zone & conduit definition
  - IEC-62443-3-3 FR1..FR7 — Foundational requirements
- **Model kinds:** Zone diagram, Conduit table, SL matrix
- **DEM elements used:** `NetworkZone`, `NetworkBoundaryControl`, `CommunicationProtocol`, `DeploymentNode`

## Render against the aero-composite cell

```bash
packetforge arch view network_security --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
