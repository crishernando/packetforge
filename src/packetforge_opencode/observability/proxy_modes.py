"""Proxy mode catalog for routing OpenCode through external observability.

We support three modes:

- ``direct``     — no proxy; OpenCode talks straight to the provider.
- ``portkey``    — route via Portkey's gateway.
- ``helicone``   — route via Helicone's logging proxy.
- ``langfuse``   — route via Langfuse's instrumented proxy.
- ``dash0``      — route via Dash0's OTel-native gateway.

Each mode contributes a ``base_url`` and an ``extra_headers`` dict; the
custom provider builder consumes them.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass


@dataclass(frozen=True)
class ProxyMode:
    name: str
    base_url: str
    extra_headers: dict[str, str]
    api_key_env: str
    docs_url: str

    def to_dict(self) -> dict:
        d = dataclasses.asdict(self)
        d["extra_headers"] = dict(self.extra_headers)
        return d


PROXY_MODES: dict[str, ProxyMode] = {
    "direct": ProxyMode(
        name="direct",
        base_url="https://api.packetforge.local/v1",
        extra_headers={},
        api_key_env="PACKETFORGE_API_KEY",
        docs_url="https://crishernando.github.io/packetforge/opencode/",
    ),
    "portkey": ProxyMode(
        name="portkey",
        base_url="https://api.portkey.ai/v1",
        extra_headers={"x-portkey-provider": "packetforge"},
        api_key_env="PORTKEY_API_KEY",
        docs_url="https://portkey.ai/docs",
    ),
    "helicone": ProxyMode(
        name="helicone",
        base_url="https://gateway.helicone.ai/v1",
        extra_headers={"Helicone-Target-Url": "https://api.packetforge.local/v1"},
        api_key_env="HELICONE_API_KEY",
        docs_url="https://docs.helicone.ai",
    ),
    "langfuse": ProxyMode(
        name="langfuse",
        base_url="https://cloud.langfuse.com/api/public/proxy/v1",
        extra_headers={"x-langfuse-target": "packetforge"},
        api_key_env="LANGFUSE_API_KEY",
        docs_url="https://langfuse.com/docs",
    ),
    "dash0": ProxyMode(
        name="dash0",
        base_url="https://ingress.eu-west-1.aws.dash0.com/v1",
        extra_headers={"Dash0-Forward": "packetforge"},
        api_key_env="DASH0_API_KEY",
        docs_url="https://www.dash0.com/docs",
    ),
}


def get_proxy_mode(name: str) -> ProxyMode:
    if name not in PROXY_MODES:
        raise KeyError(
            f"unknown proxy mode {name!r}; available: {sorted(PROXY_MODES)}"
        )
    return PROXY_MODES[name]
