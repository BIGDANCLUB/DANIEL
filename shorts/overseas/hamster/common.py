"""Keep DH-001 imports and its data separate from the new episode."""

import os, sys
from pathlib import Path
from contextlib import contextmanager
from math import pi, cos, sin, sqrt
import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
DH = HERE.parent / "doghouse"
WORK = HERE.parents[2] / "_work/overseas/hamster"
LOOK = WORK / "look"
OUT = WORK.parent / "out"
for folder in (LOOK, OUT, WORK / "voice"):
    folder.mkdir(exist_ok=True, parents=True)
sys.path.insert(0, str(DH))
from look import Camera, Scene, vec, I, rx, ry, rz, unit, globe, LIGHT
from dog import Skin, surface, dog, pose
from captions import Captions
from sheets import title, CREAM, TEAL

LIGHT["lamp"] = (
    "4d618e",
    "acafd5",
    (-0.52, -0.85, 1.35),
    (0.97, 0.95, 1),
    (0.58, 0.62, 0.8),
    2.0,
    0.1,
)
LIGHT["cool"] = (
    "3c5084",
    "9aaed4",
    (-0.64, -0.6, 1.1),
    (0.85, 0.91, 1),
    (0.52, 0.58, 0.77),
    2.0,
    0.1,
)


@contextmanager
def at(sc, p, R=I, size=1):
    o, T = sc.origin, sc.transform
    sc.origin = o + T @ p
    sc.transform = T @ R * size
    try:
        yield
    finally:
        sc.origin, sc.transform = o, T


def ease(f, a=0, b=1):
    k = max(0, min(1, (f - a) / (b - a)))
    return k * k * (3 - 2 * k)
