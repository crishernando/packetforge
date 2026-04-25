"""Pydantic models for modular documentation primitives."""
from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ModuleType(str, Enum):
    CONCEPT = "concept"
    PROCEDURE = "procedure"
    REFERENCE = "reference"
    ASSEMBLY = "assembly"
    SNIPPET = "snippet"


class UserStory(BaseModel):
    """A customer-lifecycle user story (Plan/Install/Configure/...)."""

    model_config = ConfigDict(extra="forbid")

    actor: str
    goal: str
    rationale: str | None = None
    phase: str = Field(
        default="Configure",
        description="Plan|Install|Configure|Develop|Manage|Monitor|Upgrade|Troubleshoot",
    )


class Module(BaseModel):
    """A single module (concept/procedure/reference)."""

    model_config = ConfigDict(extra="forbid")

    path: Path
    type: ModuleType
    module_id: str | None = None
    title: str | None = None
    headings: list[tuple[int, str]] = Field(default_factory=list)
    includes: list[str] = Field(default_factory=list)
    attributes: dict[str, str] = Field(default_factory=dict)
    raw: str = ""


class Snippet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    path: Path
    raw: str = ""


class Assembly(BaseModel):
    model_config = ConfigDict(extra="forbid")

    path: Path
    title: str | None = None
    context: str | None = None
    module_id: str | None = None
    headings: list[tuple[int, str]] = Field(default_factory=list)
    includes: list[str] = Field(default_factory=list)
    attributes: dict[str, str] = Field(default_factory=dict)
    user_story: UserStory | None = None
    raw: str = ""


def is_module_file(path: Path) -> bool:
    name = path.name.lower()
    for prefix in ("con-", "con_", "proc-", "proc_", "ref-", "ref_"):
        if name.startswith(prefix):
            return True
    return False


def is_assembly_file(path: Path) -> bool:
    return path.name.lower().startswith(("assembly-", "assembly_"))


def is_snippet_file(path: Path) -> bool:
    return path.name.lower().startswith(("snip-", "snip_"))


def detect_type_from_filename(path: Path) -> ModuleType | None:
    name = path.name.lower()
    mapping: dict[tuple[str, ...], ModuleType] = {
        ("con-", "con_"): ModuleType.CONCEPT,
        ("proc-", "proc_"): ModuleType.PROCEDURE,
        ("ref-", "ref_"): ModuleType.REFERENCE,
        ("assembly-", "assembly_"): ModuleType.ASSEMBLY,
        ("snip-", "snip_"): ModuleType.SNIPPET,
    }
    for prefixes, t in mapping.items():
        if name.startswith(prefixes):
            return t
    return None


def detect_type_from_attribute(attrs: dict[str, str]) -> ModuleType | None:
    val = (attrs.get("_mod-docs-content-type") or "").strip().upper()
    return {
        "CONCEPT": ModuleType.CONCEPT,
        "PROCEDURE": ModuleType.PROCEDURE,
        "REFERENCE": ModuleType.REFERENCE,
        "ASSEMBLY": ModuleType.ASSEMBLY,
        "SNIPPET": ModuleType.SNIPPET,
    }.get(val)


__all__ = [
    "Assembly",
    "Module",
    "ModuleType",
    "Snippet",
    "UserStory",
    "is_module_file",
    "is_assembly_file",
    "is_snippet_file",
    "detect_type_from_filename",
    "detect_type_from_attribute",
]


def model_basename(path: Path) -> str:
    """Strip module prefix and `.adoc` extension from a filename.

    Returns the canonical "id stem" used for `[id="<stem>_{context}"]`.
    """
    name = path.stem
    for prefix in ("con-", "con_", "proc-", "proc_", "ref-", "ref_",
                   "assembly-", "assembly_", "snip-", "snip_"):
        if name.lower().startswith(prefix):
            return name[len(prefix):]
    return name


def to_dict(obj: Any) -> dict:
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    return dict(obj)
