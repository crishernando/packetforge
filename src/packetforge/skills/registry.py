"""In-memory skill registry, populated from a directory of YAML files."""

from __future__ import annotations

from pathlib import Path

import yaml

from packetforge.skills.models import Skill


class SkillRegistry:
    """Thread-safe-enough single-process registry of skills.

    The gateway constructs one of these at startup. Tests pass an empty
    registry or one constructed from in-memory dicts.
    """

    def __init__(self) -> None:
        self._skills: dict[str, Skill] = {}

    # ------------------------------------------------------------------ #
    # construction helpers
    # ------------------------------------------------------------------ #

    @classmethod
    def from_directory(cls, directory: str | Path) -> SkillRegistry:
        registry = cls()
        directory = Path(directory)
        if not directory.exists():
            return registry
        for path in sorted(directory.glob("*.yaml")):
            data = yaml.safe_load(path.read_text())
            if data is None:
                continue
            registry.register(Skill.model_validate(data))
        return registry

    @classmethod
    def from_dicts(cls, dicts: list[dict]) -> SkillRegistry:
        registry = cls()
        for d in dicts:
            registry.register(Skill.model_validate(d))
        return registry

    # ------------------------------------------------------------------ #
    # ops
    # ------------------------------------------------------------------ #

    def register(self, skill: Skill) -> None:
        self._skills[skill.name] = skill

    def get(self, name: str) -> Skill | None:
        return self._skills.get(name)

    def names(self) -> list[str]:
        return sorted(self._skills.keys())

    def __len__(self) -> int:
        return len(self._skills)

    def __contains__(self, name: object) -> bool:
        return isinstance(name, str) and name in self._skills
