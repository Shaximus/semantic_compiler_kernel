"""Registry package.

Only ``buildcraft`` is live: it is re-exported below and imported by the
translation layer and the expansion router. The remaining modules — terms,
rules, negative_samples, isomorphism_table, cosmological_constants,
universal_departments — are frozen V3.5.0 reference snapshots with no
production importers; see the status note in universal_departments.py. The
compiler's single source for fractal translations is
translation.fractal.UNIVERSAL_ISOMORPHISM. Do not wire reference modules
into runtime code without a deliberate change plus tests (guarded by
tests/test_buildcraft_isomorphism.py).
"""

from semantic_compiler.registry.buildcraft import (
    BUILDCRAFT_MAPPINGS,
    BuildcraftMapping,
    get_buildcraft_mapping,
)

__all__ = [
    "BUILDCRAFT_MAPPINGS",
    "BuildcraftMapping",
    "get_buildcraft_mapping",
]
