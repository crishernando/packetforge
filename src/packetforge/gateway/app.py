"""FastAPI app factory."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from packetforge.gateway.config import GatewaySettings
from packetforge.gateway.guards.auth import build_auth_backend
from packetforge.gateway.guards.circuit_breaker import CircuitBreaker
from packetforge.gateway.guards.rate_limit import TokenBucketRateLimiter
from packetforge.gateway.guards.redaction import Redactor
from packetforge.gateway.guards.schema_validation import SchemaValidator
from packetforge.gateway.observability import (
    get_metrics,
    log_event,
    new_request_id,
    new_trace_id,
    set_trace_context,
)
from packetforge.gateway.routes import chat as chat_routes
from packetforge.gateway.routes import health as health_routes
from packetforge.gateway.routes import models as models_routes
from packetforge.gateway.routes import responses as responses_routes

try:  # opencode meta is optional; keep gateway functional without the package.
    from packetforge.gateway.routes import opencode_meta as opencode_meta_routes
except Exception:  # pragma: no cover
    opencode_meta_routes = None  # type: ignore[assignment]
from packetforge.skills import SkillRegistry


def build_app(
    settings: GatewaySettings | None = None,
    *,
    http_client: httpx.AsyncClient | None = None,
) -> FastAPI:
    """Build a fully wired :class:`FastAPI` app.

    ``http_client`` is injectable so tests can pass a client backed by an
    ``ASGITransport`` pointing at the in-process mock app — zero network.
    """
    settings = settings or GatewaySettings()
    injected_client = http_client

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        owned = injected_client is None
        if owned:
            client = httpx.AsyncClient(timeout=settings.internal_timeout_seconds)
            app.state.http_client = client
        else:
            client = injected_client  # type: ignore[assignment]
        log_event("gateway_start", config=settings.to_safe_dict())
        try:
            yield
        finally:
            if owned:
                await client.aclose()
            log_event("gateway_stop")

    app = FastAPI(
        title="packetforge gateway",
        version="0.1.0",
        description="OpenAI-compatible compatibility gateway over an internal LLM endpoint.",
        lifespan=lifespan,
        openapi_url="/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_methods=["GET", "POST", "OPTIONS"],
            allow_headers=["*"],
            allow_credentials=False,
        )

    app.state.settings = settings
    # Make http_client available even when ASGITransport bypasses lifespan
    if injected_client is not None:
        app.state.http_client = injected_client
    app.state.auth_backend = build_auth_backend(settings)
    # Legacy alias kept for code paths still using ``auth_guard``.
    app.state.auth_guard = app.state.auth_backend
    app.state.rate_limiter = TokenBucketRateLimiter(
        rpm=settings.rate_limit_requests_per_minute,
        burst=settings.rate_limit_burst,
    )
    app.state.breaker = CircuitBreaker(
        failure_threshold=settings.breaker_failure_threshold,
        cooldown_seconds=settings.breaker_cooldown_seconds,
    )
    app.state.schema_validator = SchemaValidator()
    app.state.redactor = Redactor(settings.redaction_patterns)
    app.state.metrics = get_metrics()
    app.state.skill_registry = SkillRegistry.from_directory(settings.skills_dir)
    app.state.retriever = None  # Optional. Users assign one explicitly.

    # Trace headers middleware
    @app.middleware("http")
    async def _trace_mw(request: Any, call_next: Any):  # type: ignore[no-untyped-def]
        trace_id = request.headers.get("x-trace-id") or new_trace_id()
        request_id = request.headers.get("x-request-id") or new_request_id()
        set_trace_context(trace_id, request_id)
        response = await call_next(request)
        response.headers.setdefault("x-trace-id", trace_id)
        response.headers.setdefault("x-request-id", request_id)
        return response

    app.include_router(health_routes.router)
    app.include_router(models_routes.router)
    app.include_router(chat_routes.router)
    app.include_router(responses_routes.router)
    if opencode_meta_routes is not None:
        app.include_router(opencode_meta_routes.router)

    return app


def create_app() -> FastAPI:
    """Entry-point for ``uvicorn packetforge.gateway.app:create_app --factory``."""
    return build_app()
