"""``POST /v1/responses`` — non-streaming + SSE streaming.

Mirrors :mod:`packetforge.gateway.routes.chat` but using the Responses-API
translation. Auth + rate-limit + breaker + redaction + skill binding logic
is deliberately the same; differences are confined to the translation layer.
"""

from __future__ import annotations

import json
import time
from collections.abc import AsyncIterator
from typing import Any

import httpx
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, StreamingResponse

from packetforge.gateway.guards.auth import AuthRequest
from packetforge.gateway.observability import (
    current_request_id,
    log_event,
    new_request_id,
    new_trace_id,
    set_trace_context,
)
from packetforge.gateway.streaming import parse_sse_stream, sse_format
from packetforge.gateway.translation import (
    error_envelope,
    internal_stream_to_responses_events,
    internal_to_openai_responses,
    openai_responses_to_internal,
)
from packetforge.skills import apply_skill, resolve_skill

router = APIRouter()


@router.post("/v1/responses")
async def responses_endpoint(request: Request) -> Any:
    started = time.monotonic()
    set_trace_context(new_trace_id(), new_request_id())
    settings = request.app.state.settings
    auth_backend = request.app.state.auth_backend
    rate_limiter = request.app.state.rate_limiter
    breaker = request.app.state.breaker
    redactor = request.app.state.redactor
    skill_registry = getattr(request.app.state, "skill_registry", None)

    raw = await request.body()
    try:
        body = json.loads(raw or b"{}")
    except json.JSONDecodeError:
        return _err(400, "invalid_request", "request body is not valid JSON")
    if not isinstance(body, dict):
        return _err(400, "invalid_request", "request body must be a JSON object")

    sig_header_name = getattr(auth_backend, "hmac_header", "x-packetforge-signature")
    auth = auth_backend.check(
        AuthRequest(
            authorization=request.headers.get("authorization"),
            signature_header=request.headers.get(sig_header_name),
            client_cert_header=request.headers.get("x-client-cert"),
            raw_body=raw,
        )
    )
    if not auth.allowed:
        log_event("auth_denied", reason=auth.reason)
        return _err(401, "unauthorized", auth.reason)

    if not rate_limiter.acquire(auth.user_id):
        return _err(429, "rate_limited", f"rate limit exceeded for {auth.user_id}")
    if not breaker.allow():
        return _err(503, "service_unavailable", "circuit breaker open")

    requested_model = body.get("model", settings.model_alias)
    aliases = {settings.model_alias, *settings.model_aliases_extra}
    if requested_model not in aliases:
        return _err(404, "model_not_found", f"model {requested_model!r} is not served")

    # Responses API requires ``input`` (string or list of content parts).
    if "input" not in body or body.get("input") in (None, "", []):
        return _err(400, "invalid_request", "missing required field: input")

    # Skill binding (header takes precedence over body)
    if skill_registry is not None and len(skill_registry):
        bound = resolve_skill(
            header_value=request.headers.get("x-packetforge-skill"),
            body=body,
            registry=skill_registry,
        )
        if bound:
            # /v1/responses uses ``instructions`` for the system message —
            # prepend the skill prompt there for fidelity.
            existing = body.get("instructions") or ""
            sep = "\n\n" if existing else ""
            body["instructions"] = f"{bound.skill.system_prompt}{sep}{existing}".rstrip()
            if bound.skill.temperature is not None and "temperature" not in body:
                body["temperature"] = bound.skill.temperature
            if bound.skill.response_format is not None and "response_format" not in body:
                body["response_format"] = bound.skill.response_format
            apply_skill(body, bound.skill)  # also strips body["skill"] etc.
            log_event("skill_applied", name=bound.skill.name, source=bound.source)

    translated = openai_responses_to_internal(body)
    stream = translated.requested_stream

    if settings.redact_secrets:
        red, hits = redactor.redact_dict(translated.payload.get("prompt_blocks") or [])
        if hits:
            log_event("redacted_secrets", count=hits)
        translated.payload["prompt_blocks"] = red  # type: ignore[assignment]

    client: httpx.AsyncClient = request.app.state.http_client
    internal_url = settings.internal_endpoint

    log_event(
        "responses_request",
        user_id=auth.user_id,
        model_alias=requested_model,
        stream=stream,
    )

    if not stream:
        try:
            resp = await client.post(
                internal_url,
                json=translated.payload,
                timeout=settings.internal_timeout_seconds,
            )
        except httpx.RequestError as e:
            breaker.record_failure()
            return _err(502, "upstream_unavailable", f"internal endpoint error: {e}")
        if resp.status_code >= 500:
            breaker.record_failure()
            return _err(502, "upstream_error", f"internal HTTP {resp.status_code}")
        if resp.status_code >= 400:
            return _err(resp.status_code, "upstream_error", resp.text[:300])
        try:
            internal_json = resp.json()
        except json.JSONDecodeError:
            return _err(502, "upstream_error", "internal endpoint returned non-JSON")
        breaker.record_success()
        out = internal_to_openai_responses(
            internal_json, model=requested_model, request_id=current_request_id()
        )
        latency_ms = int((time.monotonic() - started) * 1000)
        log_event(
            "responses_response",
            user_id=auth.user_id,
            model_alias=requested_model,
            latency_ms=latency_ms,
            usage=out.get("usage"),
        )
        request.app.state.metrics.incr("requests_total")
        request.app.state.metrics.time("request_seconds", time.monotonic() - started)
        return JSONResponse(out)

    # Streaming path
    async def streamer() -> AsyncIterator[bytes]:
        try:
            internal_payload = dict(translated.payload)
            internal_payload["stream"] = True
            async with client.stream(
                "POST",
                internal_url,
                json=internal_payload,
                timeout=settings.internal_timeout_seconds,
                headers={"accept": "text/event-stream"},
            ) as upstream:
                if upstream.status_code >= 400:
                    body_text = (await upstream.aread()).decode("utf-8", errors="replace")
                    breaker.record_failure()
                    yield sse_format(
                        {"type": "upstream_error", "message": body_text[:300]},
                        event="response.error",
                    )
                    return

                async def line_iter() -> AsyncIterator[str]:
                    async for line in upstream.aiter_lines():
                        yield line

                async for ev in internal_stream_to_responses_events(
                    parse_sse_stream(line_iter()),
                    model=requested_model,
                    request_id=current_request_id(),
                ):
                    yield sse_format(ev["data"], event=ev["event"])
                breaker.record_success()
        except httpx.RequestError as e:
            breaker.record_failure()
            yield sse_format(
                {"type": "upstream_unavailable", "message": str(e)},
                event="response.error",
            )

    return StreamingResponse(
        streamer(),
        media_type="text/event-stream",
        headers={
            "cache-control": "no-cache",
            "connection": "keep-alive",
            "x-accel-buffering": "no",
            "x-request-id": current_request_id() or "",
        },
    )


def _err(status: int, type_: str, message: str) -> JSONResponse:
    env = error_envelope(
        type_=type_, message=message, status=status, request_id=current_request_id()
    )
    return JSONResponse(env, status_code=status)
