# Gates

A **gate** is an executable, machine-checkable quality bar applied at the end of a phase. Gates are SHACL shape collections plus a small Python orchestrator. Each gate produces a JUnit XML report and a markdown summary.

## Gates shipped

| Gate | Phase | Shape file | What it checks |
|---|---|---|---|
| `PDR` | 1 → 2 | `shacl/gate_pdr.ttl` | concerns covered, requirements have rationale, ICDs drafted |
| `CDR` | 2 → 3 | `shacl/gate_cdr.ttl` | every requirement verified, hazards mitigated, zones modelled |
| `FAT` | 4 | `shacl/gate_fat.ttl` | every test case has a result, no unresolved Sev-S2+ hazards |
| `SAT` | 4 | `shacl/gate_sat.ttl` | site configurations validated, residual risk accepted |

## Running a gate

```bash
packetforge arch validate gate CDR --dem examples/arch/aerocomposite-cell/dem
```

Exit code is `0` on PASS, non-zero on FAIL. JSON output:

```json
{"gate": "CDR", "status": "PASS", "checks": 42, "passed": 41, "waived": 1, "failed": 0}
```

## Waivers

Any check can be waived by adding a DEM `Waiver` element pointing at the failing element ID and the violated shape ID. Waivers carry: owner, expiry date, justification, mitigating controls. Waivers are listed in the gate report — they do not silently disappear.

## Reports

The runner emits two files per invocation:

- `gate-<NAME>-report.md` — human-readable, suitable for upload as a CI artifact.
- `gate-<NAME>-junit.xml` — machine-readable, consumed by GitLab/GitHub test result UIs.

## Customising shapes

Shapes live in `src/packetforge_arch/shacl/`. They are TTL files using the SHACL vocabulary; the runner has both a Python fallback path (default, no extra deps) and an optional `pyshacl` path (set `PACKETFORGE_USE_PYSHACL=1`). Both paths produce identical results for the shipped shapes.

## CI integration

- GitHub Actions: jobs `arch:gate:CDR` and `arch:gate:FAT` upload the markdown report as an artifact and the JUnit XML as a test report.
- GitLab CI: same jobs surface JUnit through the merge-request widget natively.
