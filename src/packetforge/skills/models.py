"""Skill data model.

A *Skill* is a named, declarative bundle that pre-configures how the gateway
shapes a request: a system-prompt fragment, a default temperature, an optional
JSON output schema, an optional retrieval hint, and an optional set of allowed
tool names. Skills are loaded from YAML at startup and bound to a request via
either an ``x-packetforge-skill`` header or a top-level ``"skill"`` body field.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SkillRetrievalHint(BaseModel):
    """Hints passed to the configured retriever, if any."""

    model_config = ConfigDict(extra="forbid")

    queries: list[str] = Field(default_factory=list)
    top_k: int = 5
    tags: list[str] = Field(default_factory=list)


class Skill(BaseModel):
    """A reusable, declarative behaviour the gateway can apply to a request."""

    model_config = ConfigDict(extra="forbid")

    name: str
    version: str = "1.0.0"
    description: str = ""
    system_prompt: str = ""
    temperature: float | None = None
    response_format: dict[str, Any] | None = None
    allowed_tools: list[str] = Field(default_factory=list)
    retrieval_hint: SkillRetrievalHint | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class BoundSkill(BaseModel):
    """A skill resolved for a specific request, with diagnostic info."""

    model_config = ConfigDict(extra="forbid")

    skill: Skill
    source: str  # "header", "body", "default", or "none"
