"""Reuse the cars3d swept wheel test and preserve results next to the wagon."""

import json
import os
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0, str(here.parent / "cars3d"))
from verify import test

if __name__ == "__main__":
    name = "galmom_wagon"
    result = test(name, verbose=True)
    Path("out/geometry_checks.json").write_text(json.dumps({name: result}, indent=2) + "\n")
