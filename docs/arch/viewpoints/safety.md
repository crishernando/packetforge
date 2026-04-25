# Viewpoint — Safety

- **Viewpoint ID:** `safety`
- **Stakeholders:** Safety engineering, Operations, Compliance
- **Concerns:**
  - What hazards are present?
  - Are required SIL/PL achieved?
  - Is the FMEA documented?
- **Standards:**
  - IEC-61508-2 §7 — Hardware safety integrity
  - IEC-62061 §5 — Machinery functional safety
  - ISO-13849-1 §4 — Performance Level
  - IEC-60812 §5 — FMEA
- **Model kinds:** Hazard log, SIL/PL allocation table, FMEA worksheet
- **DEM elements used:** `Hazard`, `RiskControl`, `SafetyFunction`

## Render against the aero-composite cell

```bash
packetforge arch view safety --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
