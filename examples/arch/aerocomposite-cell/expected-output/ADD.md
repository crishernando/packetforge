# Architecture Definition Document

_This document is human-authored at the top, but the viewpoint index below is regenerated from the DEM. Do not hand-edit between the DEM:BEGIN/END markers — your changes will be overwritten._

<!-- DEM:BEGIN viewpoint-index -->
## Phase 2 viewpoint index

This thin governance document declares the viewpoints used in this architecture
description (ISO/IEC/IEEE 42010:2022 §5.6). The corresponding views are derived
from the Domain Engineering Model (DEM) and live under `./views/`.

DEM totals: **113** elements across **20** kinds.

| Viewpoint | Stakeholders | Standards | View |
| --- | --- | --- | --- |
| `operational` — Operational | Operations, Production engineering, Plant management | IEC-62264-1 §5; IEC-62264-3 §6 | [operational](./views/operational.md) |
| `functional` — Functional | Systems engineering, Process engineering | INCOSE-SE-HBv4 Ch. 4; IEC-61512-1 §5 | [functional](./views/functional.md) |
| `structural` — Structural | Systems engineering, Mechanical engineering, Electrical engineering | INCOSE-SE-HBv4 Ch. 4; ISO-IEC-IEEE-42010-2022 §5.6 | [structural](./views/structural.md) |
| `behavioral` — Behavioral | Controls engineering, Operations | IEC-61512-1 §5.4 | [behavioral](./views/behavioral.md) |
| `physical` — Physical | Mechanical engineering, Electrical engineering, Field service | RAMI-4.0 Asset layer | [physical](./views/physical.md) |
| `information` — Information | MES integration, Data engineering, IT/OT | IEC-62264-2 §5; IEC-63278 §7 | [information](./views/information.md) |
| `network_security` — Network / Security | IT/OT security, Controls engineering | IEC-62443-3-2 §4; IEC-62443-3-3 FR1..FR7 | [network_security](./views/network_security.md) |
| `safety` — Safety | Safety engineering, Operations, Compliance | IEC-61508-2 §7; IEC-62061 §5; ISO-13849-1 §4; IEC-60812 §5 | [safety](./views/safety.md) |
| `verification` — Verification | Quality assurance, Test engineering, Customer acceptance | IEEE-829 all; INCOSE-SE-HBv4 Ch. 5 | [verification](./views/verification.md) |
| `implementation` — Implementation | Software engineering, Configuration management, DevOps | IEC-61131-3 all; MIL-HDBK-2549 all | [implementation](./views/implementation.md) |

### Element kind census

| Kind | Count |
| --- | --- |
| `Hazard` | 3 |
| `SoftwareComponent` | 3 |
| `NetworkZone` | 4 |
| `InterfaceControlDocument` | 15 |
| `Interface` | 15 |
| `Signal` | 5 |
| `CommunicationProtocol` | 2 |
| `DeploymentNode` | 2 |
| `Stakeholder` | 3 |
| `RiskControl` | 3 |
| `Requirement` | 12 |
| `AcceptanceCriteria` | 4 |
| `VerificationEvent` | 8 |
| `NetworkBoundaryControl` | 3 |
| `SafetyFunction` | 6 |
| `ConfigurationItem` | 2 |
| `PhysicalElement` | 5 |
| `LogicalSubsystem` | 8 |
| `TestCase` | 8 |
| `StateMachineModel` | 2 |

<!-- DEM:END viewpoint-index -->
