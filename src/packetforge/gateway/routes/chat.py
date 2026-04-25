"""``POST /v1/chat/completions`` — non-streaming + SSE streaming."""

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
    internal_stream_to_openai_chunks,
    internal_to_openai,
    openai_to_internal,
)
from packetforge.skills import apply_skill, resolve_skill

router = APIRouter()


@router.post("/v1/chat/completions")
async def chat_completions(request: Request) -> Any:
    """OpenAI-compatible chat completions, sync and SSE streaming."""
    started = time.monotonic()
    set_trace_context(new_trace_id(), new_request_id())
    settings = request.app.state.settings
    auth_backend = request.app.state.auth_backend
    rate_limiter = request.app.state.rate_limiter
    breaker = request.app.state.breaker
    schema_validator = request.app.state.schema_validator
    redactor = request.app.state.redactor

    raw = await request.body()
    try:
        body = json.loads(raw or b"{}")
    except json.JSONDecodeError:
        return _err_response(400, "invalid_request", "request body is not valid JSON")

    if not isinstance(body, dict):
        return _err_response(400, "invalid_request", "request body must be a JSON object")

    schema_errors = schema_validator.validate(body)
    if schema_errors:
        return _err_response(
            400,
            "invalid_request",
            "request schema validation failed",
            details=schema_errors,
        )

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
        return _err_response(401, "unauthorized", auth.reason)

    if not rate_limiter.acquire(auth.user_id):
        log_event("rate_limited", user_id=auth.user_id)
        return _err_response(
            429,
            "rate_limited",
            f"rate limit exceeded for {auth.user_id}",
        )

    if not breaker.allow():
        log_event("breaker_open")
        return _err_response(503, "service_unavailable", "circuit breaker open")

    skill_registry = getattr(request.app.state, "skill_registry", None)
    if skill_registry is not None and len(skill_registry):
        bound = resolve_skill(
            header_value=request.headers.get("x-packetforge-skill"),
            body=body,
            registry=skill_registry,
        )
        if bound:
            apply_skill(body, bound.skill)
            log_event("skill_applied", name=bound.skill.name, source=bound.source)

    requested_model = body.get("model", settings.model_alias)
    aliases = {settings.model_alias, *settings.model_aliases_extra}
    if requested_model not in aliases:
        return _err_response(
            404,
            "model_not_found",
            f"model {requested_model!r} is not served by this gateway",
        )

    translated = openai_to_internal(body)
    stream = translated.requested_stream

    # Optional redaction of prompt blocks before forwarding (defense-in-depth)
    if settings.redact_secrets:
        red, hits = redactor.redact_dict(translated.payload.get("prompt_blocks") or [])
        if hits:
            log_event("redacted_secrets", count=hits)
        translated.payload["prompt_blocks"] = red  # type: ignore[assignment]

    client: httpx.AsyncClient = request.app.state.http_client
    internal_url = settings.internal_endpoint

    log_event(
        "chat_request",
        user_id=auth.user_id,
        model_alias=requested_model,
        stream=stream,
        prompt_blocks=len(translated.payload["prompt_blocks"]),
    )

    if not stream:
        try:
            resp = await client.post(
                internal_url, json=translated.payload, timeout=settings.internal_timeout_seconds
            )
        except httpx.RequestError as e:
            breaker.record_failure()
            return _err_response(502, "upstream_unavailable", f"internal endpoint error: {e}")
        if resp.status_code >= 500:
            breaker.record_failure()
            return _err_response(
                502, "upstream_error", f"internal HTTP {resp.status_code}: {resp.text[:200]}"
            )
        if resp.status_code >= 400:
            return _err_response(resp.status_code, "upstream_error", resp.text[:300])
        try:
            internal_json = resp.json()
        except json.JSONDecodeError:
            return _err_response(502, "upstream_error", "internal endpoint returned non-JSON")
        breaker.record_success()
        out = internal_to_openai(
            internal_json, model=requested_model, request_id=current_request_id()
        )
        latency_ms = int((time.monotonic() - started) * 1000)
        log_event(
            "chat_response",
            user_id=auth.user_id,
            model_alias=requested_model,
            finish_reason=out["choices"][0]["finish_reason"],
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
            internal_payload["stream"] = True  # signal to mock/internal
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
                        {"error": {"type": "upstream_error", "message": body_text[:300]}},
                        event="error",
                    )
                    yield b"data: [DONE]\n\n"
                    return

                async def line_iter() -> AsyncIterator[str]:
                    async for line in upstream.aiter_lines():
                        yield line

                async for chunk in internal_stream_to_openai_chunks(
                    parse_sse_stream(line_iter()),
                    model=requested_model,
                    request_id=current_request_id(),
                ):
                    yield sse_format(chunk)
                yield b"data: [DONE]\n\n"
                breaker.record_success()
        except httpx.RequestError as e:
            breaker.record_failure()
            yield sse_format(
                {"error": {"type": "upstream_unavailable", "message": str(e)}},
                event="error",
            )
            yield b"data: [DONE]\n\n"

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


def _err_response(
    status: int, type_: str, message: str, *, details: list | None = None
) -> JSONResponse:
    env = error_envelope(
        type_=type_, message=message, status=status, request_id=current_request_id()
    )
    if details:
        env["error"]["details"] = details
    return JSONResponse(env, status_code=status)
