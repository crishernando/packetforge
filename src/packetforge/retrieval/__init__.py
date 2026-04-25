"""Pluggable retrieval. NO default backend — users opt in explicitly."""

from packetforge.retrieval.base import RetrievedChunk, Retriever
from packetforge.retrieval.in_memory import InMemoryRetriever

__all__ = ["InMemoryRetriever", "RetrievedChunk", "Retriever"]
