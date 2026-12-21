"""DM-006. Build a level, uninterrupted stretch of boulevard in +Z facing coordinates."""

import io
import json
import os
import struct
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oneway3d"))
sys.dont_write_bytecode = True
os.chdir(HERE)
# geometry sets up the shared slope3d and highway3d module paths.
# isort: split
from geometry import (
    Random,
    V,
    X,
    Z,
    beam,
    box,
    cyl,
    export,
    lathe,
    mat,
    node,
    noise,
    np,
    palette,
    panel,
    photo,
    pi,
    pic,
    pose,
    ry,
    sheet,
    surface,
    tube,
)

# isort: split
from blocks import plasters, shop, storefronts
from pavement import cover, drains
from PIL import Image
from plants import branch_atlas, flower, hedge, tree
from roadbed import surfacing

# Outer through lane at X=0. The other carriageway is beyond the planted median.
layout = {
    "units": "m",
    "forward": "+Z",
    "up": "+Y",
    "left": "+X",
    "lanes": [0, -3.5],
    "oncoming": [-8.25, -11.75],
    "dash": {"paint": 4, "gap": 6, "centres": [-1.75, -10]},
    "parkSign": [8.95, 1.885, 1.34],
    "parkName": "あおば公園",
    "entranceZ": [3.45, 9.25],
    "bay": {"curbX": 5.65, "fullWidthZ": [-19, 16]},
    "length": 445,
}
rng = Random(606)


def curb(z):
    return np.interp(z, [-36, -19, 16, 33], [2.38, 5.65, 5.65, 2.38])


def streets():
    with node("Boulevard"):
        box("Cement", -5, -0.28, -25, 220, 0.428, 480, c=0.67)
        # Continuous UV set on the whole street, plus a separate aggregate normal map.
        x, z = np.meshgrid(np.linspace(-14.2, 5.71, 48), np.linspace(190, -255, 204))
        uv = np.stack([(x + 1.75) / 8, z / 24], 2)
        uv[:, :, 0] = np.where(x < -5.82, (-x - 6.5) / 8, uv[:, :, 0])
        surface("Asphalt", np.stack([x, x * 0, z], 2), uv, uv2=np.stack([x, z], 2) / 2.64)
        for center in layout["dash"]["centres"]:
            for k in range(-25, 19):
                sheet(
                    "Painted stripe",
                    (center, 0.0024, k * 10 + 0.4),
                    X * 0.15,
                    -Z * 4,
                    sub=(1, 4),
                    offset=(0.25, 0.18 * k),
                )
        for center in [-13.55, -6.36, -5.39]:
            sheet("Painted stripe", (center, 0.0026, -32.5), X * 0.149, -Z * 445, sub=(1, 222))
        # White outer edge follows the widened bay. No arrows, crossings or stop bars.
        z = np.linspace(190, -255, 891)
        surface("Painted stripe", [[[curb(a) + d, 0.0026, a] for d in [-0.69, -0.54]] for a in z])
        for z in [-157, -121, -83, -51, -27, -3.6, 14, 36, 61, 87]:
            cover(0.035, z)
            cover(-8.19, z + 3)
    for start in range(-255, 190, 25):
        end = min(190, start + 25)
        with node("Median_" + str(start)):
            box("Cement", -5.875, 0.051, (start + end) / 2, 0.623, 0.25, end - start, c=0.84)
            box("Block", -5.875, 0.162, (start + end) / 2, 0.421, 0.053, end - start, c=0.51)
            for j in range(start, end, 5):
                hedge(-5.875, 0.173, j + 2.45, 0.27, 4.92, 0.475, j + 461)
                cyl("Rail", -5.875, 0.359, j, 0.031, 0.441, 9)
                for d in [-0.036, 0.036]:
                    box("Stud", -5.875, 0.575, j + d, 0.106, 0.12, 0.018, 0.005)
        for s in [-1, 1]:
            with node(f"Walk_{s}_{start}"):
                zz = np.arange(end, start - 0.25, -0.5)
                rims = curb(zz) if s > 0 else zz * 0 - 14.15
                x = np.column_stack(
                    [rims + s * d for d in [0, 0.027, 0.185, 1.32, 2.36, 3.22, 3.55, 6.88, 18.4]]
                )
                z = np.broadcast_to(zz[:, None], x.shape)
                y = np.full_like(x, 0.127)
                y[:, 0] = 0.106
                surface("Sidewalk", np.stack([x, y, z], 2), np.stack([x, z], 2) / 3.04, rev=s < 0)
                surface("Cement", [[[v, h, a] for a, v in zip(zz, rims)] for h in [-0.012, 0.107]], rev=s < 0)
                if start > 110 or end < -182:
                    continue
                for j in range(start, end):
                    a = j + 0.5
                    edge = curb(a) if s > 0 else -14.15
                    slope = curb(j + 1) - curb(j) if s > 0 else 0
                    with pose((edge, 0, a), ry(np.arctan(slope))):
                        box(
                            "Cement",
                            s * 0.103,
                            0.107,
                            0,
                            0.154,
                            0.047,
                            0.993 * (1 + slope**2) ** 0.5,
                            c=rng.uniform(0.77, 1.03),
                        )
                        box(
                            "Cement",
                            -s * 0.156,
                            -0.017,
                            0,
                            0.31,
                            0.044,
                            0.994 * (1 + slope**2) ** 0.5,
                            c=rng.uniform(0.57, 0.78),
                        )
                        if j % 13 == 5:
                            drains(-s * 0.147, 0)
                        if j % 2 == 0:
                            box("Cement", s * 1.84, 0.119, 0, 3.29, 0.02, 0.01, c=0.48)
                        if s > 0 and -50 < a < 42:
                            for off in [-0.25, 0.25]:
                                box("Paint", 1.705, 0.13, off, 0.294, 0.012, 0.496, c="c59440")
                                for r in [-0.104, -0.035, 0.035, 0.104]:
                                    box("Paint", 1.705 + r, 0.139, off, 0.031, 0.009, 0.47, c="efc15f")


def streetlight(x, z, s):
    with node(f"Streetlight_{s}_{z}", (x, 0.13, z), ry(-s * pi / 2)):
        lathe("Iron", 0, 0, 0, [(0.156, 0), (0.145, 0.23), (0.096, 0.38), (0.068, 7.084), (0, 7.095)], 14)
        tube("Iron", [(0, 6.37, 0), (0, 6.787, 0.4), (0, 6.98, 0.86), (0, 6.966, 2.14)], 0.055)
        box("Zinc", 0, 6.949, 2.195, 0.48, 0.146, 1.025, 0.048)
        box("White", 0, 6.878, 2.252, 0.394, 0.024, 0.818, 0.012)
        cyl("Zinc", 0, 0.335, 0, 0.121, 0.057)
        cyl("Ivory", 0, 1.164, 0, 0.102, 0.055)


def blocks():
    storefronts()
    # Only the shop modules of DM-005. Street layout, setbacks and horizon are local.
    for s in [-1, 1]:
        x = 6.45 if s > 0 else -18.15
        for k in range(-14, 11):
            z = k * 12.4 + 0.5
            if s > 0 and abs(z) < 36:
                continue
            with node(f"Shop_{s}_{k}", (x, 0.126, z), ry(-s * pi / 2)):
                shop(
                    rng.uniform(10.98, 11.98),
                    rng.uniform(7.3, 9.4),
                    rng.choice([1, 2, 2, 3, 4]),
                    (k * 7 + 4 * s) % 12,
                    -10 < k < 6,
                )
        for i, z in enumerate(range(-167, 118, 11)):
            if s > 0 and -30 < z < 30:
                continue
            x = curb(z) + 0.866 if s > 0 else -15.03
            with node(f"Verge_{s}_{i}"):
                tree(x, 0.144, z, rng.uniform(5.69, 8.45), 882 + i + s * 41, 0.91, z < -28 or z > 30)
                box("Grate", x, 0.13, z, 1.16, 0.044, 2.02)
                for d in [-1, 1]:
                    box("Cement", x + d * 0.618, 0.168, z, 0.092, 0.122, 2.27)
                    box("Cement", x, 0.168, z + d * 1.084, 1.182, 0.122, 0.09)
                    hedge(x, 0.159, z + 0.72 * d, 0.73, 0.515, 0.49, i * 31 + d)
        for z in range(-165, 136, 33):
            if s > 0 and z == 0:
                continue
            streetlight(curb(z) + 0.44 if s > 0 else -14.65, z, s)
        with node("Horizon_" + str(s)):
            for k in range(-18, 14):
                for row in [0, 1]:
                    x = (20.9 if s > 0 else -32.7) + s * 17 * row
                    if s > 0 and abs(k) < 3:
                        x += 25
                    z = k * 12.41 + rng.uniform(-0.69, 0.69)
                    levels = rng.randint(2, 7)
                    h = levels * 3.07
                    with pose((x, 0, z), ry(-s * pi / 2)):
                        box("Plaster", 0, h * 0.5, 0, 11.51, h, 10.65, c=rng.choice(plasters))
                        box("Cement", 0, h, 0, 11.84, 0.327, 10.96)
                        box("Iron", 2, h + 0.59, 1, 3.4, 1.08, 2.57)
                        for j in range(levels):
                            y = 1.59 + j * 3.07
                            box("Tint", 0, y, 0, 11.543, 1.21, 10.67)
                            box("Rail", 0, y - 0.64, 0, 11.88, 0.17, 10.955)
                            for d in [-4.5, -1.5, 1.5, 4.5]:
                                box("Plaster", d, y, 5.36, 0.55, 1.48, 0.33, c=0.78)


def sign():
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", "aoba.svg", "-f", "image2pipe", "-vcodec", "png", "-"]
    )
    mat(
        "Aoba enamel",
        diff=pic("Aoba lettering", np.asarray(Image.open(io.BytesIO(data)).convert("RGB")), png=True),
        rough=0.46,
        em="ffffff",
        glow=0.21,
    )
    with node("AobaPark", layout["parkSign"], ry(-pi / 2 - 0.129)):
        box("OakDark", 0, 0, 0, 3.719, 1.067, 0.188, 0.048)
        box("Zinc", 0, 0, 0.088, 3.627, 0.968, 0.031, 0.012)
        box("Iron", 0, 0, 0.11, 3.583, 0.925, 0.029, 0.009)
        panel("Aoba enamel", 0, 0, 0.128, 3.544, 0.886)
        box("Grate", 0, 0.552, 0, 3.834, 0.091, 0.316, 0.023)
        for s in [-1, 1]:
            box("OakDark", 1.594 * s, -0.892, -0.083, 0.186, 1.853, 0.246, 0.014)
            box("Block", s * 1.594, -1.554, -0.088, 0.36, 0.436, 0.378, 0.025)
            box("Iron", s * 1.593, -1.317, -0.083, 0.217, 0.11, 0.276, 0.012)
            for y in [-0.387, 0.387]:
                with pose((s * 1.732, y, 0.128), ry(pi / 2)):
                    box("Zinc", 0.002, 0, 0, 0.018, 0.032, 0.032, 0.008)


def bench(x, z, yaw):
    with pose((x, 0.128, z), ry(yaw)):
        for s in [-1, 1]:
            box("Iron", 0.705 * s, 0.214, 0, 0.085, 0.429, 0.331, 0.023)
            box("Iron", 0.705 * s, 0.021, 0, 0.162, 0.042, 0.424, 0.012)
            tube(
                "Iron",
                [(s * 0.705, 0.438, 0.22), (s * 0.705, 0.438, -0.23), (s * 0.705, 0.867, -0.333)],
                0.038,
            )
            tube(
                "Iron", [(s * 0.705, 0.423, 0.14), (s * 0.705, 0.624, 0.14), (s * 0.705, 0.624, -0.29)], 0.024
            )
        for i in range(5):
            box("OakDark", 0, 0.464, (i - 2) * 0.101, 1.918, 0.057, 0.088, 0.012)
        for i in range(3):
            box("OakDark", 0, 0.618 + 0.108 * i, -0.233 - 0.027 * i, 1.9, 0.094, 0.045, 0.009)


def play_area():
    # Unoccupied swing frame and timber play tower, well inside the park.
    with node("Swings", (18, 0.14, 1.6), ry(-1.24)):
        for s in [-1, 1]:
            for dz in [-1.28, 1.28]:
                beam("Paint", (s * 2, 0, dz), (s * 1.72, 2.94, 0), 0.119, c="2b8a90")
            beam("Paint", (s * 1.94, 0.87, -0.914), (s * 1.94, 0.87, 0.914), 0.093, c="2b8a90")
            for dx in [-0.32, 0.32]:
                tube("Zinc", [(s * 0.834 + dx, 2.86, 0), (s * 0.834 + dx, 0.449, 0)], 0.015)
            box("Paint", s * 0.834, 0.432, 0, 0.691, 0.069, 0.271, 0.022, c="d57438")
        beam("Paint", (-1.96, 2.902, 0), (1.96, 2.902, 0), 0.16, c="e8ae34")
    with node("Slide", (22, 0.14, 11.63), ry(-1.05)):
        for a in [-1, 1]:
            for b in [-1, 1]:
                cyl("OakDark", a * 0.679, 1.488, b * 0.679, 0.085, 2.976)
            box("Paint", a * 0.68, 2.18, 0, 0.104, 0.71, 1.44, 0.031, c="318277")
            tube(
                "Paint",
                [
                    (a * 0.415, 1.94, 0.616),
                    (a * 0.415, 1.696, 1.188),
                    (a * 0.415, 0.422, 3.18),
                    (a * 0.415, 0.372, 3.85),
                ],
                0.116,
                c="e98930",
            )
            beam("Iron", (a * 0.421, 0, -1.87), (a * 0.421, 1.757, -0.562), 0.096)
        for k in range(6):
            box("Paint", 0, 0.224 + 0.285 * k, -1.687 + 0.205 * k, 0.853, 0.051, 0.21, c="d18b3a")
        box("OakDark", 0, 1.689, 0, 1.44, 0.137, 1.48)
        lathe("Paint", 0, 0, 0, [(1.209, 2.921), (1.226, 2.992), (0.054, 3.876)], 8, c="b75740")
        for x in [-0.421, 0, 0.421]:
            tube("Metal", [(x, 1.7, 0.646), (x, 1.506, 1.188), (x, 0.243, 3.18), (x, 0.208, 3.85)], 0.021)
        surface(
            "Zinc",
            [
                [[x, y, z] for x in [-0.4, 0.4]]
                for y, z in [(1.71, 0.644), (1.525, 1.188), (0.259, 3.18), (0.215, 3.85)]
            ],
            rev=True,
        )


def park():
    g = np.random.default_rng(668)
    values = 132 + noise(g, 768, 768, 71) * 12 + noise(g, 768, 768, 16) * 8 + g.normal(0, 18, (768, 768))
    mat("Lawn", diff=pic("Clover", values[:, :, None] * V([0.784, 1.067, 0.446])), tile=4.2)
    mat("Green rail", "35594d", 0.45, 0.38)
    with node("Garden"):
        box("Lawn", 25.56, 0.043, 0, 33.31, 0.188, 65, step=1.85)
        box("Cement", 25.61, 0.099, 6.35, 33.573, 0.089, 5.79, c="ead7b4", step=1.51)
        for z in np.arange(3.52, 9.3, 0.332):
            box("Cement", 11.566, 0.143, z, 5.325, 0.005, 0.015, c=0.49)
        for s in [-1, 1]:
            z = 6.35 + s * 3.02
            box("Block", 9.312, 0.794, z, 0.827, 1.398, 0.863, 0.026)
            box("Cement", 9.312, 1.527, z, 0.926, 0.115, 0.938, 0.027)
            box("Green rail", 9.312, 1.621, z, 0.383, 0.087, 0.387, 0.013)
            box("Lamp", 9.312, 1.8, z, 0.286, 0.34, 0.281, 0.015)
            box("Green rail", 9.312, 1.991, z, 0.381, 0.067, 0.382, 0.014)
            # Curved staggered steel gates and small reflectors.
            for x, offset in [(9.925, 1.934), (11.31, 0.411)]:
                a = 6.35 + s * offset
                tube(
                    "Green rail",
                    [
                        (x, 0.13, a - 0.594),
                        (x, 0.876, a - 0.594),
                        (x, 0.981, a - 0.51),
                        (x, 1.019, a - 0.426),
                        (x, 1.019, a + 0.426),
                        (x, 0.981, a + 0.51),
                        (x, 0.876, a + 0.594),
                        (x, 0.13, a + 0.594),
                    ],
                    0.044,
                    12,
                )
                cyl("Stud", x, 0.794, a - 0.594, 0.046, 0.056)
                cyl("Stud", x, 0.794, a + 0.594, 0.046, 0.056)
            box("Block", 11, 0.197, z, 4.074, 0.178, 0.196, 0.012)
            bench(16.88, z + s * 0.352, pi if s > 0 else 0)
        for a, b in [(-32, 2.92), (9.77, 32)]:
            box("Block", 9.477, 0.248, (a + b) / 2, 0.36, 0.299, b - a)
            for z in np.arange(a, b, 1.77):
                cyl("Green rail", 9.455, 0.793, z, 0.048, 0.917, 10)
                cyl("Zinc", 9.455, 1.24, z, 0.055, 0.052, 10)
            for h in [0.578, 0.99, 1.145]:
                tube("Green rail", [(9.455, h, a), (9.455, h, b)], 0.029)
            for z in np.arange(a, b - 1.2, 1.345):
                hedge(9.859, 0.172, z + 0.63, 0.76, 1.33, 1.01, rng.randrange(3313))
        for i in range(165):
            z = rng.choice([rng.uniform(-10, 2.67), rng.uniform(9.93, 15.45)])
            flower(
                [rng.uniform(9.125, 9.39), rng.uniform(0.531, 0.798), z],
                rng,
                rng.choice(["fff5c9", "fb9585", "eb7497"]),
            )
    for row, x in enumerate([11.98, 16.27, 21.87, 27.45, 34.23, 40.25]):
        for i, z in enumerate(np.arange(-30, 33, 6.3)):
            if 2 < z < 10 or (row in (1, 2) and -3 < z < 13):
                continue
            with node(f"ParkTree_{row}_{i}"):
                tree(
                    x + rng.uniform(-1.1, 1.1),
                    0.163,
                    z + rng.uniform(-1.4, 1.4),
                    rng.uniform(6.24, 10.66),
                    842 + row * 26 + i,
                    1.16,
                    row > 1 or abs(z) > 16,
                )
    sign()
    play_area()


def main():
    Path(".tmp").mkdir(exist_ok=True)
    Path("out").mkdir(exist_ok=True)
    palette()
    photo("Brick", "brick_wall_09", 2.77, "fff9ee", 0.48, 1024)
    surfacing()
    branch_atlas()
    streets()
    blocks()
    park()
    with redirect_stdout(io.StringIO()):
        export(".tmp/aori.glb", 0 if "--draft" in sys.argv else 32)
    data = Path(".tmp/aori.glb").read_bytes()
    end = 20 + int.from_bytes(data[12:16], "little")
    doc = json.loads(data[20:end])
    doc["asset"]["generator"] = "DM-006 / Aoba Park"
    doc["nodes"][0]["extras"] = layout
    js = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    out = Path("out/aori.glb")
    out.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, 20 + len(js) + len(data) - end, len(js), 0x4E4F534A)
        + js
        + data[end:]
    )
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
