"""Artifact generators."""

from __future__ import annotations

from .aas import generate_aas_submodels
from .add import generate_add
from .adoc import render_adoc
from .hazard_log import generate_hazard_log
from .icd import generate_icds
from .markdown import render_markdown
from .n_squared import build_n_squared
from .rtm import build_rtm, generate_rtm
from .signal_list import generate_signal_list
from .srs import generate_srs
from .statecharts import generate_statecharts
from .zone_conduit import build_sl_matrix, build_zone_conduit_diagram, generate_zone_conduit

# Generation-mode registry: mode per artifact id.
from ..dem.enums import GenerationMode

GENERATION_MODES: dict[str, GenerationMode] = {
    "add": GenerationMode.HUMAN_AUTHORED_DEM_TRACED,
    "srs": GenerationMode.TEMPLATE_PLUS_DEM,
    "icd": GenerationMode.TEMPLATE_PLUS_DEM,
    "n_squared": GenerationMode.AUTOMATED,
    "rtm": GenerationMode.AUTOMATED,
    "signal_list": GenerationMode.AUTOMATED,
    "aas": GenerationMode.AUTOMATED,
    "hazard_log": GenerationMode.AUTOMATED,
    "zone_conduit": GenerationMode.AUTOMATED,
    "statecharts": GenerationMode.AUTOMATED,
}

__all__ = [
    "GENERATION_MODES",
    "render_markdown",
    "render_adoc",
    "generate_add",
    "generate_srs",
    "generate_icds",
    "generate_rtm",
    "build_rtm",
    "build_n_squared",
    "generate_signal_list",
    "generate_aas_submodels",
    "generate_hazard_log",
    "generate_zone_conduit",
    "build_zone_conduit_diagram",
    "build_sl_matrix",
    "generate_statecharts",
]
