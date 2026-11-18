"""Repository paths. Every module reads and writes through these, never through the working directory.

VAR_ROOT overrides the root, so the tests can run the whole pipeline on a temporary copy of `data/`.
"""
import os
from pathlib import Path

ROOT = Path(os.environ.get("VAR_ROOT") or Path(__file__).resolve().parents[2])
DATA = ROOT / "data"
OUTPUT = ROOT / "output"
SUPPLEMENTS = ROOT / "supplements"
FIGURES = ROOT / "figures"
