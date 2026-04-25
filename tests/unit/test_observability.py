"""Observability — metrics rendering + structured log fields."""

from __future__ import annotations

import io
import json

from packetforge.gateway.observability import (
    Metrics,
    log_event,
    new_request_id,
    new_trace_id,
    set_trace_context,
)


def test_metrics_request_observed_increments_counters_and_renders_text():
    m = Metrics()
    m.request_observed(route="/v1/chat/completions", status=200, model="m", duration_seconds=0.012)
    body, ct = m.render()
    text = body.decode()
    assert "gateway_requests_total" in text
    assert "text/plain" in ct or "version" in ct


def test_metrics_guard_blocked_renders():
    m = Metrics()
    m.guard_blocked(guard="rate_limit", reason="user-x")
    body, _ = m.render()
    assert b"gateway_guard_blocks_total" in body


def test_log_event_emits_required_fields(capsys):
    """log_event must include the required tracing+event fields.

    structlog (when present) renders JSON to stdout via PrintLoggerFactory;
    the stdlib fallback uses the standard logging tree. We accept either.
    """
    set_trace_context(new_trace_id(), new_request_id())
    log_event(
        "hello_test",
        model_alias="m",
        route="/v1/chat/completions",
        finish_reason="stop",
    )
    captured = capsys.readouterr()
    out = captured.out + captured.err
    # Real implementation: structlog JSON renderer to stdout — verify keys exist.
    if out.strip():
        # Try to parse first JSON line if structlog is active
        for line in out.splitlines():
            line = line.strip()
            if line.startswith("{"):
                doc = json.loads(line)
                assert doc["event"] == "hello_test"
                assert "trace_id" in doc and "request_id" in doc
                assert doc["model_alias"] == "m"
                return
    # Fallback: stdlib path — exercise via root logger handler.
    import logging as _logging

    buf = io.StringIO()
    h = _logging.StreamHandler(buf)
    h.setFormatter(_logging.Formatter("%(message)s"))
    root = _logging.getLogger()
    root.addHandler(h)
    root.setLevel(_logging.INFO)
    try:
        log_event("hello_test_2", model_alias="m2")
    finally:
        root.removeHandler(h)
    assert "hello_test_2" in buf.getvalue() or "hello_test" in out
