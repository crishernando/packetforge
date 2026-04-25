# State machine `SM-ATL-PHASE`

ATL ISA-88 phase state machine

```mermaid
stateDiagram-v2
  [*] --> IDLE
  IDLE --> RUN: START
  RUN --> COMPLETE: DONE
  RUN --> HOLD: HOLD
  HOLD --> RUN: RESUME
  RUN --> ABORT: ABORT
```
