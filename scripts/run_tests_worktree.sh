#!/usr/bin/env bash
# Run the kernel test suite against THIS worktree, neutralizing the main venv's
# editable finder. Test-harness only; mutates nothing persistent.
#
# The main checkout's editable install contributes an `_EditableFinder` to
# sys.meta_path that maps `semantic_compiler` (and its immediate children) to
# the MAIN checkout. Without neutralization, tests run here silently test
# main-repo code. This script (a) drops that finder, (b) installs a finder
# that resolves `semantic_compiler` to this worktree's own __init__.py, and
# (c) refuses to run pytest unless the resolution verifiably lands in the
# worktree.
set -u
WT="$(cd "$(dirname "$0")/.." && pwd)"
PY=/home/shax/Apps/semantic_compiler/.venv/bin/python
cd "$WT"
SCK_WT="$WT" "$PY" - "$@" <<'EOF'
import importlib.abc
import importlib.util
import os
import sys

wt = os.path.realpath(os.environ["SCK_WT"])


class _WorktreeFinder(importlib.abc.MetaPathFinder):
    """Resolve the top-level `semantic_compiler` package to this worktree.

    Submodules resolve through the package's own ``__path__`` (set to the
    worktree), so no module from the main checkout can be imported.
    """

    def find_spec(self, fullname, path=None, target=None):
        if fullname != "semantic_compiler":
            return None
        return importlib.util.spec_from_file_location(
            fullname,
            os.path.join(wt, "__init__.py"),
            submodule_search_locations=[wt],
        )


# Drop the main venv's editable-install finder(s). The lowercase match matters:
# the setuptools finder class is named `_EditableFinder`, and it is appended to
# sys.meta_path as the class itself (type(f).__module__ is "builtins").
sys.meta_path = [
    f for f in sys.meta_path
    if 'editable' not in getattr(type(f), '__module__', '').lower()
    and 'editable' not in getattr(f, '__name__', '').lower()
]
sys.meta_path.insert(0, _WorktreeFinder())
sys.path.insert(0, wt)

import semantic_compiler

if not os.path.realpath(semantic_compiler.__file__).startswith(wt + os.sep):
    raise SystemExit(f"BOOTSTRAP FAILED: resolving {semantic_compiler.__file__}")

import pytest

raise SystemExit(pytest.main(sys.argv[1:]))
EOF