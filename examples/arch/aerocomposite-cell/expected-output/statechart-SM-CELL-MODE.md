# State machine `SM-CELL-MODE`

Cell operating mode (PackML-style)

```mermaid
stateDiagram-v2
  [*] --> IDLE
  IDLE --> STARTING: START
  STARTING --> RUNNING: STARTED
  RUNNING --> HOLDING: HOLD
  HOLDING --> RUNNING: UNHOLD
  RUNNING --> STOPPING: STOP
  STOPPING --> STOPPED: STOPPED
  RUNNING --> ABORTED: ABORT [estop]
```
