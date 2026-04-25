# Hazard log

## Hazards

| ID | Severity | Frequency | Exposure | Avoidance | Initial | Residual |
| --- | --- | --- | --- | --- | --- | --- |
| `HAZ-CRUSH` | S2 | F2 | E2 | A1 | High | Low |
| `HAZ-LASER` | S2 | F1 | E1 | A1 | Med | Low |
| `HAZ-PINCH` | S1 | F2 | E2 | A2 | Low | VeryLow |

## Risk controls

| ID | Hazard | Type | Description |
| --- | --- | --- | --- |
| `RC-AREA-SCANNER` | `HAZ-CRUSH` | GUARD | Area scanner around cell perimeter |
| `RC-LASER-ENCLOSURE` | `HAZ-LASER` | DESIGN | Class-1 enclosure for laser scanner |
| `RC-LIGHT-CURTAIN` | `HAZ-CRUSH` | GUARD | Light curtain Type-4 in front of robot envelope |

## Safety functions

| ID | Required SIL | Achieved SIL | Required PL | Achieved PL |
| --- | --- | --- | --- | --- |
| `SF-AREASCAN-SLOW` | SIL1 | SIL1 | c | c |
| `SF-ESTOP` | SIL2 | SIL2 | d | d |
| `SF-LASER-INTERLOCK` | SIL1 | SIL1 | c | c |
| `SF-LC-STOP` | SIL2 | SIL2 | d | d |
| `SF-OVERSPEED` | SIL2 | SIL2 | d | d |
| `SF-TOOL-PINCH` | SIL1 | SIL1 | c | c |
