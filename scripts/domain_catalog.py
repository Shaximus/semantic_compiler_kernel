#!/usr/bin/env python3
"""Run the review catalog from a checkout without requiring an editable install."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "expansion/domain_catalog.py"), run_name="__main__")
