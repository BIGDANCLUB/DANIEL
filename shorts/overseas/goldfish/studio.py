"""Paths and local dependencies for GF-008."""

from pathlib import Path
import os, sys

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/goldfish"
LOOK = W / "look"
OUT = W.parent / "out"
FRAMES = W.parent / "frames_gf"
for folder in (LOOK, OUT, FRAMES, W / "voice"):
    folder.mkdir(exist_ok=True, parents=True)
os.environ["TMPDIR"] = str(W)
for other in ("birdhouse", "doghouse", "catshelter", "hamster", "rabbit"):
    sys.path.append(str(HERE.parent / other))
