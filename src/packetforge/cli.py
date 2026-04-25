"""``packetforge`` CLI.

Subcommands:

* ``packetforge packet run <packet.yaml>`` — execute a packet via the mock
  adapter and print the result.
* ``packetforge gateway serve``            — run the gateway with uvicorn.
* ``packetforge mock serve``               — run the mock internal endpoint.
* ``packetforge docs serve``               — run ``mkdocs serve``.
* ``packetforge schemas export <dir>``     — export JSON Schemas + OpenAPI.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import click

from packetforge import __version__


@click.group(help="packetforge — TaskPackets + OpenAI-compatible gateway")
@click.version_option(__version__)
def main() -> None:
    pass


# ---- packet ---------------------------------------------------------------


@main.group()
def packet() -> None:
    """Operate on TaskPackets."""


@packet.command("run")
@click.argument("packet_file", type=click.Path(exists=True, dir_okay=False))
@click.option("--adapter", type=click.Choice(["mock", "gateway"]), default="mock")
@click.option("--gateway-url", default="http://localhost:8080/v1")
@click.option("--api-key", default=None)
@click.option("--model", default=None, help="Override packet model id")
@click.option("--text", default=None, help="Mock text response (only for --adapter mock)")
@click.option("--no-color", is_flag=True)
def run_packet(
    packet_file: str,
    adapter: str,
    gateway_url: str,
    api_key: str | None,
    model: str | None,
    text: str | None,
    no_color: bool,
) -> None:
    """Run a TaskPacket end-to-end and print the verdict."""
    from packetforge.execution.adapters.mock import MockAdapter
    from packetforge.execution.adapters.openai_compat import OpenAICompatAdapter
    from packetforge.execution.core import PacketExecutor
    from packetforge.packet.models import TaskPacket

    pkt = TaskPacket.from_file(packet_file)

    if adapter == "mock":
        seeded = text or _default_mock_text_for(pkt)
        adp = MockAdapter([seeded], model_id=model or pkt.id)
    else:
        adp = OpenAICompatAdapter(
            base_url=gateway_url,
            model_id=model or "gpt-5.4-mini",
            api_key=api_key,
        )

    executor = PacketExecutor(adp)
    res = asyncio.run(executor.run(pkt))

    out = {
        "packet_id": pkt.id,
        "accepted": res.accepted,
        "attempts": res.attempt_count,
        "total_usage": res.total_usage.model_dump(),
        "final_output": res.final_output,
        "last_validation": (
            None
            if not res.attempts
            else {
                "is_valid": res.attempts[-1].validation.is_valid,
                "errors": [e.__dict__ for e in res.attempts[-1].validation.errors],
            }
        ),
    }
    click.echo(json.dumps(out, indent=2, default=str))
    sys.exit(0 if res.accepted else 1)


def _default_mock_text_for(pkt) -> str:  # type: ignore[no-untyped-def]
    """Cheap heuristic: when the contract is JSON, produce the simplest
    schema-valid object we can; otherwise pad text to satisfy length checks."""
    fmt = pkt.output_contract.format
    if fmt == "json":
        # craft a minimal object containing required string fields if any.
        schema = pkt.output_contract.json_schema or {}
        sample: dict = {}
        props = schema.get("properties") or {}
        for name in schema.get("required", []):
            spec = props.get(name) or {}
            t = spec.get("type")
            if t == "string":
                sample[name] = "x" * max(spec.get("minLength", 1), 1)
            elif t == "integer" or t == "number":
                sample[name] = spec.get("minimum", 0)
            elif t == "boolean":
                sample[name] = True
            elif t == "array":
                sample[name] = []
            elif t == "object":
                sample[name] = {}
            else:
                sample[name] = "x"
        return json.dumps(sample)
    if fmt == "markdown":
        # Try to satisfy any length-min criterion in acceptance_criteria
        min_len = 200
        for c in pkt.acceptance_criteria.criteria:
            if c.kind == "length" and c.min_length:
                min_len = max(min_len, c.min_length)
        body = "# Section\n\nThis is filler content. " * 20
        return body[: max(min_len + 16, len(body))]
    return "OK\n"


# ---- gateway --------------------------------------------------------------


@main.group()
def gateway() -> None:
    """Run the OpenAI-compatible gateway."""


@gateway.command("serve")
@click.option("--host", default="0.0.0.0")
@click.option("--port", default=8080, type=int)
@click.option("--reload", is_flag=True)
def gateway_serve(host: str, port: int, reload: bool) -> None:
    """Start the gateway via uvicorn."""
    import uvicorn

    uvicorn.run(
        "packetforge.gateway.app:create_app",
        host=host,
        port=port,
        reload=reload,
        factory=True,
        log_level="info",
    )


# ---- mock -----------------------------------------------------------------


@main.group()
def mock() -> None:
    """Run the mock internal endpoint."""


@mock.command("serve")
@click.option("--host", default="0.0.0.0")
@click.option("--port", default=9090, type=int)
def mock_serve(host: str, port: int) -> None:
    """Start the mock internal endpoint."""
    import uvicorn

    uvicorn.run(
        "packetforge.mock_internal.server:create_mock_app",
        host=host,
        port=port,
        factory=True,
        log_level="info",
    )


# ---- docs -----------------------------------------------------------------


@main.group()
def docs() -> None:
    """MkDocs operations."""


@docs.command("serve")
@click.option("--port", default=8000, type=int)
def docs_serve(port: int) -> None:
    """Run ``mkdocs serve`` against the project docs."""
    import subprocess

    subprocess.check_call(["mkdocs", "serve", "-a", f"127.0.0.1:{port}"])


@docs.command("build")
@click.option("--strict", is_flag=True, default=True)
def docs_build(strict: bool) -> None:
    import subprocess

    args = ["mkdocs", "build"]
    if strict:
        args.append("--strict")
    subprocess.check_call(args)


# ---- schemas --------------------------------------------------------------


@main.group()
def schemas() -> None:
    """Schema export utilities."""


@schemas.command("export")
@click.argument("out_dir", type=click.Path(file_okay=False))
def schemas_export(out_dir: str) -> None:
    """Export TaskPacket JSON Schema and OpenAPI to ``out_dir``."""
    from packetforge.gateway.guards.schema_validation import chat_request_schema
    from packetforge.packet.models import TaskPacket

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "taskpacket.json").write_text(
        json.dumps(TaskPacket.model_json_schema(), indent=2), encoding="utf-8"
    )
    (out / "chat_completion_request.json").write_text(
        json.dumps(chat_request_schema(), indent=2), encoding="utf-8"
    )
    click.echo(f"wrote schemas to {out}")


# ---- modular docs subcommand --------------------------------------------
try:
    from packetforge_modular_docs.cli import docs_group as _docs_group
    main.add_command(_docs_group)
except Exception:  # noqa: BLE001
    # Optional: if the modular_docs package isn't installed, skip silently.
    pass

# ---- opencode subcommand -------------------------------------------------
try:
    from packetforge_opencode.cli import opencode_group as _opencode_group
    main.add_command(_opencode_group)
except Exception:  # noqa: BLE001
    pass


if __name__ == "__main__":
    main()
