# Quickstart

Get a packet running and the gateway streaming in five minutes.

## 1. Install

```bash
git clone https://example.com/packetforge
cd packetforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
packetforge --help
```

## 2. Start the mock internal endpoint and the gateway

In two terminals:

```bash
# terminal 1 — mock GPT-5.4-mini upstream on :9090
packetforge mock serve

# terminal 2 — gateway on :8080, pointing at the mock
PACKETFORGE_INTERNAL_ENDPOINT=http://localhost:9090/infer packetforge gateway serve
```

## 3. Hit `/v1/chat/completions`

```bash
curl -s http://localhost:8080/v1/chat/completions \
    -H 'content-type: application/json' \
    -H 'authorization: Bearer sk-packetforge-dev' \
    -d '{
      "model": "gpt-5.4-mini",
      "messages": [{"role": "user", "content": "explain diff please"}]
    }' | jq .
```

You should get an OpenAI-shaped response with `choices[0].message.content`
beginning with `## Diff Summary`.

## 4. See an SSE stream

```bash
curl -N http://localhost:8080/v1/chat/completions \
    -H 'content-type: application/json' \
    -H 'authorization: Bearer sk-packetforge-dev' \
    -d '{
      "model": "gpt-5.4-mini",
      "stream": true,
      "messages": [{"role": "user", "content": "summarize this document"}]
    }'
```

You will see `data: {...}` SSE frames followed by `data: [DONE]`.

## 5. Run a TaskPacket end-to-end

```bash
python examples/02_run_packet.py
```

This loads a packet from `examples/packets/`, runs it through the execution
core with the `MockAdapter`, and prints the validated output.

## Where next

- [Local dev](local-dev.md) — VS Code Tasks, debug configs, `.http` files.
- [Packet authoring](packet-authoring.md) — write your own packet.
- [Custom provider](custom-provider.md) — implement a new adapter.
- [Auth](auth.md) — Bearer / OIDC / mTLS / Composite.
- [Observability](observability.md) — log fields, span/metric catalog.
