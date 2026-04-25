# Examples

Runnable examples under [`examples/`](https://example.com/packetforge/-/tree/main/examples).

| File                                       | What it shows                                                                |
|--------------------------------------------|------------------------------------------------------------------------------|
| `examples/01_packet_authoring.py`          | Programmatically build a `TaskPacket`, validate it, dump as YAML.            |
| `examples/02_run_packet.py`                | Load a packet YAML, run it through the execution core with `MockAdapter`.    |
| `examples/03_compile_outline.py`           | Compile a 3-section outline into packets, dump them as YAML.                 |
| `examples/04_custom_provider.py`           | Implement a custom `ExecutionAdapter` and run a packet through it.           |
| `examples/05_opencode_config.json`         | Real `opencode.json` snippet with both adapter paths side by side.           |
| `examples/06_gateway_requests.http`        | REST Client snippets for chat completions, streaming + non-streaming.        |
| `examples/07_skill_invocation.http`        | Header- and body-bound skill examples.                                       |
| `examples/08_responses_streaming.py`       | Drive `/v1/responses` with `stream=true` and reassemble `output_text`.       |

## Run them

```bash
for f in examples/0*.py; do python "$f"; done
```

The `.http` files open in VS Code with the **REST Client** extension.
