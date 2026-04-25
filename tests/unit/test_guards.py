"""Rate limiter, redactor, schema validator, circuit breaker."""

from __future__ import annotations

import time

from packetforge.gateway.guards.circuit_breaker import CircuitBreaker
from packetforge.gateway.guards.rate_limit import TokenBucketRateLimiter
from packetforge.gateway.guards.redaction import Redactor
from packetforge.gateway.guards.schema_validation import SchemaValidator


def test_rate_limiter_burst_then_block():
    rl = TokenBucketRateLimiter(rpm=60, burst=2)
    assert rl.acquire("u")
    assert rl.acquire("u")
    assert not rl.acquire("u")  # burst exhausted, refill < 1 per ms


def test_circuit_breaker_opens_after_threshold():
    cb = CircuitBreaker(failure_threshold=2, cooldown_seconds=0.5)
    assert cb.allow()
    cb.record_failure()
    cb.record_failure()
    assert not cb.allow()
    time.sleep(0.6)
    assert cb.allow()  # half-open


def test_redactor_strips_known_secret_patterns():
    r = Redactor(["sk-[A-Za-z0-9]{8,}"])
    cleaned, hits = r.redact("here is sk-abcdef123456 secret")
    assert "sk-abcdef" not in cleaned
    assert hits == 1


def test_redactor_dict_recurses():
    r = Redactor(["AKIA[0-9A-Z]{16}"])
    cleaned, hits = r.redact_dict({"a": [{"b": "key=AKIAABCDEFGHIJKLMNOP"}], "c": "ok"})
    assert hits == 1
    # The original secret value must be replaced; redaction marker is allowed.
    assert "AKIAABCDEFGHIJKLMNOP" not in str(cleaned)
    assert "REDACTED" in str(cleaned)


def test_schema_validator_rejects_missing_messages():
    v = SchemaValidator()
    errs = v.validate({"model": "m"})
    assert errs  # missing messages
