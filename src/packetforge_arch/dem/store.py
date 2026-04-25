"""YAML-backed DEM repository.

Each element lives in a single YAML file under ``arch/dem/<kind>/<id>.yaml``.
Reads are eager (the directory is walked once and elements indexed by id);
writes use a temp-file + atomic rename to give ACID-style durability.
"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import yaml

from .models import DEMElement, parse_element


def _kind_dir(kind: str) -> str:
    """Map element kind ('Requirement') to subdir name ('requirement')."""
    out = []
    for i, c in enumerate(kind):
        if c.isupper() and i > 0:
            out.append("_")
        out.append(c.lower())
    return "".join(out)


class DEMStore:
    """Walk a DEM directory and load every YAML file as a typed element."""

    def __init__(self, root: str | os.PathLike[str]):
        self.root = Path(root)
        self._elements: dict[str, DEMElement] = {}
        self._loaded = False

    # -- loading -----------------------------------------------------------

    def load(self) -> None:
        self._elements.clear()
        if not self.root.exists():
            self._loaded = True
            return
        for path in sorted(self.root.rglob("*.yaml")):
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            if isinstance(data, list):
                items = data
            else:
                items = [data]
            for item in items:
                if not isinstance(item, dict) or "kind" not in item:
                    continue
                item.setdefault("source_file", str(path.relative_to(self.root)))
                element = parse_element(item)
                if element.id in self._elements:
                    raise ValueError(
                        f"duplicate element id {element.id!r} in {path} "
                        f"(also defined in {self._elements[element.id].source_file})"
                    )
                self._elements[element.id] = element
        self._loaded = True

    def _ensure_loaded(self) -> None:
        if not self._loaded:
            self.load()

    # -- queries -----------------------------------------------------------

    def get(self, element_id: str) -> DEMElement | None:
        self._ensure_loaded()
        return self._elements.get(element_id)

    def all(self) -> Iterator[DEMElement]:
        self._ensure_loaded()
        yield from self._elements.values()

    def by_kind(self, kind: str) -> list[DEMElement]:
        self._ensure_loaded()
        return [e for e in self._elements.values() if e.kind == kind]

    def __len__(self) -> int:
        self._ensure_loaded()
        return len(self._elements)

    def __contains__(self, element_id: str) -> bool:
        self._ensure_loaded()
        return element_id in self._elements

    def __iter__(self) -> Iterator[DEMElement]:
        return self.all()

    # -- writes ------------------------------------------------------------

    def write(self, element: DEMElement, *, overwrite: bool = True) -> Path:
        sub = _kind_dir(element.kind)
        target_dir = self.root / sub
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f"{element.id}.yaml"
        if target.exists() and not overwrite:
            raise FileExistsError(target)
        payload: dict[str, Any] = element.model_dump(mode="json", exclude_none=False)
        # Atomic write: temp + rename.
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=str(target_dir),
            prefix=f".{element.id}.",
            suffix=".yaml.tmp",
            delete=False,
        ) as tmp:
            yaml.safe_dump(payload, tmp, sort_keys=False, allow_unicode=True)
            tmp_path = Path(tmp.name)
        os.replace(tmp_path, target)
        # refresh in-memory copy
        self._ensure_loaded()
        self._elements[element.id] = element
        return target

    def write_many(self, elements: Iterable[DEMElement], *, overwrite: bool = True) -> list[Path]:
        return [self.write(e, overwrite=overwrite) for e in elements]

    # -- helpers -----------------------------------------------------------

    def init_layout(self) -> list[Path]:
        """Create empty kind subdirectories with a README placeholder."""
        kinds = [
            "stakeholder",
            "requirement",
            "logical_subsystem",
            "system_function",
            "interface",
            "interface_control_document",
            "physical_element",
            "deployment_node",
            "signal",
            "software_component",
            "network_zone",
            "network_boundary_control",
            "communication_protocol",
            "hazard",
            "risk_control",
            "safety_function",
            "state_machine_model",
            "test_case",
            "test_procedure",
            "acceptance_criteria",
            "verification_event",
            "configuration_item",
        ]
        created: list[Path] = []
        for k in kinds:
            d = self.root / k
            d.mkdir(parents=True, exist_ok=True)
            keep = d / ".gitkeep"
            if not keep.exists():
                keep.write_text("", encoding="utf-8")
                created.append(keep)
        readme = self.root / "README.md"
        if not readme.exists():
            readme.write_text(
                "# DEM\n\nThis directory is the Domain Engineering Model — single source of truth.\n"
                "Run `packetforge arch validate` to check it.\n",
                encoding="utf-8",
            )
            created.append(readme)
        return created


__all__ = ["DEMStore"]
