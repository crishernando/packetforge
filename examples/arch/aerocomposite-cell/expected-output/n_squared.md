# N² interaction matrix

| from \\ to | LS-ATL | LS-CELL | LS-INSP | LS-MES-LINK | LS-NETWORK | LS-ROBOT | LS-SAFETY | LS-VISION | PHY-AREASCAN-01 | PHY-ATL-01 | PHY-LIGHTCURTAIN-01 | PHY-ROBOT-01 | PHY-SCAN-01 | DN-PLC-CONTROL | DN-PLC-SAFETY | SW-HMI | SW-OPCUA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `LS-ATL` | · |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| `LS-CELL` |  | · |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| `LS-INSP` |  |  | · |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| `LS-MES-LINK` |  |  |  | · |  |  |  |  |  |  |  |  |  |  |  |  |  |
| `LS-NETWORK` |  |  |  |  | · |  |  |  |  |  |  |  |  |  |  |  |  |
| `LS-ROBOT` |  |  |  |  |  | · |  |  |  |  |  |  |  |  |  |  |  |
| `LS-SAFETY` |  |  |  |  |  |  | · |  |  |  |  |  |  |  |  |  |  |
| `LS-VISION` |  |  |  | `IF-VISION-MES` |  |  |  | · |  |  |  |  |  | `IF-VISION-PLC` |  |  |  |
| `PHY-AREASCAN-01` |  |  |  |  |  |  |  |  | · |  |  |  |  |  | `IF-AREASCAN-SAFETYPLC` |  |  |
| `PHY-ATL-01` |  |  |  |  |  |  |  |  |  | · |  |  |  | `IF-ATL-PLC` |  |  |  |
| `PHY-LIGHTCURTAIN-01` |  |  |  |  |  |  |  |  |  |  | · |  |  |  | `IF-ESTOP-CHAIN`, `IF-LC-SAFETYPLC` |  |  |
| `PHY-ROBOT-01` |  |  |  |  |  |  |  |  |  | `IF-ROBOT-MECH` |  | · |  | `IF-ROBOT-PLC` |  |  |  |
| `PHY-SCAN-01` |  |  |  |  |  |  |  |  |  |  |  |  | · | `IF-SCAN-PLC` |  |  |  |
| `DN-PLC-CONTROL` |  |  |  |  |  |  |  |  |  | `IF-PLC-AIRSUPPLY` |  | `IF-PLC-POWER` |  | · | `IF-PLC-SAFETYPLC` |  | `IF-PLC-OPCUA` |
| `DN-PLC-SAFETY` |  |  |  |  |  |  |  |  |  |  |  |  |  |  | · |  |  |
| `SW-HMI` |  |  |  |  |  |  |  |  |  |  |  |  |  | `IF-HMI-PLC` |  | · |  |
| `SW-OPCUA` |  |  |  | `IF-OPCUA-MES` |  |  |  |  |  |  |  |  |  |  |  |  | · |
