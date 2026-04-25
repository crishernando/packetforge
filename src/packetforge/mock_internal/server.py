"""FastAPI mock internal endpoint.

* ``POST /infer`` (non-streaming): returns ``CannedReply.to_internal_json()``.
* ``POST /infer`` with ``"stream": true``: emits SSE events::

    event: chunk
    data: {"text": "...", "tool_invocation_delta": null}
    ...
    event: done
    data: {"stop_signal": "complete", "token_counts": {...}}

* ``GET /healthz``: liveness probe.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

from packetforge.gateway.streaming import sse_format
from packetforge.mock_internal.canned_responses import CannedResponder, default_responder


def build_mock_app(responder: CannedResponder | None = None) -> FastAPI:
    """Build the mock FastAPI app."""
    app = FastAPI(
        title="packetforge mock-internal",
        version="0.1.0",
        description="Mock GPT-5.4-mini-shaped internal endpoint (non-OpenAI shape).",
    )
    app.state.responder = responder or default_responder()

    @app.get("/healthz")
    def healthz() -> dict:
        return {"status": "ok", "service": "mock-internal"}

    @app.post("/infer")
    async def infer(request: Request) -> object:
        try:
            payload = await request.json()
        except Exception:
            return JSONResponse(
                {"error": {"type": "invalid_request", "message": "bad JSON"}},
                status_code=400,
            )
        if not isinstance(payload, dict):
            return JSONResponse(
                {"error": {"type": "invalid_request", "message": "body must be object"}},
                status_code=400,
            )
        # Optional artificial fault triggers (used by integration tests)
        debug = payload.get("debug") or {}
        if isinstance(debug, dict):
            if debug.get("force_500"):
                return JSONResponse(
                    {"error": {"type": "internal", "message": "forced 500"}},
                    status_code=500,
                )
            if debug.get("force_429"):
                return JSONResponse(
                    {"error": {"type": "rate_limited", "message": "forced 429"}},
                    status_code=429,
                )

        reply = app.state.responder.respond(payload)
        wants_stream = bool(payload.get("stream"))
        if not wants_stream:
            return reply.to_internal_json()

        async def stream() -> AsyncIterator[bytes]:
            text = reply.completion
            cs = max(1, reply.chunk_size)
            # Emit tool invocations first, as deltas
            for ti in reply.tool_invocations:
                yield sse_format(
                    {
                        "text": "",
                        "tool_invocation_delta": {
                            "id": ti.get("id"),
                            "name": ti.get("name"),
                            "arguments_delta": ti.get("arguments_json", ""),
                        },
                    },
                    event="chunk",
                )
                await asyncio.sleep(0)
            # Emit text chunks
            for i in range(0, len(text), cs):
                yield sse_format(
                    {"text": text[i : i + cs], "tool_invocation_delta": None},
                    event="chunk",
                )
                await asyncio.sleep(0)
            yield sse_format(
                {
                    "stop_signal": reply.stop_signal,
                    "token_counts": dict(reply.token_counts),
                },
                event="done",
            )

        return StreamingResponse(stream(), media_type="text/event-stream")

    return app


def create_mock_app() -> FastAPI:  # uvicorn factory
    return build_mock_app()
