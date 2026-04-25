# Aero-Composite Lay-up Cell — `packetforge-arch` reference example

This example walks through a complete discrete-automation production cell
described entirely with the **Domain Engineering Model (DEM)**. Every artefact
under `expected-output/` is regenerable from `dem/` with the
`packetforge arch generate` CLI.

## Cell summary

| Element | Description |
| --- | --- |
| Robot loader/unloader | ACME LR-180, 6-DOF |
| Automated Tape Laying head | LayMaster ATL-G3 on a gantry |
| Inspection | ScanCo LZ-700 laser scanner |
| Safety | SafeLight LC-220 light curtain, AS-540 area scanner, hard-wired e-stop |
| Network | PROFINET (control), OPC UA northbound, isolated safety bus |
| Quality | Vision system + dimensional measurement |

## DEM census

The `dem/` directory contains:

- **3** Stakeholders
- **8** LogicalSubsystems (ISA-95)
- **12** Requirements (FUNCTIONAL / PERFORMANCE / INTERFACE / CONSTRAINT / SAFETY / SECURITY / ENVIRONMENTAL)
- **15** Interfaces + 15 InterfaceControlDocuments
- **6** SafetyFunctions, **3** Hazards, **3** RiskControls
- **4** NetworkZones, **3** NetworkBoundaryControls, **2** CommunicationProtocols
- **5** PhysicalElements with RAMI 4.0 coordinates
- **2** DeploymentNodes (one safety-rated)
- **5** Signals (DI/AI/OPCUA/PROFINET tags)
- **3** SoftwareComponents (PLC, HMI, OPC UA gateway)
- **2** StateMachineModels (cell PackML mode + ATL ISA-88 phase)
- **8** TestCases + 8 VerificationEvents
- **4** AcceptanceCriteria (PDR / CDR / FAT / SAT)

## 7-step lifecycle

The cell is delivered along the V-model lifecycle. Each step writes new DEM
elements and re-runs the artefact pipeline.

### Step 1 — Concept

Capture stakeholders, the operational concept, and the high-level production
capability. Run `packetforge arch generate add --phase 0`.

### Step 2 — Requirements baseline (PDR)

Author the 12 requirements under `dem/requirement/`. Run
`packetforge arch validate gate PDR`. The PDR shape set checks every
requirement has a statement and that an `AcceptanceCriteria` for milestone
PDR exists.

### Step 3 — Architecture

Add `LogicalSubsystem`, `Interface`, `InterfaceControlDocument` elements.
Generate the ADD with `arch generate add --phase 1`.

### Step 4 — Detailed design (CDR)

Add `PhysicalElement`, `DeploymentNode`, `Signal`, `SafetyFunction`,
`NetworkZone`, `StateMachineModel`. Run
`arch validate gate CDR` — every Interface must now have an ICD link, every
SafetyFunction must declare achieved SIL/PL.

### Step 5 — Implementation

Add `SoftwareComponent` and `ConfigurationItem` elements; check them in.
The ADD is regenerated automatically by CI.

### Step 6 — Factory acceptance (FAT)

Populate `VerificationEvent` elements as tests are executed. Run
`arch validate gate FAT`. Each TestCase must have at least one
VerificationEvent. The example ships eight FAT events — seven `PASS` plus one
`WAIVED` (TC-SEC-001, deferred to SAT).

### Step 7 — Site acceptance (SAT) / handover

After installation, append SAT VerificationEvents and run
`arch validate gate SAT`. SAT shapes additionally require every
VerificationEvent to be `PASS` or `WAIVED`. After the gate passes, the AAS
submodels under `expected-output/aas-*.json` are the digital handover package.

## Re-generate everything

```bash
packetforge arch generate all \
    --phase 4 \
    --dem examples/arch/aerocomposite-cell/dem \
    --out examples/arch/aerocomposite-cell/expected-output
```

## Diffing

Contributors making changes to the example DEM should compare their
generated output against `expected-output/` using `git diff`. If the DEM
changes are intentional, regenerate `expected-output/` and commit both.
