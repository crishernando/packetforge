"""OpenCode plugin event protocol.

OpenCode emits structured events over a local socket / pipe. We model
the subset packetforge cares about: ``request.start``, ``request.end``,
``tool.invoke`` and ``token.delta``. The parser is forgiving — unknown
events are surfaced as ``PluginEventKind.UNKNOWN`` rather than dropped,
so the operator can debug them in the dashboard.

ADR-0035 (closed-loop observability).
"""

from __future__ import annotations

import dataclasses
import json
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class PluginEventKind(str, Enum):
    REQUEST_START = "request.start"
    REQUEST_END   = "request.end"
    TOOL_INVOKE   = "tool.invoke"
    TOKEN_DELTA   = "token.delta"
    UNKNOWN       = "unknown"


@dataclass
class PluginEvent:
    kind: PluginEventKind
    agent: str
    timestamp_ms: int
    payload: dict[str, Any] = field(default_factory=dict)
    raw: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind.value,
            "agent": self.agent,
            "timestamp_ms": self.timestamp_ms,
            "payload": dict(self.payload),
        }


def parse_plugin_event(line: str) -> PluginEvent:
    """Parse a single newline-delimited JSON event.

    Robust to unknown ``kind`` values and missing fields. Never raises;
    returns a ``PluginEventKind.UNKNOWN`` event for unparsable lines so
    the proxy/sidecar pipeline cannot be wedged by a single bad event.
    """

    raw = line.strip()
    if not raw:
        return PluginEvent(
            kind=PluginEventKind.UNKNOWN,
            agent="",
            timestamp_ms=int(time.time() * 1000),
            payload={"reason": "empty line"},
            raw=line,
        )
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        return PluginEvent(
            kind=PluginEventKind.UNKNOWN,
            agent="",
            timestamp_ms=int(time.time() * 1000),
            payload={"reason": f"json error: {exc}"},
            raw=line,
        )
    kind_raw = str(data.get("kind", "unknown"))
    try:
        kind = PluginEventKind(kind_raw)
    except ValueError:
        kind = PluginEventKind.UNKNOWN
    return PluginEvent(
        kind=kind,
        agent=str(data.get("agent", "")),
        timestamp_ms=int(data.get("timestamp_ms", time.time() * 1000)),
        payload=dict(data.get("payload", {})),
        raw=line,
    )
