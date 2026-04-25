"""LlamaIndex adapter — lazy import, raises a clear error without extras."""

from __future__ import annotations

from typing import Any

from packetforge.retrieval.base import RetrievedChunk


class LlamaIndexRetriever:
    """Wrap a LlamaIndex ``BaseRetriever`` (any object with ``retrieve(str)``).

    Returns ``NodeWithScore``-shaped objects, which we adapt to our own
    :class:`RetrievedChunk`.
    """

    name = "llamaindex"

    def __init__(self, retriever: Any) -> None:
        try:
            import llama_index.core  # noqa: F401
        except ImportError as e:  # pragma: no cover - guarded
            raise ImportError(
                "LlamaIndexRetriever requires llama-index-core. "
                "Install with: pip install 'packetforge[retrieval-llamaindex]'"
            ) from e
        self.retriever = retriever

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        tags: list[str] | None = None,
    ) -> list[RetrievedChunk]:
        nodes = self.retriever.retrieve(query)
        out: list[RetrievedChunk] = []
        for n in nodes[:top_k]:
            node = getattr(n, "node", n)
            text = getattr(node, "text", "") or ""
            meta = dict(getattr(node, "metadata", {}) or {})
            score = float(getattr(n, "score", 0.0) or 0.0)
            doc_id = str(getattr(node, "node_id", "") or meta.get("id", ""))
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
