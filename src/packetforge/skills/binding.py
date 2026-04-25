"""Resolve a skill from a request and apply it to the OpenAI body.

Precedence (highest first):

1. ``x-packetforge-skill`` HTTP header
2. ``"skill"`` top-level field in the JSON body
3. None (no skill applied)

Applying a skill mutates the OpenAI request body in place:

* ``system_prompt`` is **prepended** as a new ``role: "system"`` message
* ``temperature`` is set if not already specified
* ``response_format`` is set if not already specified
* ``tools`` are filtered by ``allowed_tools`` (if non-empty)

The ``retrieval_hint`` is *not* applied here — it is exposed via the returned
:class:`BoundSkill` so the chat route can call into the configured retriever.
"""

from __future__ import annotations

from typing import Any

from packetforge.skills.models import BoundSkill, Skill
from packetforge.skills.registry import SkillRegistry


def resolve_skill(
    *,
    header_value: str | None,
    body: dict[str, Any],
    registry: SkillRegistry,
) -> BoundSkill | None:
    """Pick the skill for this request, honouring header > body precedence."""
    name: str | None = None
    source = "none"
    if header_value:
        name = header_value.strip()
        source = "header"
    elif isinstance(body.get("skill"), str):
        name = body["skill"].strip()
        source = "body"
    if not name:
        return None
    skill = registry.get(name)
    if skill is None:
        return None
    return BoundSkill(skill=skill, source=source)


def apply_skill(body: dict[str, Any], skill: Skill) -> dict[str, Any]:
    """Mutate ``body`` to reflect the skill, return the same dict for chaining."""
    messages = body.get("messages")
    if skill.system_prompt:
        sys_msg = {"role": "system", "content": skill.system_prompt}
        if isinstance(messages, list):
            body["messages"] = [sys_msg, *messages]
        else:
            body["messages"] = [sys_msg]
    if skill.temperature is not None and "temperature" not in body:
        body["temperature"] = skill.temperature
    if skill.response_format is not None and "response_format" not in body:
        body["response_format"] = skill.response_format
    if skill.allowed_tools:
        tools = body.get("tools")
        if isinstance(tools, list):
            body["tools"] = [
                t
                for t in tools
                if isinstance(t, dict) and t.get("function", {}).get("name") in skill.allowed_tools
            ]
    # Strip the body-level "skill" key so it isn't forwarded upstream
    body.pop("skill", None)
    return body
