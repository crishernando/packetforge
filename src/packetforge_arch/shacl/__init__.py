"""SHACL shape catalogue + pyshacl runner."""

from .runner import GateShapeResult, ShaclResult, dem_to_rdf, run_shacl

__all__ = ["GateShapeResult", "ShaclResult", "dem_to_rdf", "run_shacl"]
