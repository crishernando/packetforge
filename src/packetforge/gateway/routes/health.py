"""Health endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import Response

from packetforge import __version__

router = APIRouter()


@router.get("/healthz")
def healthz() -> dict:
    """Liveness + version probe."""
    return {"status": "ok", "version": __version__, "service": "packetforge-gateway"}


@router.get("/readyz")
def readyz() -> dict:
    """Readiness — minimal in this build (no DB), reports OK."""
    return {"status": "ready"}


@router.get("/metrics", include_in_schema=False)
def metrics(request: Request) -> Response:
    """Prometheus metrics endpoint (real or in-house fallback)."""
    body, content_type = request.app.state.metrics.render()
    return Response(content=body, media_type=content_type)
