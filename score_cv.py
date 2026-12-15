#!/usr/bin/env python3
"""Clone entry point for plugins/cvkit/score_cv.py, where the toolchain lives. Same arguments."""

import runpy
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent / "plugins" / "cvkit"
sys.path.insert(0, str(PLUGIN))
runpy.run_path(str(PLUGIN / "score_cv.py"), run_name="__main__")
