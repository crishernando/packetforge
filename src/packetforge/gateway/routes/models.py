"""``GET /v1/models``."""

from __future__ import annotations

import time

from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/v1/models")
def list_models(request: Request) -> dict:
    settings = request.app.state.settings
    aliases = [settings.model_alias, *settings.model_aliases_extra]
    now = int(time.time())
    return {
        "object": "list",
        "data": [
            {
                "id": alias,
                "object": "model",
                "created": now,
                "owned_by": "packetforge",
            }
            for alias in aliases
        ],
    }


@router.get("/v1/models/{model_id}")
def retrieve_model(request: Request, model_id: str) -> dict:
    settings = request.app.state.settings
    aliases = {settings.model_alias, *settings.model_aliases_extra}
    if model_id not in aliases:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail={"error": {"type": "not_found", "message": f"model {model_id!r} not found"}},
        )
    return {
        "id": model_id,
        "object": "model",
        "created": int(time.time()),
        "owned_by": "packetforge",
    }
