"""Retrieval module — InMemoryRetriever + adapter import-error behaviour."""

from __future__ import annotations

import pytest

from packetforge.retrieval import InMemoryRetriever, RetrievedChunk


def _corpus() -> list[RetrievedChunk]:
    return [
        RetrievedChunk(id="1", text="Python is excellent for data science", tags=["python"]),
        RetrievedChunk(id="2", text="Rust is a systems programming language", tags=["rust"]),
        RetrievedChunk(id="3", text="Python pandas data analysis", tags=["python", "data"]),
        RetrievedChunk(id="4", text="A completely unrelated sentence about cats", tags=[]),
    ]


def test_in_memory_retriever_basic_search():
    r = InMemoryRetriever(_corpus())
    hits = r.search("python data", top_k=2)
    assert [h.id for h in hits] == ["3", "1"]
    assert hits[0].score > hits[1].score


def test_in_memory_retriever_tag_filter():
    r = InMemoryRetriever(_corpus())
    hits = r.search("python", top_k=5, tags=["data"])
    assert {h.id for h in hits} == {"3"}


def test_in_memory_retriever_empty_query():
    r = InMemoryRetriever(_corpus())
    assert r.search("", top_k=5) == []


def test_in_memory_retriever_empty_corpus():
    r = InMemoryRetriever([])
    assert r.search("anything", top_k=5) == []


def test_haystack_adapter_imports_lazily():
    """Importing the adapter package must not require haystack."""
    from packetforge.retrieval.adapters import HaystackRetriever  # noqa: F401


def test_llamaindex_adapter_imports_lazily():
    from packetforge.retrieval.adapters import LlamaIndexRetriever  # noqa: F401


def test_haystack_adapter_raises_with_missing_extra(monkeypatch):
    """Without haystack installed, constructing it must give a clear error."""
    import sys

    real = sys.modules.pop("haystack", None)
    monkeypatch.setitem(sys.modules, "haystack", None)
    try:
        from packetforge.retrieval.adapters import HaystackRetriever

        with pytest.raises(ImportError, match="haystack-ai"):
            HaystackRetriever(component=object())
    finally:
        if real is not None:
            sys.modules["haystack"] = real


def test_llamaindex_adapter_raises_with_missing_extra(monkeypatch):
    import sys

    real = sys.modules.pop("llama_index.core", None)
    monkeypatch.setitem(sys.modules, "llama_index.core", None)
    try:
        from packetforge.retrieval.adapters import LlamaIndexRetriever

        with pytest.raises(ImportError, match="llama-index-core"):
            LlamaIndexRetriever(retriever=object())
    finally:
        if real is not None:
            sys.modules["llama_index.core"] = real
