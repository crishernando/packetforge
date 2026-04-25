"""Lightweight in-memory metrics buffer.

The dashboard pulls from this buffer; the plugin server pushes into it.
Bounded by ``max_samples`` to keep memory predictable.
"""

from __future__ import annotations

import dataclasses
from collections import deque
from dataclasses import dataclass, field
from typing import Iterable


@dataclass
class MetricSample:
    name: str
    value: float
    agent: str = ""
    tags: dict[str, str] = field(default_factory=dict)
    timestamp_ms: int = 0

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


class MetricsBuffer:
    """A bounded ring buffer with simple aggregations."""

    def __init__(self, *, max_samples: int = 10_000) -> None:
        self._samples: deque[MetricSample] = deque(maxlen=max_samples)

    def record(self, sample: MetricSample) -> None:
        self._samples.append(sample)

    def extend(self, samples: Iterable[MetricSample]) -> None:
        for s in samples:
            self.record(s)

    def __len__(self) -> int:
        return len(self._samples)

    def by_name(self, name: str) -> list[MetricSample]:
        return [s for s in self._samples if s.name == name]

    def aggregate(self, name: str) -> dict[str, float]:
        values = [s.value for s in self.by_name(name)]
        if not values:
            return {"count": 0.0, "sum": 0.0, "min": 0.0, "max": 0.0, "avg": 0.0}
        return {
            "count": float(len(values)),
            "sum": float(sum(values)),
            "min": float(min(values)),
            "max": float(max(values)),
            "avg": float(sum(values) / len(values)),
        }
