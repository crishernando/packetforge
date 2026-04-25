"""Observability sidecar: plugin protocol, proxy modes, OTel bridge."""

from packetforge_opencode.observability.metrics import MetricsBuffer, MetricSample
from packetforge_opencode.observability.otel_bridge import OtelEvent, build_otel_event
from packetforge_opencode.observability.plugin_protocol import (
    PluginEvent,
    PluginEventKind,
    parse_plugin_event,
)
from packetforge_opencode.observability.proxy_modes import PROXY_MODES, ProxyMode

__all__ = [
    "MetricsBuffer",
    "MetricSample",
    "OtelEvent",
    "PROXY_MODES",
    "PluginEvent",
    "PluginEventKind",
    "ProxyMode",
    "build_otel_event",
    "parse_plugin_event",
]
