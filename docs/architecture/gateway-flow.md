# Gateway flow

The gateway is a thin FastAPI app that fans out from one auth + guard pipeline
to two endpoint surfaces.

## `POST /v1/chat/completions`

```mermaid
sequenceDiagram
    participant C as Client (OpenCode / openai-py / curl)
    participant GW as Gateway
    participant AB as Auth backend (Bearer / OIDC / mTLS / Composite)
    participant G as Guards (rate-limit, breaker, redaction, schema)
    participant T as Translation
    participant U as Internal upstream (mock_internal :9090)
    participant S as SSE encoder

    C->>GW: POST /v1/chat/completions
    GW->>AB: authenticate(headers, body)
    AB-->>GW: ok / 401
    GW->>G: schema.validate(body)
    GW->>G: rate_limit.acquire(user_id)
    GW->>G: breaker.allow()
    GW->>G: redactor.redact(prompt_blocks)
    GW->>T: openai_to_internal(body)
    T-->>GW: { prompt_blocks, tools, stop_signal }
    GW->>U: POST /infer
    U-->>GW: { completion, tool_invocations, stop_signal, token_counts }
    GW->>T: internal_to_openai(reply)
    alt non-streaming
        T-->>GW: chat.completion JSON
        GW-->>C: 200 application/json
    else streaming (stream=true)
        T-->>S: chunk stream
        S-->>C: text/event-stream (SSE) data: {...}
    end
```

## `POST /v1/responses`

```mermaid
sequenceDiagram
    participant C as Client
    participant GW as Gateway
    participant AB as Auth backend
    participant G as Guards
    participant T as Responses translation
    participant U as Internal upstream
    participant S as SSE encoder

    C->>GW: POST /v1/responses (input: string | list, instructions?)
    GW->>AB: authenticate
    GW->>G: same guard chain as /v1/chat/completions
    GW->>T: openai_responses_to_internal(body)
    T-->>GW: internal envelope
    GW->>U: POST /infer
    U-->>GW: internal reply
    alt non-streaming
        GW->>T: internal_to_openai_responses
        T-->>GW: { id, status, output, output_text, usage }
        GW-->>C: 200 application/json
    else streaming
        GW->>T: internal_stream_to_responses_events
        T-->>S: response.created → output_text.delta* → completed
        S-->>C: text/event-stream
    end
```

## Why the same guard chain runs twice

Auth, redaction, rate-limit, and observability are *not* response-shape
specific. They run on the raw request before either translation. Only the
translation step branches by endpoint. This keeps the
`/v1/chat/completions` and `/v1/responses` semantics in lock-step — see
[ADR-0014](../adrs/0014-dual-endpoints-skills.md) and
[trades/chat-vs-responses](../trades/chat-vs-responses.md).
