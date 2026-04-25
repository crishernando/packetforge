# Viewpoint — Physical

- **Viewpoint ID:** `physical`
- **Stakeholders:** Mechanical engineering, Electrical engineering, Field service
- **Concerns:**
  - Where is each device?
  - What I/O does it have?
- **Standards:**
  - RAMI-4.0 Asset layer — Asset placement
- **Model kinds:** Equipment hierarchy, Signal list, P&ID overview
- **DEM elements used:** `PhysicalElement`, `DeploymentNode`, `Signal`

## Render against the aero-composite cell

```bash
packetforge arch view physical --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
