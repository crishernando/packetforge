# Viewpoint — Verification

- **Viewpoint ID:** `verification`
- **Stakeholders:** Quality assurance, Test engineering, Customer acceptance
- **Concerns:**
  - Are all requirements covered by tests?
  - Has each test produced a verdict?
- **Standards:**
  - IEEE-829 all — Test documentation
  - INCOSE-SE-HBv4 Ch. 5 — V&V
- **Model kinds:** Requirements Traceability Matrix, FAT plan, SAT plan
- **DEM elements used:** `TestCase`, `TestProcedure`, `VerificationMethod`, `VerificationEvent`, `AcceptanceCriteria`

## Render against the aero-composite cell

```bash
packetforge arch view verification --dem examples/arch/aerocomposite-cell/dem
```

Excerpt — see [examples/arch/aerocomposite-cell/expected-output/](https://github.com/crishernando/packetforge/tree/dev/examples/arch/aerocomposite-cell/expected-output) for the full render.
