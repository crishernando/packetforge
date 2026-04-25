# Schemas & OpenAPI

The wire-level contracts live under [`specs/`](https://example.com/packetforge/-/tree/main/specs):

| File                                       | What it defines                                                       |
|--------------------------------------------|------------------------------------------------------------------------|
| `specs/openapi/gateway.yaml`               | Gateway HTTP surface: `/v1/chat/completions`, `/v1/responses`, `/v1/models`, `/healthz`, error envelopes, security schemes. |
| `specs/schemas/taskpacket.json`            | The TaskPacket JSON Schema.                                            |
| `specs/schemas/chat_completion_request.json`  | Inbound chat-completions request shape (subset of OpenAI).         |
| `specs/schemas/chat_completion_response.json` | Outbound chat-completions response shape.                          |
| `specs/schemas/error_envelope.json`        | The unified `{ error: { type, message, ... } }` envelope.              |

## TaskPacket

A `TaskPacket` is a JSON object with these required fields:

- `id` — stable string id.
- `purpose` — single-sentence description of the unit of work.
- `decomposition_unit` — `section` / `subsection` / `paragraph` / `module`.
- `evidence_scope` — declared inputs / corpora / no-network constraints.
- `constraints` — list of strings (negative and positive constraints).
- `output_contract` — JSON Schema the produced output must satisfy.
- `acceptance_criteria` — list of evaluable statements.

Example:

```yaml
id: hello-001
purpose: Write a one-paragraph greeting that mentions packetforge.
decomposition_unit: paragraph
evidence_scope:
  inputs: []
constraints:
  - "single paragraph"
  - "must mention packetforge"
output_contract:
  type: object
  required: [greeting]
  properties:
    greeting: { type: string, minLength: 20, maxLength: 400 }
acceptance_criteria:
  - "greeting contains 'packetforge'"
```

## Chat completion request

The gateway accepts the OpenAI-compatible subset:

```json
{
  "model": "gpt-5.4-mini",
  "messages": [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "hello"}
  ],
  "stream": false,
  "temperature": 0.2,
  "response_format": {"type": "json_object"}
}
```

## Chat completion response

```json
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "created": 1777091802,
  "model": "gpt-5.4-mini",
  "choices": [
    {
      "index": 0,
      "message": {"role": "assistant", "content": "..."},
      "finish_reason": "stop"
    }
  ],
  "usage": {"prompt_tokens": 12, "completion_tokens": 24, "total_tokens": 36}
}
```

## Error envelope

Every non-2xx response uses the same envelope:

```json
{
  "error": {
    "type": "invalid_request",
    "message": "request schema validation failed",
    "param": null,
    "code": null,
    "details": []
  }
}
```

See [ADR-0007](../adrs/0007-openapi-3-1-truth.md) and
[trades/openapi-vs-jsonschema-vs-grpc](../trades/openapi-vs-jsonschema-vs-grpc.md).
