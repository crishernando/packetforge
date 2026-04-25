"""packetforge_modular_docs — Red Hat-style modular documentation tooling.

Provides a parser, validator, linter, assembler, recomposer, and CLI for
modules (concept/procedure/reference/snippet) and assemblies, conformant
with the Red Hat Modular Documentation specification.
"""
from packetforge_modular_docs.models import (
    Assembly,
    Module,
    ModuleType,
    Snippet,
    UserStory,
)

__all__ = ["Assembly", "Module", "ModuleType", "Snippet", "UserStory"]
__version__ = "0.1.0"
