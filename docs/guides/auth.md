# Authentication

The gateway ships four auth backends, all selectable from `GatewaySettings`:

| Backend     | When to use                                                              |
|-------------|--------------------------------------------------------------------------|
| Bearer      | Default. Static API keys in `api_keys`. Rotate via env reload.           |
| HMAC        | Deterministic signed-body verification, useful for service-to-service.    |
| OIDC        | Verify RS256 JWTs against a JWKS document; check `iss` and `aud`.         |
| mTLS        | Pin allowed CNs from a self-signed CA; great for internal-only paths.     |
| Composite   | Any of the above pass = allow; useful during migration.                   |

## Bearer

```bash
export PACKETFORGE_API_KEYS='["sk-prod-aaaa","sk-prod-bbbb"]'
export PACKETFORGE_AUTH_REQUIRED=true
packetforge gateway serve
```

Then:

```bash
curl -H 'authorization: Bearer sk-prod-aaaa' http://localhost:8080/v1/models
```

## OIDC

```bash
export PACKETFORGE_OIDC_ENABLED=true
export PACKETFORGE_OIDC_ISSUER='https://issuer.test/'
export PACKETFORGE_OIDC_AUDIENCE='packetforge'
export PACKETFORGE_OIDC_JWKS_PATH='/etc/packetforge/jwks.json'
```

The verifier checks `iss`, `aud`, `exp`, and the `kid`-selected key.

## mTLS

```bash
export PACKETFORGE_MTLS_ENABLED=true
export PACKETFORGE_MTLS_CA_PATH='/etc/packetforge/ca.pem'
export PACKETFORGE_MTLS_ALLOWED_CNS='["client-1","client-2"]'
```

Client certificates are presented either via a sidecar that injects
`x-client-cert` (the test fixture) or directly via the TLS handshake when
running behind a TLS-terminating proxy that sets the same header.

## Composite

Set any combination of `auth_required`, `oidc_enabled`, `mtls_enabled` plus
non-empty `api_keys`. The composite backend short-circuits on the first
pass.

## Decision matrix

| Property                          | Bearer | HMAC | OIDC | mTLS | Composite |
|-----------------------------------|:------:|:----:|:----:|:----:|:---------:|
| Stateless on the gateway          |   ✓    |  ✓   |  ✓   |  ✓   |     ✓     |
| Rotation without restart          |   △    |  △   |  ✓   |  △   |     ✓     |
| Strong identity binding           |   ✗    |  △   |  ✓   |  ✓   |     ✓     |
| Browser-friendly                  |   ✓    |  ✗   |  ✓   |  ✗   |     ✓     |
| Service-to-service idiomatic      |   ✓    |  ✓   |  △   |  ✓   |     ✓     |
| Setup cost                        |  low   | low  | med  | high |   med     |

See [ADR-0013](../adrs/0013-composite-auth.md) and
[trades/auth-strategy](../trades/auth-strategy.md).
