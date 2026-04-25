# System Requirements Specification

> Conforms to ISO/IEC/IEEE 29148:2018 §9. Generated from the DEM —
> edit requirement YAMLs under `arch/dem/requirement/` and re-run
> `packetforge arch generate srs`.

**Total requirements:** 12

## 1. Introduction

This document captures the system requirements derived from the
Domain Engineering Model (DEM).

## 2. Requirements

| ID | Type | Priority | Verifiable | Statement |
| --- | --- | --- | --- | --- |
| `REQ-CON-001` | CONSTRAINT | MEDIUM | yes | The cell shall fit within 8 m x 6 m footprint. |
| `REQ-ENV-001` | ENVIRONMENTAL | MEDIUM | yes | The cell shall operate at 18-30 °C and 30-70% RH. |
| `REQ-FUN-001` | FUNCTIONAL | MEDIUM | yes | The cell shall lay tape with positional accuracy within ±0.5 mm. |
| `REQ-FUN-002` | FUNCTIONAL | MEDIUM | yes | The robot shall load and unload parts within 30 s per cycle. |
| `REQ-FUN-003` | FUNCTIONAL | MEDIUM | yes | Inspection shall report dimensional defects ≥0.1 mm. |
| `REQ-FUN-004` | FUNCTIONAL | MEDIUM | yes | Vision shall classify part orientation with ≥99% accuracy. |
| `REQ-INT-001` | INTERFACE | MEDIUM | yes | The cell shall expose an OPC UA server with all process variables. |
| `REQ-PER-001` | PERFORMANCE | MEDIUM | yes | Cell takt time shall not exceed 600 s per panel. |
| `REQ-SAF-001` | SAFETY | MEDIUM | yes | An e-stop must achieve a Cat-0 stop within 200 ms. |
| `REQ-SAF-002` | SAFETY | MEDIUM | yes | The light curtain breach shall trigger a Cat-1 stop. |
| `REQ-SEC-001` | SECURITY | MEDIUM | yes | Control zone shall achieve SL-T 2 per IEC 62443-3-3. |
| `REQ-SEC-002` | SECURITY | MEDIUM | yes | DMZ to control conduit shall enforce stateful firewall. |

## 3. Detailed requirements

### REQ-CON-001 — Footprint

- **Type:** CONSTRAINT
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-29148 §9.8- **Traces to:** 

> The cell shall fit within 8 m x 6 m footprint.

### REQ-ENV-001 — Operating environment

- **Type:** ENVIRONMENTAL
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-29148 §9.9- **Traces to:** 

> The cell shall operate at 18-30 °C and 30-70% RH.

### REQ-FUN-001 — Lay-up positional accuracy

- **Type:** FUNCTIONAL
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-29148 §9.5- **Traces to:** 

> The cell shall lay tape with positional accuracy within ±0.5 mm.

### REQ-FUN-002 — Robot cycle time

- **Type:** FUNCTIONAL
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-29148 §9.5- **Traces to:** 

> The robot shall load and unload parts within 30 s per cycle.

### REQ-FUN-003 — Inspection sensitivity

- **Type:** FUNCTIONAL
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** AS9100D §8- **Traces to:** 

> Inspection shall report dimensional defects ≥0.1 mm.

### REQ-FUN-004 — Vision orientation accuracy

- **Type:** FUNCTIONAL
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** - **Traces to:** 

> Vision shall classify part orientation with ≥99% accuracy.

### REQ-INT-001 — OPC UA northbound interface

- **Type:** INTERFACE
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-29148 §9.7; IEC-62264-2 §5- **Traces to:** 

> The cell shall expose an OPC UA server with all process variables.

### REQ-PER-001 — Takt time

- **Type:** PERFORMANCE
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-29148 §9.6- **Traces to:** 

> Cell takt time shall not exceed 600 s per panel.

### REQ-SAF-001 — Emergency stop response time

- **Type:** SAFETY
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** ISO-13849-1 §4; IEC-62061 §5- **Traces to:** 

> An e-stop must achieve a Cat-0 stop within 200 ms.

### REQ-SAF-002 — Light curtain stop

- **Type:** SAFETY
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** ISO-13849-1 §4- **Traces to:** 

> The light curtain breach shall trigger a Cat-1 stop.

### REQ-SEC-001 — Control zone target SL

- **Type:** SECURITY
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-62443-3-2 §4; IEC-62443-3-3 FR1..FR7- **Traces to:** 

> Control zone shall achieve SL-T 2 per IEC 62443-3-3.

### REQ-SEC-002 — DMZ conduit

- **Type:** SECURITY
- **Priority:** MEDIUM
- **Verifiable:** yes
- **Verification method:** (unspecified)
- **Rationale:** (none)
- **Standards:** IEC-62443-3-2 §4- **Traces to:** 

> DMZ to control conduit shall enforce stateful firewall.

