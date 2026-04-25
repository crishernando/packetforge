"""Retrieval adapters. Imports are lazy: extras are not required to import this package."""

__all__ = ["HaystackRetriever", "LlamaIndexRetriever"]


def __getattr__(name: str):  # type: ignore[no-untyped-def]
    if name == "HaystackRetriever":
        from packetforge.retrieval.adapters.haystack import HaystackRetriever

        return HaystackRetriever
    if name == "LlamaIndexRetriever":
        from packetforge.retrieval.adapters.llamaindex import LlamaIndexRetriever

        return LlamaIndexRetriever
    raise AttributeError(name)
