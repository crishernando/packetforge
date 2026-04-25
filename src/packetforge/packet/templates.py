"""Jinja2-based packet prompt templates.

A :class:`PacketTemplate` is a small, strict Jinja2 ``Environment`` plus a
single master template that materializes a :class:`TaskPacket` into the system
and user strings that the execution core forwards to the model.

The template is self-contained — no dynamic loading from disk, no network —
so rendering is deterministic for a given packet.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from jinja2 import Environment, StrictUndefined, select_autoescape

from packetforge.packet.models import TaskPacket

_DEFAULT_SYSTEM = """\
You are packetforge's deterministic execution agent.

Your contract:
- You are running a TaskPacket with id `{{ packet.id }}`.
- Decomposition unit: `{{ packet.decomposition_unit }}`.
- You MUST produce output that conforms to the provided JSON Schema.
- You MUST obey every item under "Must" and never violate any "Must Not" item.
- You MUST NOT invent evidence. If the packet declares an evidence scope, only
  reference materials inside that scope.

Output format: {{ packet.output_contract.format }}.
Language: {{ packet.constraints.language }}.
{% if packet.constraints.max_output_tokens %}
Maximum output length: {{ packet.constraints.max_output_tokens }} tokens.
{% endif %}
"""

_DEFAULT_USER = """\
# Purpose
{{ packet.purpose }}

# Must
{% for item in packet.constraints.must -%}
- {{ item }}
{% else -%}
(no hard constraints)
{% endfor %}

# Must Not
{% for item in packet.constraints.must_not -%}
- {{ item }}
{% else -%}
(no prohibitions)
{% endfor %}

{% if packet.constraints.style_notes %}
# Style Notes
{% for item in packet.constraints.style_notes -%}
- {{ item }}
{% endfor %}
{% endif %}

{% if packet.evidence_scope.sources %}
# Evidence Scope
Sources:
{% for s in packet.evidence_scope.sources -%}
- {{ s }}
{% endfor %}
{% if packet.evidence_scope.exclude %}
Exclude:
{% for s in packet.evidence_scope.exclude -%}
- {{ s }}
{% endfor %}
{% endif %}
{% endif %}

# Output Schema (JSON Schema draft-2020-12)
```json
{{ schema_json }}
```

{% if packet.output_contract.examples %}
# Examples
{% for ex in packet.output_contract.examples -%}
---
```json
{{ ex | tojson(indent=2) }}
```
{% endfor %}
{% endif %}

# Acceptance Criteria
{% for c in packet.acceptance_criteria.criteria -%}
- [{{ c.id }}] ({{ c.kind }}) {{ c.description }}
{% else -%}
(no explicit acceptance criteria; only schema conformance is required)
{% endfor %}

{% if extra_context %}
# Extra Context
{{ extra_context }}
{% endif %}

Respond with ONLY the output in the declared format. No preamble, no suffix.
"""


@dataclass
class RenderedPrompt:
    system: str
    user: str


class PacketTemplate:
    """Encapsulates a strict Jinja2 environment and the master templates."""

    def __init__(
        self,
        system_template: str | None = None,
        user_template: str | None = None,
    ) -> None:
        self.env = Environment(
            undefined=StrictUndefined,
            autoescape=select_autoescape(enabled_extensions=(), default=False),
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True,
        )
        self._system = self.env.from_string(system_template or _DEFAULT_SYSTEM)
        self._user = self.env.from_string(user_template or _DEFAULT_USER)

    def render(
        self,
        packet: TaskPacket,
        *,
        extra_context: str | None = None,
        extra_vars: dict[str, Any] | None = None,
    ) -> RenderedPrompt:
        """Return rendered (system, user) prompt strings."""
        import json

        vars_: dict[str, Any] = {
            "packet": packet,
            "schema_json": json.dumps(packet.output_contract.json_schema, indent=2),
            "extra_context": extra_context or "",
        }
        if extra_vars:
            vars_.update(extra_vars)
        return RenderedPrompt(
            system=self._system.render(**vars_),
            user=self._user.render(**vars_),
        )


_default_template: PacketTemplate | None = None


def render_packet_prompt(
    packet: TaskPacket,
    *,
    extra_context: str | None = None,
) -> RenderedPrompt:
    """Convenience wrapper using the module-level default template."""
    global _default_template
    if _default_template is None:
        _default_template = PacketTemplate()
    return _default_template.render(packet, extra_context=extra_context)
