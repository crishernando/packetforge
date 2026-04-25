"""Tiny in-process plugin event server.

The real sidecar binds to a unix domain socket / TCP port; this module
keeps the surface intentionally small so it can be exercised in unit
tests without sockets. The CLI wires a real socket reader to
``PluginServer.handle_line``.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Optional

from packetforge_opencode.observability.metrics import MetricsBuffer, MetricSample
from packetforge_opencode.observability.plugin_protocol import (
    PluginEvent,
    PluginEventKind,
    parse_plugin_event,
)


class PluginServer:
    def __init__(
        self,
        *,
        on_event: Optional[Callable[[PluginEvent], None]] = None,
        metrics: Optional[MetricsBuffer] = None,
    ) -> None:
        self._on_event = on_event
        self._metrics = metrics or MetricsBuffer()
        self._events: list[PluginEvent] = []

    @property
    def metrics(self) -> MetricsBuffer:
        return self._metrics

    @property
    def events(self) -> list[PluginEvent]:
        return list(self._events)

    def handle_line(self, line: str) -> PluginEvent:
        event = parse_plugin_event(line)
        self._events.append(event)
        self._record_metric(event)
        if self._on_event:
            self._on_event(event)
        return event

    def handle_lines(self, lines: Iterable[str]) -> list[PluginEvent]:
        return [self.handle_line(l) for l in lines]

    # ----- internals ----------------------------------------------------

    def _record_metric(self, event: PluginEvent) -> None:
        if event.kind == PluginEventKind.REQUEST_END:
            duration = float(event.payload.get("duration_ms", 0.0))
            self._metrics.record(MetricSample(
                name="request.duration_ms",
                value=duration,
                agent=event.agent,
                tags={"kind": "request.end"},
            ))
            tokens_out = float(event.payload.get("tokens_out", 0.0))
            if tokens_out:
                self._metrics.record(MetricSample(
                    name="tokens.out",
                    value=tokens_out,
                    agent=event.agent,
                ))
        elif event.kind == PluginEventKind.TOOL_INVOKE:
            self._metrics.record(MetricSample(
                name="tool.invoked",
                value=1.0,
                agent=event.agent,
                tags={"tool": str(event.payload.get("tool", ""))},
            ))
        elif event.kind == PluginEventKind.TOKEN_DELTA:
            self._metrics.record(MetricSample(
                name="tokens.delta",
                value=float(event.payload.get("delta", 0.0)),
                agent=event.agent,
            ))
