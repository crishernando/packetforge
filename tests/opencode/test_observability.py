"""Tests for the observability sidecar."""

from __future__ import annotations

import json

from packetforge_opencode.observability import (
    PROXY_MODES,
    PluginEventKind,
    build_otel_event,
    parse_plugin_event,
)
from packetforge_opencode.observability.metrics import MetricsBuffer, MetricSample
from packetforge_opencode.observability.plugin_server import PluginServer
from packetforge_opencode.observability.proxy_modes import get_proxy_mode


def _line(kind, agent="build", **payload):
    return json.dumps({
        "kind": kind, "agent": agent, "timestamp_ms": 1000, "payload": payload,
    })


def test_parse_known_kind():
    e = parse_plugin_event(_line("request.start"))
    assert e.kind == PluginEventKind.REQUEST_START
    assert e.agent == "build"


def test_parse_unknown_kind():
    e = parse_plugin_event(_line("foobar"))
    assert e.kind == PluginEventKind.UNKNOWN


def test_parse_garbage_does_not_raise():
    e = parse_plugin_event("not json {")
    assert e.kind == PluginEventKind.UNKNOWN
    assert "json error" in e.payload["reason"]


def test_parse_empty_line():
    e = parse_plugin_event("")
    assert e.kind == PluginEventKind.UNKNOWN


def test_otel_bridge_request_start():
    e = parse_plugin_event(_line("request.start", model="m"))
    o = build_otel_event(e)
    assert o.name == "opencode.request.start"
    assert o.kind == "CLIENT"
    assert o.attributes["opencode.agent"] == "build"
    assert o.attributes["opencode.payload.model"] == "m"


def test_otel_bridge_unknown():
    e = parse_plugin_event("not json")
    o = build_otel_event(e)
    assert o.name == "opencode.unknown"


def test_metrics_buffer_aggregates():
    buf = MetricsBuffer()
    buf.record(MetricSample(name="x", value=1.0))
    buf.record(MetricSample(name="x", value=3.0))
    agg = buf.aggregate("x")
    assert agg["count"] == 2
    assert agg["sum"] == 4.0
    assert agg["avg"] == 2.0


def test_metrics_buffer_unknown_name_safe():
    buf = MetricsBuffer()
    agg = buf.aggregate("nope")
    assert agg["count"] == 0


def test_metrics_buffer_max_samples_bounds():
    buf = MetricsBuffer(max_samples=5)
    for i in range(20):
        buf.record(MetricSample(name="x", value=float(i)))
    assert len(buf) == 5


def test_plugin_server_records_request_end():
    srv = PluginServer()
    srv.handle_line(_line("request.end", duration_ms=120, tokens_out=42))
    agg = srv.metrics.aggregate("request.duration_ms")
    assert agg["sum"] == 120.0
    assert srv.metrics.aggregate("tokens.out")["sum"] == 42.0


def test_plugin_server_records_tool_invoke():
    srv = PluginServer()
    srv.handle_line(_line("tool.invoke", tool="read"))
    assert srv.metrics.aggregate("tool.invoked")["sum"] == 1.0


def test_plugin_server_callback_fires():
    seen = []
    srv = PluginServer(on_event=seen.append)
    srv.handle_line(_line("request.start"))
    assert len(seen) == 1


def test_plugin_server_handle_lines_returns_all():
    srv = PluginServer()
    out = srv.handle_lines([_line("request.start"), _line("request.end", duration_ms=10)])
    assert len(out) == 2
    assert out[0].kind == PluginEventKind.REQUEST_START


def test_proxy_modes_present():
    for name in ("direct", "portkey", "helicone", "langfuse", "dash0"):
        assert name in PROXY_MODES


def test_get_proxy_mode_unknown_raises():
    import pytest
    with pytest.raises(KeyError):
        get_proxy_mode("nope")


def test_proxy_mode_to_dict_round_trip():
    pm = get_proxy_mode("portkey")
    d = pm.to_dict()
    assert d["name"] == "portkey"
    assert d["api_key_env"] == "PORTKEY_API_KEY"
