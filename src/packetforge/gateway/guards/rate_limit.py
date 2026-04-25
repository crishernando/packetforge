"""Token-bucket rate limiter.

Per-user buckets with configurable refill rate and burst size. The bucket
state is in-process — sufficient for a single gateway replica or a unit test;
horizontal deployments would back this with Redis. We document that trade-off
in :doc:`/trades/05-gateway-shim-vs-custom-provider`.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass


@dataclass
class _Bucket:
    tokens: float
    last_refill: float


class TokenBucketRateLimiter:
    def __init__(self, *, rpm: int, burst: int, clock=time.monotonic) -> None:
        if rpm <= 0:
            raise ValueError("rpm must be > 0")
        if burst <= 0:
            raise ValueError("burst must be > 0")
        self.rpm = rpm
        self.burst = burst
        self._refill_per_sec = rpm / 60.0
        self._buckets: dict[str, _Bucket] = {}
        self._lock = threading.Lock()
        self._clock = clock

    def _bucket(self, user: str) -> _Bucket:
        b = self._buckets.get(user)
        if b is None:
            b = _Bucket(tokens=float(self.burst), last_refill=self._clock())
            self._buckets[user] = b
        return b

    def acquire(self, user: str, *, n: float = 1.0) -> bool:
        """Return True if ``n`` tokens were available; False to deny."""
        with self._lock:
            b = self._bucket(user)
            now = self._clock()
            elapsed = max(0.0, now - b.last_refill)
            b.tokens = min(self.burst, b.tokens + elapsed * self._refill_per_sec)
            b.last_refill = now
            if b.tokens >= n:
                b.tokens -= n
                return True
            return False

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()
