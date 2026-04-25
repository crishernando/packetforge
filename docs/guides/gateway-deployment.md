# Gateway deployment

The gateway is a stateless FastAPI app. Run it as one container per replica
behind any TLS-terminating proxy.

## Docker Compose (development)

```bash
docker compose up --build
```

Brings up:

- `mock_internal` on `:9090` (the canned upstream)
- `gateway` on `:8080`
- `docs` on `:8000` (mkdocs serve)

## Environment variables

All settings come from `GatewaySettings`, prefixed `PACKETFORGE_`:

| Variable                                | Default                            | Notes                              |
|-----------------------------------------|------------------------------------|------------------------------------|
| `PACKETFORGE_HOST`                      | `0.0.0.0`                          |                                    |
| `PACKETFORGE_PORT`                      | `8080`                             |                                    |
| `PACKETFORGE_INTERNAL_ENDPOINT`         | `http://localhost:9090/infer`      | upstream URL                       |
| `PACKETFORGE_INTERNAL_TIMEOUT_SECONDS`  | `60.0`                             |                                    |
| `PACKETFORGE_MODEL_ALIAS`               | `gpt-5.4-mini`                     | primary served alias               |
| `PACKETFORGE_MODEL_ALIASES_EXTRA`       | `["packetforge-mini"]`             | additional aliases                 |
| `PACKETFORGE_AUTH_REQUIRED`             | `false`                            |                                    |
| `PACKETFORGE_API_KEYS`                  | `["sk-packetforge-dev"]`           | JSON list                          |
| `PACKETFORGE_OIDC_ENABLED`              | `false`                            |                                    |
| `PACKETFORGE_OIDC_ISSUER`               | `""`                               |                                    |
| `PACKETFORGE_OIDC_AUDIENCE`             | `""`                               |                                    |
| `PACKETFORGE_OIDC_JWKS_PATH`            | `""`                               | path to JWKS JSON                  |
| `PACKETFORGE_MTLS_ENABLED`              | `false`                            |                                    |
| `PACKETFORGE_MTLS_CA_PATH`              | `""`                               |                                    |
| `PACKETFORGE_MTLS_ALLOWED_CNS`          | `[]`                               |                                    |
| `PACKETFORGE_RATE_LIMIT_REQUESTS_PER_MINUTE` | `60`                          |                                    |
| `PACKETFORGE_RATE_LIMIT_BURST`          | `10`                               |                                    |
| `PACKETFORGE_BREAKER_FAILURE_THRESHOLD` | `5`                                |                                    |
| `PACKETFORGE_BREAKER_COOLDOWN_SECONDS`  | `10.0`                             |                                    |
| `PACKETFORGE_REDACT_SECRETS`            | `true`                             |                                    |
| `PACKETFORGE_ENABLE_REQUEST_LOG`        | `true`                             |                                    |
| `PACKETFORGE_ENABLE_METRICS`            | `false`                            | exposes `/metrics`                 |
| `PACKETFORGE_CORS_ORIGINS`              | `["*"]`                            | JSON list                          |

## Observability profile

```bash
docker compose --profile observability up
```

Adds Prometheus, Tempo, OTel Collector, and Grafana. The default profile
omits these to keep `up --build` light. See [observability](observability.md).

## Production checklist

- Terminate TLS in front (reverse proxy or service mesh).
- Set `auth_required=true` and rotate `api_keys` via secret store reload.
- Set non-zero `rate_limit_requests_per_minute` and `rate_limit_burst`.
- Set `breaker_failure_threshold` and `breaker_cooldown_seconds` per your
  upstream's error pattern.
- Enable structured logs and ship them to your aggregator.
- Optionally enable Prometheus scrape on `/metrics`.

See [ADR-0009](../adrs/0009-fastapi-for-gateway.md) for the runtime choice.
