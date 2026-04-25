# Observability

packetforge emits structured logs, an optional Prometheus metrics endpoint,
and OpenTelemetry tracing via no-op-by-default hooks
(see [ADR-0016](../adrs/0016-otel-hooks.md)).

## Log fields reference

Every log line is a single JSON object with these top-level fields:

| Field              | Meaning                                                              |
|--------------------|----------------------------------------------------------------------|
| `event`            | `chat_request`, `chat_response`, `auth_denied`, `rate_limited`, …    |
| `level`            | `debug` / `info` / `warn` / `error`                                  |
| `timestamp`        | ISO-8601 with microseconds, UTC                                      |
| `ts`               | Float epoch seconds, for log-correlation joins                       |
| `trace_id`         | 32-hex W3C trace id                                                  |
| `span_id`          | 16-hex W3C span id                                                   |
| `request_id`       | Per-request id; equal to `x-request-id` if present                   |
| `user_id`          | Authenticated subject (Bearer key suffix, JWT `sub`, or mTLS CN)     |
| `model_alias`      | Resolved model alias                                                 |
| `route`            | `chat_completions` / `responses` / `models`                          |
| `finish_reason`    | `stop` / `tool_calls` / `length` / `error`                           |
| `usage`            | `{prompt_tokens, completion_tokens, total_tokens}`                   |
| `guard_decisions`  | List of guard outcomes: rate-limit, breaker, redaction               |
| `latency_ms`       | Total gateway-side latency                                           |
| `upstream_latency_ms` | Internal-endpoint latency only                                    |
| `status_code`      | Outbound HTTP status                                                 |

## Span / metric catalog

Spans:

- `gateway.chat` — `/v1/chat/completions` end-to-end
- `gateway.responses` — `/v1/responses` end-to-end
- `gateway.auth` — auth backend check
- `gateway.guards` — full guard chain
- `gateway.upstream` — internal-endpoint round trip

Metrics (when `enable_metrics=true`):

- `pf_gateway_requests_total{route,status_code}` (counter)
- `pf_gateway_latency_seconds{route,status_code}` (histogram)
- `pf_gateway_upstream_errors_total{route}` (counter)
- `pf_gateway_active_streams{route}` (gauge)
- `pf_breaker_state{state="open"|"closed"|"half_open"}` (gauge)

## Demo profile

`docker-compose.yml` includes an opt-in observability profile under
`docker/`:

```bash
docker compose --profile observability up
```

This brings up Prometheus, Tempo, OTel Collector, and Grafana with
pre-provisioned dashboards. Configurations live in `docker/prometheus/`,
`docker/tempo/`, `docker/otel/`, `docker/grafana/`.

The default profile (no flag) does **not** start observability — see
[ADR-0016](../adrs/0016-otel-hooks.md).
