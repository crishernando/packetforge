"""Regex-based redaction of obvious secret formats from logs and prompts.

Replaces matches with ``[REDACTED:<rule>]``. Patterns are configurable in
:class:`~packetforge.gateway.config.GatewaySettings.redaction_patterns`.

This is *defense in depth*, not a substitute for upstream secret hygiene —
documented in :doc:`/guides/gateway-deployment`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class _CompiledPattern:
    name: str
    regex: re.Pattern[str]


class Redactor:
    def __init__(self, patterns: list[str]) -> None:
        self._patterns: list[_CompiledPattern] = []
        for p in patterns:
            try:
                self._patterns.append(_CompiledPattern(name=p[:32], regex=re.compile(p)))
            except re.error:
                continue

    def redact(self, text: str) -> tuple[str, int]:
        """Return ``(redacted_text, hits)``."""
        if not text:
            return text, 0
        hits = 0
        out = text
        for cp in self._patterns:
            out, n = cp.regex.subn(f"[REDACTED:{cp.name}]", out)
            hits += n
        return out, hits

    def redact_dict(self, obj: object) -> tuple[object, int]:
        """Recursively redact strings inside dicts/lists."""
        total = 0
        if isinstance(obj, str):
            r, n = self.redact(obj)
            return r, n
        if isinstance(obj, dict):
            new: dict = {}
            for k, v in obj.items():
                rv, n = self.redact_dict(v)
                new[k] = rv
                total += n
            return new, total
        if isinstance(obj, list):
            new_list = []
            for item in obj:
                ri, n = self.redact_dict(item)
                new_list.append(ri)
                total += n
            return new_list, total
        return obj, 0
