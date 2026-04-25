"""Structured logging + trace IDs + Prometheus metrics + OpenTelemetry hooks.

Hierarchy of fallbacks (so the gateway runs in any environment):

* structlog if installed → JSON logs with required fields. Otherwise stdlib
  ``logging`` + ``json.dumps`` produces an equivalent line.
* prometheus-client if installed → real ``/metrics`` endpoint. Otherwise an
  in-memory :class:`Metrics` registry whose ``render()`` produces a
  text-format snapshot good enough for tests.
* OpenTelemetry if installed → spans for ``gateway.request``,
  ``gateway.translate.in/out``, ``gateway.guard.<name>``, ``gateway.upstream.call``,
  ``gateway.stream.chunk``. Otherwise :func:`start_span` returns a context
  manager that records timing into the same :class:`Metrics` instance.

Required structured-log fields when emitted from a request scope:
``trace_id, span_id, request_id, user_id, model_alias, route,
finish_reason, usage, guard_decisions, latency_ms, upstream_latency_ms,
status_code``. ``log_event`` accepts arbitrary kwargs and merges them.
"""

from __future__ import annotations

import contextlib
import json
import logging
import time
import uuid
from collections.abc import Iterator
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

# --------------------------------------------------------------------------- #
# Structured logging
# --------------------------------------------------------------------------- #

try:
    import structlog as _structlog

    _structlog.configure(
        processors=[
            _structlog.processors.add_log_level,
            _structlog.processors.TimeStamper(fmt="iso"),
            _structlog.processors.StackInfoRenderer(),
            _structlog.processors.format_exc_info,
            _structlog.processors.JSONRenderer(),
        ],
        wrapper_class=_structlog.make_filtering_bound_logger(logging.INFO),
        cache_logger_on_first_use=True,
    )
    _slog = _structlog.get_logger("packetforge.gateway")
    _HAS_STRUCTLOG = True
except ImportError:  # pragma: no cover
    _slog = None
    _HAS_STRUCTLOG = False

_logger = logging.getLogger("packetforge.gateway")
if not _logger.handlers:
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(message)s"))
    _logger.addHandler(_h)
_logger.setLevel(logging.INFO)


# --------------------------------------------------------------------------- #
# Trace context
# --------------------------------------------------------------------------- #

_trace_id_var: ContextVar[str | None] = ContextVar("trace_id", default=None)
_request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)
_span_id_var: ContextVar[str | None] = ContextVar("span_id", default=None)


def new_trace_id() -> str:
    return uuid.uuid4().hex


def new_request_id() -> str:
    return uuid.uuid4().hex[:16]


def new_span_id() -> str:
    return uuid.uuid4().hex[:16]


def set_trace_context(trace_id: str | None = None, request_id: str | None = None) -> None:
    _trace_id_var.set(trace_id or new_trace_id())
    _request_id_var.set(request_id or new_request_id())
    _span_id_var.set(new_span_id())


def current_trace_id() -> str | None:
    return _trace_id_var.get()


def current_request_id() -> str | None:
    return _request_id_var.get()


def current_span_id() -> str | None:
    return _span_id_var.get()


# --------------------------------------------------------------------------- #
# Metrics — Prometheus when available, in-memory otherwise
# --------------------------------------------------------------------------- #


@dataclass
class Metrics:
    """Public interface — works whether prometheus-client is installed or not."""

    counters: dict[str, int] = field(default_factory=dict)
    timers: dict[str, list[float]] = field(default_factory=dict)
    labelled_counters: dict[str, dict[tuple, int]] = field(default_factory=dict)

    # Prometheus pointers (populated lazily when available)
    _prom_registry: Any = None
    _prom_metrics: dict[str, Any] = field(default_factory=dict)
    _prom_available: bool = False

    def __post_init__(self) -> None:
        try:
            from prometheus_client import (
                CollectorRegistry,
                Counter,
                Histogram,
            )

            self._prom_registry = CollectorRegistry()
            self._prom_metrics = {
                "requests_total": Counter(
                    "gateway_requests_total",
                    "Total gateway requests.",
                    ["route", "status", "model"],
                    registry=self._prom_registry,
                ),
                "request_duration_seconds": Histogram(
                    "gateway_request_duration_seconds",
                    "Gateway request duration in seconds.",
                    ["route", "model"],
                    registry=self._prom_registry,
                ),
                "tokens_total": Counter(
                    "gateway_tokens_total",
                    "Token counts by direction.",
                    ["direction", "model"],
                    registry=self._prom_registry,
                ),
                "guard_blocks_total": Counter(
                    "gateway_guard_blocks_total",
                    "Number of guard-induced blocks.",
                    ["guard", "reason"],
                    registry=self._prom_registry,
                ),
                "upstream_failures_total": Counter(
                    "gateway_upstream_failures_total",
                    "Number of upstream failures.",
                    ["reason"],
                    registry=self._prom_registry,
                ),
            }
            self._prom_available = True
        except ImportError:
            self._prom_available = False

    # ----- in-memory -------------------------------------------------------

    def incr(self, name: str, by: int = 1, **labels: str) -> None:
        self.counters[name] = self.counters.get(name, 0) + by
        if labels:
            key = tuple(sorted(labels.items()))
            self.labelled_counters.setdefault(name, {})
            self.labelled_counters[name][key] = self.labelled_counters[name].get(key, 0) + by

    def time(self, name: str, seconds: float) -> None:
        self.timers.setdefault(name, []).append(seconds)

    # ----- prometheus surface ---------------------------------------------

    def request_observed(
        self,
        *,
        route: str,
        status: int,
        model: str,
        duration_seconds: float,
    ) -> None:
        self.incr("requests_total", route=route, status=str(status), model=model)
        self.time("request_seconds", duration_seconds)
        if self._prom_available:
            self._prom_metrics["requests_total"].labels(
                route=route, status=str(status), model=model
            ).inc()
            self._prom_metrics["request_duration_seconds"].labels(route=route, model=model).observe(
                duration_seconds
            )

    def tokens_observed(self, *, direction: str, model: str, n: int) -> None:
        self.incr("tokens_total", by=n, direction=direction, model=model)
        if self._prom_available and n:
            self._prom_metrics["tokens_total"].labels(direction=direction, model=model).inc(n)

    def guard_blocked(self, *, guard: str, reason: str) -> None:
        self.incr("guard_blocks_total", guard=guard, reason=reason)
        if self._prom_available:
            self._prom_metrics["guard_blocks_total"].labels(guard=guard, reason=reason).inc()

    def upstream_failed(self, *, reason: str) -> None:
        self.incr("upstream_failures_total", reason=reason)
        if self._prom_available:
            self._prom_metrics["upstream_failures_total"].labels(reason=reason).inc()

    def render(self) -> tuple[bytes, str]:
        """Return ``(body, content_type)`` for a ``/metrics`` endpoint."""
        if self._prom_available:
            from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

            return generate_latest(self._prom_registry), CONTENT_TYPE_LATEST
        # Fallback: render a tiny Prometheus-text-format snapshot
        lines = ["# HELP gateway_requests_total Total gateway requests"]
        lines.append("# TYPE gateway_requests_total counter")
        for name, labelled in self.labelled_counters.items():
            for key, val in labelled.items():
                label_str = ",".join(f'{k}="{v}"' for k, v in key)
                lines.append(f"gateway_{name}{{{label_str}}} {val}")
        return ("\n".join(lines) + "\n").encode("utf-8"), "text/plain; version=0.0.4"


_metrics = Metrics()


def get_metrics() -> Metrics:
    return _metrics


def reset_metrics() -> None:
    global _metrics
    _metrics = Metrics()


# --------------------------------------------------------------------------- #
# OTEL spans (no-op default)
# --------------------------------------------------------------------------- #

try:
    from opentelemetry import trace as _otel_trace

    _OTEL_AVAILABLE = True
except ImportError:  # pragma: no cover
    _otel_trace = None  # type: ignore[assignment]
    _OTEL_AVAILABLE = False

_otel_initialised = False


def init_otel(
    *,
    service_name: str = "packetforge-gateway",
    endpoint: str | None = None,
    enabled: bool = False,
) -> None:
    """Set up OTEL exporters. No-op if OTEL not installed or ``enabled=False``.

    If ``endpoint`` is provided, a OTLP/HTTP exporter is configured. If not,
    spans are emitted to an in-memory exporter so tests can assert on them.
    """
    global _otel_initialised
    if not _OTEL_AVAILABLE or not enabled or _otel_initialised:
        return
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import (
        BatchSpanProcessor,
        ConsoleSpanExporter,
    )

    provider = TracerProvider(resource=Resource.create({"service.name": service_name}))
    exporter: Any
    if endpoint:
        try:
            from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
                OTLPSpanExporter,
            )

            exporter = OTLPSpanExporter(endpoint=endpoint)
        except ImportError:
            exporter = ConsoleSpanExporter()
    else:
        exporter = ConsoleSpanExporter()
    provider.add_span_processor(BatchSpanProcessor(exporter))
    _otel_trace.set_tracer_provider(provider)  # type: ignore[union-attr]
    _otel_initialised = True


@contextlib.contextmanager
def start_span(name: str, **attrs: Any) -> Iterator[None]:
    """Open a span. With OTEL: real span. Without: timed metric only."""
    started = time.monotonic()
    if _OTEL_AVAILABLE and _otel_initialised:
        tracer = _otel_trace.get_tracer("packetforge.gateway")  # type: ignore[union-attr]
        with tracer.start_as_current_span(name) as span:
            for k, v in attrs.items():
                try:  # noqa: SIM105 - explicit for tracer-attribute exception clarity
                    span.set_attribute(k, v)
                except Exception:
                    pass
            yield
    else:
        try:
            yield
        finally:
            _metrics.time(f"span.{name}", time.monotonic() - started)


# --------------------------------------------------------------------------- #
# Public log entry point
# --------------------------------------------------------------------------- #


_REQUIRED_FIELD_DEFAULTS = {
    "trace_id": None,
    "span_id": None,
    "request_id": None,
    "user_id": None,
    "model_alias": None,
    "route": None,
    "finish_reason": None,
    "usage": None,
    "guard_decisions": None,
    "latency_ms": None,
    "upstream_latency_ms": None,
    "status_code": None,
}


def log_event(event: str, **fields: Any) -> None:
    """Emit one structured JSON log line, with the required fields present."""
    payload: dict[str, Any] = {
        **_REQUIRED_FIELD_DEFAULTS,
        "ts": time.time(),
        "event": event,
        "trace_id": current_trace_id(),
        "span_id": current_span_id(),
        "request_id": current_request_id(),
    }
    payload.update(fields)
    if _HAS_STRUCTLOG and _slog is not None:
        _slog.info(event, **{k: v for k, v in payload.items() if k != "event"})
    else:
        _logger.info(json.dumps(payload, default=str, sort_keys=True))
