"""Tiny BM25-lite in-memory retriever.

Pure-Python, zero dependencies, deterministic. Sufficient for examples,
tests, and small corpora. Production users should plug in
``HaystackRetriever`` or ``LlamaIndexRetriever`` (or write their own).
"""

from __future__ import annotations

import math
import re
from collections import Counter

from packetforge.retrieval.base import RetrievedChunk

_TOKEN = re.compile(r"[A-Za-z0-9]+")


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text)]


class InMemoryRetriever:
    """A small BM25 implementation — k1=1.5, b=0.75."""

    name = "in_memory"

    def __init__(self, chunks: list[RetrievedChunk], *, k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = list(chunks)
        self.k1 = k1
        self.b = b
        self._docs: list[list[str]] = [_tokenize(c.text) for c in self.chunks]
        self._doc_lens = [len(d) for d in self._docs]
        self._avgdl = (sum(self._doc_lens) / len(self._docs)) if self._docs else 0.0
        # document frequency
        self._df: Counter[str] = Counter()
        for d in self._docs:
            self._df.update(set(d))
        self._n = len(self._docs)

    # ------------------------------------------------------------------ #

    def _idf(self, term: str) -> float:
        df = self._df.get(term, 0)
        if df == 0:
            return 0.0
        return math.log((self._n - df + 0.5) / (df + 0.5) + 1.0)

    def _score(self, qterms: list[str], doc_idx: int) -> float:
        doc = self._docs[doc_idx]
        if not doc:
            return 0.0
        dl = self._doc_lens[doc_idx]
        tf = Counter(doc)
        score = 0.0
        for term in qterms:
            f = tf.get(term, 0)
            if f == 0:
                continue
            idf = self._idf(term)
            denom = f + self.k1 * (1 - self.b + self.b * (dl / (self._avgdl or 1)))
            score += idf * (f * (self.k1 + 1)) / denom
        return score

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        tags: list[str] | None = None,
    ) -> list[RetrievedChunk]:
        qterms = _tokenize(query)
        if not qterms or self._n == 0:
            return []
        tag_filter = set(tags or [])
        scored: list[tuple[float, int]] = []
        for i, chunk in enumerate(self.chunks):
            if tag_filter and not tag_filter.intersection(chunk.tags):
                continue
            s = self._score(qterms, i)
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda t: (-t[0], t[1]))
        out: list[RetrievedChunk] = []
        for s, i in scored[:top_k]:
            c = self.chunks[i]
            out.append(c.model_copy(update={"score": round(s, 4)}))
        return out
