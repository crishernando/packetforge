# Packet authoring

A `TaskPacket` is a declarative unit of work with a stable id, a purpose, an
output contract, and acceptance criteria. This guide walks through writing
one, running it, and inspecting its output.

## 1. Sketch the YAML

Create `examples/packets/hello.yaml`:

```yaml
id: hello-001
purpose: Generate a one-paragraph greeting that mentions packetforge.
decomposition_unit: section
evidence_scope:
  inputs:
    - "no external evidence required"
constraints:
  - "must be exactly one paragraph"
  - "must mention packetforge"
output_contract:
  type: object
  required: [greeting]
  properties:
    greeting:
      type: string
      minLength: 20
      maxLength: 400
acceptance_criteria:
  - "greeting contains the substring 'packetforge'"
  - "greeting is a single paragraph"
```

## 2. Validate it

```python
from packetforge.packet.models import TaskPacket
import yaml

raw = yaml.safe_load(open("examples/packets/hello.yaml"))
packet = TaskPacket.model_validate(raw)
print(packet.id, packet.purpose)
```

Pydantic enforces the schema at construction time.

## 3. Run it through the execution core

```python
from packetforge.execution.core import ExecutionCore
from packetforge.execution.adapters.mock import MockAdapter

core = ExecutionCore(adapter=MockAdapter())
result = core.run(packet)

print("ok:", result.accepted)
print("output:", result.output)
print("usage:", result.usage)
```

The `MockAdapter` is deterministic, so this run is reproducible.

## 4. Inspect outputs

The result envelope contains:

- `accepted` — boolean from validators+evaluators
- `output` — the validated JSON object
- `finish_reason` — provider-style finish reason
- `usage` — token counts
- `failures` — per-validator failure list (empty on success)

## 5. Drive it from the CLI

```bash
packetforge packet run examples/packets/hello.yaml
```

This prints a single JSON envelope to stdout — perfect for piping into
`jq`, redirecting to a file, or feeding back into the `mkdocs_writer`
publisher.

See [`examples/01_packet_authoring.py`](../examples/index.md) for a fully
programmatic construction flow.
