"""packetforge-arch: ISO/IEC/IEEE 42010:2022 Architecture Description Extension.

Engineers specify discrete-automation production cells via a single Domain
Engineering Model (DEM); viewpoint artifacts, change-impact zones, and gate
validators are derived programmatically.

Top-level subpackages
---------------------
* :mod:`packetforge_arch.dem`         — Pydantic v2 element models, repository, validation.
* :mod:`packetforge_arch.viewpoints`  — Ten ISO 42010 viewpoints.
* :mod:`packetforge_arch.generators`  — Artifact generators (ADD, SRS, ICDs, RTM, AAS, ...).
* :mod:`packetforge_arch.shacl`       — SHACL shapes + pyshacl runner.
* :mod:`packetforge_arch.gates`       — Gate validators (PDR, CDR, FAT, SAT).
* :mod:`packetforge_arch.changes`     — Four-zone change-impact engine.
* :mod:`packetforge_arch.standards`   — Standards registry and compliance maps.
* :mod:`packetforge_arch.cli`         — Click subcommand group ``packetforge arch ...``.
"""

from __future__ import annotations

__version__ = "0.1.0"

__all__ = ["__version__"]
