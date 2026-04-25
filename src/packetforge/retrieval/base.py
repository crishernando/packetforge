"""Retrieval base types — Protocol + Pydantic models.

There is **no default backend**. Users opt in by constructing one of the
adapters explicitly (or supplying their own). The gateway only calls into
retrieval if a skill exposes a ``retrieval_hint`` AND a retriever is
configured on the app.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field


class RetrievedChunk(BaseModel):
    """A single chunk returned by a retriever."""

    model_config = ConfigDict(extra="forbid")

    id: str
    text: str
    score: float = 0.0
    source: str = ""
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, object] = Field(default_factory=dict)


@runtime_checkable
class Retriever(Protocol):
    """Minimal retrieval surface used by the gateway."""

    name: str

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        tags: list[str] | None = None,
    ) -> list[RetrievedChunk]: ...
