"""Paths and local dependencies for GF-008."""

from pathlib import Path
import os, sys

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/goldfish"
LOOK = W / "look"
OUT = W.parent / "out"
V2 = W.parent / "goldfish_v2"
FRAMES = V2 / "frames_gf"
for folder in (LOOK, OUT, FRAMES, W / "voice"):
    folder.mkdir(exist_ok=True, parents=True)
os.environ["TMPDIR"] = str(V2)
for other in ("birdhouse", "doghouse", "catshelter", "hamster", "rabbit"):
    sys.path.append(str(HERE.parent / other))
