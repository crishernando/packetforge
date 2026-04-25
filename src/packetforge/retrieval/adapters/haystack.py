"""Haystack 2.x adapter — lazy import, raises a clear error without extras."""

from __future__ import annotations

from typing import Any

from packetforge.retrieval.base import RetrievedChunk


class HaystackRetriever:
    """Wrap a Haystack ``Document``-store-backed retriever component.

    ``component`` is anything exposing ``run(query=str, top_k=int)`` and
    returning ``{"documents": [Document, ...]}`` per Haystack 2.x.
    """

    name = "haystack"

    def __init__(self, component: Any) -> None:
        try:
            import haystack  # noqa: F401
        except ImportError as e:  # pragma: no cover - guarded
            raise ImportError(
                "HaystackRetriever requires haystack-ai. "
                "Install with: pip install 'packetforge[retrieval-haystack]'"
            ) from e
        self.component = component

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        tags: list[str] | None = None,
    ) -> list[RetrievedChunk]:
        result = self.component.run(query=query, top_k=top_k)
        docs = result.get("documents", []) if isinstance(result, dict) else []
        out: list[RetrievedChunk] = []
        for d in docs:
            text = getattr(d, "content", "") or ""
            score = float(getattr(d, "score", 0.0) or 0.0)
            meta = dict(getattr(d, "meta", {}) or {})
            doc_id = str(getattr(d, "id", "") or meta.get("id", ""))
            doc_tags = list(meta.get("tags", []))
            if tags and not set(tags).intersection(doc_tags):
                continue
            out.append(
                RetrievedChunk(
                    id=doc_id,
                    text=text,
                    score=score,
                    source=str(meta.get("source", "")),
                    tags=doc_tags,
                    metadata=meta,
                )
            )
        return out
