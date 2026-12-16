"""DM-003. All generated files stay in slope3d. Metres, Y up, travel towards +Z."""

import json
import math
import struct
import sys
from math import atan2, cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "highway3d"))
from common import cv2, noise, original, photo, pic
from mesh import (
    S,
    V,
    X,
    Y,
    Z,
    add,
    beam,
    bez,
    box,
    circle,
    cyl,
    ell,
    export,
    lathe,
    mat,
    mix,
    node,
    panel,
    pose,
    quad,
    rgb,
    rx,
    ry,
    sheet,
    surface,
    torus,
    tube,
    unit,
)

__all__ = [
    "EASE",
    "GRADE",
    "LANE",
    "RAIL",
    "STOP",
    "Random",
    "S",
    "V",
    "X",
    "Y",
    "Z",
    "add",
    "atan2",
    "beam",
    "bez",
    "box",
    "circle",
    "cos",
    "cv2",
    "cyl",
    "ell",
    "lathe",
    "level",
    "mat",
    "math",
    "mix",
    "node",
    "noise",
    "np",
    "original",
    "palette",
    "panel",
    "pi",
    "pic",
    "pose",
    "quad",
    "rgb",
    "rx",
    "ry",
    "save_asset",
    "sheet",
    "sin",
    "surface",
    "tau",
    "torus",
    "tube",
    "unit",
]

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
(HERE / ".tmp").mkdir(exist_ok=True)
GRADE = 0.075
EASE = 6.0
LANE = 1.75
RAIL = 7.94
STOP = -6.4


def level(z):
    """The last six metres are a vertical curve tangent to both decks."""
    u = np.maximum(0.0, -np.asarray(z))
    return GRADE * np.where(u < EASE, u * u / (2 * EASE), u - EASE / 2)


def save_asset(name, samples, info):
    tmp = HERE / ".tmp" / name
    tmp.mkdir(exist_ok=True)
    file = name + ".glb"
    export(tmp / file, samples)
    b = (tmp / file).read_bytes()
    end = 20 + int.from_bytes(b[12:16], "little")
    doc = json.loads(b[20:end])
    doc["asset"]["generator"] = "DM-003 / slope3d + town3d mesh"
    doc["nodes"][0]["extras"] = info
    data = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    data += b" " * (-len(data) % 4)
    (OUT / file).write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, 20 + len(data) + len(b) - end, len(data), 0x4E4F534A)
        + data
        + b[end:]
    )
    S.reset()


def palette():
    for name, source, coverage, tint, strength, size in [
        ("Cement", "concrete_floor_01", 2.75, "eeece7", 0.4, 1024),
        ("Block", "concrete_block_wall", 3.19, "dbd7cc", 0.7, 1024),
        ("Plaster", "white_plaster_02", 2.4, "ffffff", 0.52, 512),
        ("Roof", "grey_roof_tiles", 2.93, "c6cdda", 0.9, 1024),
        ("Bark", "japanese_zelkova_bark", 1.73, "c5b59b", 0.65, 512),
        ("OakDark", "oak_wood_planks", 2.12, "815539", 0.47, 512),
    ]:
        photo(name, source, coverage, tint, strength, size)
    # Neutral concrete instead of the source's dark brown gravel. Retain pores and exposed grains.
    for name, source, mean, contrast, size in [
        ("Cement", "concrete_floor_01", [165, 164, 157], 0.52, 1024),
        ("Plaster", "white_plaster_02", [223, 223, 218], 0.55, 512),
        ("Block", "concrete_block_wall", [158, 156, 149], 0.96, 1024),
    ]:
        g = original(source, size=size).mean(2)
        pic(name, (g - g.mean())[:, :, None] * contrast + mean, quality=92)
    S.materials["Cement"]["normalTexture"]["scale"] = 0.24
    for name, tint, rough, metal in [
        ("Metal", "fafafd", 0.35, 0.36),
        ("Grate", "434746", 0.53, 0.39),
        ("Zinc", "929996", 0.39, 0.47),
        ("Iron", "2f3338", 0.49, 0.5),
        ("Rail", "f2f0df", 0.36, 0.24),
        ("Paint", "ffffff", 0.43, 0.14),
        ("Nickel", "c9d4db", 0.067, 1.0),
        ("Rubber", "25252a", 0.86, 0),
        ("Black", "1e2022", 0.68, 0.035),
        ("White", "e7e7de", 0.46, 0.03),
        ("Ivory", "bbbcb5", 0.29, 0.05),
        ("Trim", "443732", 0.39, 0.21),
        ("Tint", "476577", 0.122, 0.62),
        ("Pole", "678da1", 0.64, 0.03),
        ("Caution", "f89627", 0.46, 0.1),
        ("Tar", "393739", 0.83, 0.05),
    ]:
        mat(name, tint, rough, metal)
    mat("Stud", "ff8c0a", 0.28, 0.27, em="ff7805", glow=0.35)
