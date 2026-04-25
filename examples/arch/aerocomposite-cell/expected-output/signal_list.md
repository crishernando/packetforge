# Signal list / UNS tag register

| Signal | Type | Unit | Range | Deadband | UNS path |
| --- | --- | --- | --- | --- | --- |
| `SIG-ATL-TEMP` | AI | degC | 0.0–120.0 | 0.5 | `cell/atl/temperature` |
| `SIG-CYCLE-OK` | OPCUA_NODE | bool |  | None | `cell/cycle/ok` |
| `SIG-ESTOP` | DI | bool |  | None | `cell/safety/estop` |
| `SIG-LC-BREACH` | DI | bool |  | None | `cell/safety/light_curtain` |
| `SIG-ROBOT-AXIS-1` | PROFINET_TAG | deg | -180.0–180.0 | 0.1 | `cell/robot/axis1` |
