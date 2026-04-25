"""Translate plugin events into OpenTelemetry-shaped span dicts.

We don't take a hard dependency on the OpenTelemetry SDK; instead we
emit dicts that match the OTLP/JSON ``Span`` shape closely enough for
downstream collectors to ingest. Keeping it dict-only also makes
testing trivial.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from packetforge_opencode.observability.plugin_protocol import (
    PluginEvent,
    PluginEventKind,
)


@dataclass
class OtelEvent:
    name: str
    timestamp_ns: int
    attributes: dict[str, Any]
    kind: str = "INTERNAL"

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "timestamp_ns": self.timestamp_ns,
            "attributes": dict(self.attributes),
            "kind": self.kind,
        }


_KIND_TO_OTEL = {
    PluginEventKind.REQUEST_START: ("opencode.request.start", "CLIENT"),
    PluginEventKind.REQUEST_END:   ("opencode.request.end",   "CLIENT"),
    PluginEventKind.TOOL_INVOKE:   ("opencode.tool.invoke",   "INTERNAL"),
    PluginEventKind.TOKEN_DELTA:   ("opencode.token.delta",   "INTERNAL"),
    PluginEventKind.UNKNOWN:       ("opencode.unknown",       "INTERNAL"),
}


def build_otel_event(event: PluginEvent) -> OtelEvent:
    """Convert a PluginEvent to an OtelEvent suitable for OTLP export."""

    name, kind = _KIND_TO_OTEL[event.kind]
    attrs = {
        "opencode.agent": event.agent,
        **{f"opencode.payload.{k}": v for k, v in event.payload.items()},
    }
    return OtelEvent(
        name=name,
        timestamp_ns=event.timestamp_ms * 1_000_000,
        attributes=attrs,
        kind=kind,
    )
