"""DM-021. Run with python3 (Blender bpy). All geometry uses metres, Y up.
Blender makes the milled housings, rounded signs, boom and hand props.
Use the town3d packer for the metre-based hierarchy, PBR materials and AO.
"""

import json
import os
import struct
import sys
from functools import lru_cache
from itertools import pairwise
from math import cos, pi, sin
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
TOWN = HERE.parent / "town3d"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
os.chdir(HERE)
sys.dont_write_bytecode = True
sys.path[:0] = [str(TOWN), str(TOWN / ".cache/packages")]
os.environ["TMPDIR"] = str(HERE / ".tmp")
Path(".tmp").mkdir(exist_ok=True)
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import bpy  # isort: skip
import bmesh
import numpy as np
from finish import image
from mesh import (
    V,
    add,
    box,
    cyl,
    export,
    mat,
    node,
    panel,
    plane,
    pose,
    rx,
    ry,
    surface,
    tube,
)
from PIL import Image, ImageDraw, ImageFont
from plants import branch_atlas, hedge, tree

rng = Random(2104)
NAVY, BLUE, GOLD = "113251", "0562a3", "ffb717"
WHITE, RED, INK, STEEL = "f5f6ed", "dc2335", "172532", "a4b3bb"
GREEN = "00995b"
HALF = pi / 2


@lru_cache(None)
def milled(w, h, d, r):
    """Bevel a solid in Blender, sampling split normals for the shared mesh batches."""
    mesh = bpy.data.meshes.new("Housing")
    bm = bmesh.new()
    verts = bmesh.ops.create_cube(bm, size=1)["verts"]
    bmesh.ops.scale(bm, vec=(w, h, d), verts=verts)
    bmesh.ops.bevel(
        bm, geom=list(bm.edges), offset=min(r, 0.48 * min(w, h, d)), segments=4, profile=0.5, affect="EDGES"
    )
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.calc_loop_triangles()
    p = V([v.co[:] for v in mesh.vertices])
    n = V([v.normal[:] for v in mesh.vertices])
    # Flat faces keep their highlights right up to the fillet.
    flat = np.isclose(np.abs(p), V([w, h, d]) / 2, atol=1e-7)
    n[flat.any(1)] = (np.sign(p) * flat)[flat.any(1)]
    faces = np.array([t.vertices[:] for t in mesh.loop_triangles])
    bpy.data.meshes.remove(mesh)
    return p, n, faces


def shell(x, y, z, w, h, d, r, col, m="Enamel"):
    p, n, f = milled(w, h, d, r)
    add(m, p + [x, y, z], n, f, c=col)


def paint(x, y, z, w, h, d, c, b=0):
    box("Enamel", x, y, z, w, h, d, b, c=c)


def metal(x, y, z, w, h, d, c=STEEL, b=0):
    box("Alloy", x, y, z, w, h, d, b, c=c)


def disk(x, y, z, r, d, c, m="Enamel", n=24):
    with pose((x, y, z), rx(HALF)):
        cyl(m, 0, 0, 0, r, d, n, c=c)


def colors():
    mat("Enamel", rough=0.43, metal=0.06)
    mat("Alloy", rough=0.32, metal=0.55)
    mat("Pane", rough=0.19, metal=0.37)
    mat("Plaster", rough=0.86)
    mat("Lamp", "fffde9", em="fffde9", glow=0.6)
    mat("LED", "83ffd0", em="18ff91", glow=1.4)
    mat("Record", "ff4a2b", em="ff200c", glow=1.8)
    mat("Paper", WHITE, rough=0.82, ao=0)
    mat("Bark", "625443", rough=0.92)

    # Read the repository's local CC0 files directly. No downloads.
    def tile(stem, size, mean, contrast):
        a = Image.open(TOWN / ".cache/polyhaven" / (stem + ".jpg")).convert("RGB").resize((size, size))
        t = np.asarray(a, dtype="f")
        return image(stem, np.clip((t - t.mean((0, 1))) * contrast + mean, 0, 255), 91)

    mat(
        "Asphalt",
        rough=0.91,
        diff=tile("clean_asphalt_diff_2k", 1024, [92, 94, 99], 0.94),
        nor=tile("clean_asphalt_nor_gl_2k", 1024, [128, 128, 247], 0.8),
        strength=0.53,
        tile=5,
        ao=0.52,
    )
    mat("Cement", rough=0.81, diff=tile("concrete_floor_01_diff_1k", 768, [184, 182, 173], 0.74), tile=2.6)
    mat("Stripe", rough=0.89, diff=tile("asphalt_02_diff_1k", 512, [232, 230, 221], 0.49), cast=False)
    branch_atlas()


# Printed faces use the Japanese (index 0) font in the Noto collection.
@lru_cache(None)
def font(size, weight="Black"):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-" + weight + ".ttc", size, index=0)


class Print:
    def __init__(self, w, h, bg=WHITE):
        self.im = Image.new("RGBA" if bg is None else "RGB", (w, h), None if bg is None else "#" + bg)
        self.d = ImageDraw.Draw(self.im)

    def rect(self, x, y, w, h, c, r=0):
        self.d.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=r, fill="#" + c)

    def text(self, x, y, s, size, c=INK, weight="Black", limit=None):
        f = font(size, weight)
        while limit and f.getlength(s) > limit:
            size -= 1
            f = font(size, weight)
        l, t, r, b = self.d.textbbox((0, 0), s, font=f)
        self.d.text((round(x - (r + l) / 2), round(y - (b + t) / 2)), s, font=f, fill="#" + c)

    def save(self, name, lit=False):
        mask = self.im.mode == "RGBA"
        mat(
            name,
            diff=image(name, self.im, alpha=True),
            rough=0.58,
            ao=0,
            cut=0.42 if mask else 0,
            em="aaaaaa" if lit else None,
            cast=False,
        )


def label(name, s, bg, fg, w=640, h=152):
    a = Print(w, h, bg)
    a.text(w / 2, h / 2, s, int(h * 0.79), fg, limit=w * 0.93)
    a.save(name)


def graphics():
    a = Print(1200, 900, GOLD)
    a.rect(0, 0, 1200, 289, NAVY)
    a.text(600, 146, "24時間", 227, WHITE)
    a.rect(54, 344, 312, 156, RED, 24)
    a.text(210, 422, "1回", 116, WHITE)
    a.text(500, 669, "400", 490, NAVY, limit=926)
    a.text(1049, 753, "円", 184, NAVY)
    a.save("RatePrint")
    a = Print(1440, 900)
    a.rect(0, 0, 1440, 272, "bf202e")
    a.text(720, 134, "不正な出庫", 189, WHITE)
    a.text(700, 376, "（未遂もふくむ）は", 109, INK)
    a.rect(70, 476, 1300, 6, "dbd6cc")
    a.text(720, 585, "正規料金の2倍", 140, NAVY)
    a.text(720, 781, "＋手数料1万円", 165, "bd1520")
    a.save("TermsPrint")
    label("PayHeader", "出口　精算機", BLUE, WHITE, 880, 140)
    label("EntryHeader", "入口　発券機", NAVY, WHITE, 720, 156)
    label("SlotText", "駐車券", GOLD, INK, 420, 100)
    label("CashText", "現金", NAVY, WHITE, 360, 100)
    label("CallText", "呼出", GREEN, WHITE, 336, 154)
    label("IssueText", "発券", GREEN, WHITE, 336, 154)
    label("StaffText", "管理室", NAVY, WHITE, 440, 132)
    label("EntryText", "入口", BLUE, WHITE, 500, 252)
    a = Print(960, 512, NAVY)
    a.rect(0, 0, 960, 16, "4cdae8")
    a.text(480, 154, "駐車券を", 159, "ffe354")
    a.text(480, 371, "入れてください", 122, WHITE)
    a.save("PayDisplay", True)
    Print(16, 10, "12283c").save("TabletDisplay")
    a = Print(860, 540)
    a.rect(0, 0, 860, 139, BLUE)
    a.text(430, 70, "駐車券", 95, WHITE)
    a.text(417, 213, "出庫時に精算機へお入れください", 40, INK, "Bold")
    a.text(427, 300, "24時間　1回 400円", 57, NAVY)
    a.d.polygon([(26, 315), (92, 267), (92, 363)], fill="#" + RED)
    a.rect(0, 489, 860, 51, GOLD)
    rand = Random(19)
    x = 124
    while x < 736:
        w = rand.choice([3, 6, 9, 12])
        a.rect(x, 370, w, 92, INK)
        x += w + rand.choice([3, 6, 9])
    a.save("TicketPrint")
    a = Print(1050, 1480, "fffef8")
    a.rect(62, 64, 926, 16, NAVY)
    a.text(525, 192, "請 求 書", 116, NAVY)
    a.text(525, 335, "駐車場ご利用分", 54, INK, "Bold")
    a.rect(62, 420, 926, 310, "fce9de", 16)
    a.text(525, 489, "ご請求金額", 62, "982634")
    a.text(525, 625, "21,600円", 168, "b41325")
    a.rect(62, 812, 926, 96, NAVY)
    a.text(525, 860, "内訳（2回分）", 52, WHITE)
    for i, (s, v) in enumerate(
        [("正規料金の2倍", "800円"), ("手数料", "10,000円"), ("1回あたり", "10,800円")]
    ):
        y = 980 + 124 * i
        a.text(292, y, s, 54, INK, "Bold")
        a.text(796, y, v, 55, NAVY)
        a.rect(62, y + 60, 926, 3, "bdc5c8")
    a.text(525, 1373, "10,800円 × 2回 ＝ 21,600円", 54, NAVY)
    a.save("InvoicePrint")
    for i in range(1, 13):
        a = Print(192, 192, None)
        a.text(96, 96, str(i), 156, WHITE)
        a.save(f"Bay{i}")
    for name, s in [("OutArrow", "出口"), ("InArrow", "入口")]:
        a = Print(448, 960, None)
        a.d.polygon(
            [(224, 8), (430, 358), (282, 309), (282, 606), (166, 606), (166, 309), (18, 358)],
            fill="#" + WHITE,
        )
        a.text(224, 798, s, 193, WHITE)
        a.save(name)


def bollard(x, z):
    cyl("Alloy", x, 0.171, z, 0.115, 0.05, 16, c="697078")
    cyl("Enamel", x, 0.61, z, 0.076, 0.87, 20, c=GOLD, b=0.012)
    for y in (0.72, 0.912):
        cyl("Enamel", x, y, z, 0.0775, 0.089, 20, c=INK)
    cyl("Enamel", x, 1.05, z, 0.071, 0.022, 20, c=WHITE)


def machine(entry=False):
    # Local front +Z. Transform baked into geometry, so named pivots stay world-aligned.
    x, z, rot = (10.20, -1.25, -HALF) if entry else (-2.40, -2.74, HALF)
    # Entry traffic is -Z, from the street. Its right side is +X.
    width = 0.62 if entry else 0.91
    with node("Dispenser" if entry else "PayStation", (x, 0, z), ry(rot)):
        w = width
        metal(0, 0.192, -0.32, w + 0.03, 0.098, 0.64, "606970", 0.015)
        shell(0, 0.875, -0.308, w, 1.32, 0.61, 0.041, WHITE)
        shell(0, 1.61, -0.308, w + 0.012, 0.203, 0.636, 0.036, NAVY if entry else BLUE)
        paint(0, 1.512, -0.308, w + 0.014, 0.026, 0.634, GOLD, 0.008)
        panel("EntryHeader" if entry else "PayHeader", 0, 1.613, 0.012, w - 0.065, 0.131)
        shell(0, 1.711, -0.31, w - 0.018, 0.042, 0.594, 0.019, "e6ebec")
        shell(0, 0.576, 0.002, w - 0.066, 0.60, 0.029, 0.012, "d1dbe1")
        for i in range(5):
            paint(0, 0.37 + i * 0.03, 0.018, w * 0.54, 0.012, 0.009, "41515f", 0.002)
        disk(w * 0.38, 0.792, 0.024, 0.019, 0.014, STEEL, "Alloy")
        paint(w * 0.38, 0.792, 0.032, 0.004, 0.019, 0.003, INK)
        shell(0, 1.188, 0.003, w - 0.05, 0.599, 0.04, 0.016, "263a4c")
        if entry:
            shell(0, 1.322, 0.031, 0.462, 0.163, 0.029, 0.012, GOLD)
            panel("SlotText", 0, 1.344, 0.047, 0.30, 0.068)
            shell(0, 1.269, 0.049, 0.315, 0.034, 0.037, 0.01, "0c1522")
            paint(0, 1.268, 0.070, 0.198, 0.006, 0.008, "67e3aa")
            button(0, 1.130, "IssueText")
            with pose((0, 2.294, -0.45), ry(0.68)):
                metal(0, -0.400, 0, 0.072, 0.358, 0.054)
                shell(0, 0, 0, 0.96, 0.51, 0.085, 0.03, BLUE)
                panel("EntryText", 0, 0, 0.045, 0.91, 0.458)

        else:
            shell(-0.117, 1.309, 0.025, 0.549, 0.317, 0.042, 0.019, "09131b")
            with node("PayScreen", (-0.117, 1.309, 0.048)):
                panel("PayDisplay", 0, 0, 0, 0.51, 0.272)
            for i, (u, tag, tint) in enumerate([(-0.258, "SlotText", GOLD), (0.033, "CashText", NAVY)]):
                shell(u, 1.021, 0.032, 0.259, 0.192, 0.043, 0.013, tint)
                panel(tag, u, 1.069, 0.055, 0.212, 0.052)
                shell(u, 0.991, 0.056, 0.223, 0.058, 0.045, 0.009, "09141d")
                paint(u, 0.992, 0.080, 0.181, 0.013, 0.004, "3bc48b" if not i else "87909a")
                metal(u, 0.951, 0.072, 0.216, 0.008, 0.052, "a8b7c2", 0.003)
            # Slotted intercom grille, status light and a raised green switch.
            for j in range(8):
                paint(0.283, 0.980 + j * 0.016, 0.026, 0.132 - 0.005 * (j - 3.5) ** 2, 0.007, 0.008, "08131a")
            disk(0.283, 1.150, 0.026, 0.011, 0.009, WHITE, "LED")
            with node("CallButton", (0.282, 1.296, 0.1)):
                button(0, 0, "CallText", -0.1)
            for u in (-0.402, 0.402):
                for y in (0.918, 1.46):
                    disk(u, y, 0.025, 0.008, 0.006, STEEL, "Alloy", 10)
        for side in (-1, 1):
            bolt = (w / 2 + 0.199) * side
            bollard(bolt, -0.192)
            for j in range(6):
                metal(side * (w / 2 + 0.002), 0.60 + j * 0.035, -0.311, 0.008, 0.014, 0.356, "71818d")


def button(x, y, tag, z=0):
    disk(x, y, z + 0.035, 0.097, 0.03, "09121e")
    disk(x, y, z + 0.055, 0.085, 0.02, "e2e6df", "Alloy", 36)
    disk(x, y, z + 0.079, 0.076, 0.039, GREEN, "Enamel", 40)
    panel(tag, x, y, z + 0.1, 0.121, 0.055)


def signs():
    # Both signs face incoming cars inside the car park.
    for name, x, z, yaw, w, h, ink, edge in [
        ("RateSign", -3.84, -6.5, 2.62, 2.64, 1.98, "RatePrint", NAVY),
        ("TermsSign", 3.92, -4.6, -2.61, 2.784, 1.74, "TermsPrint", "a71d2c"),
    ]:
        with node(name, (x, 2.39, z), ry(yaw)):
            for u in (-0.78, 0.78):
                cyl("Alloy", u, -0.752, -0.125, 0.058, 3.01, 16, c="899ba7")
                metal(u, -2.21, -0.125, 0.25, 0.066, 0.25, "798797", 0.01)
                for v in (-0.093, 0.093):
                    cyl("Alloy", u + v, -2.17, -0.125, 0.014, 0.021, 6, c="36434e")
            for y in (-0.6, 0.6):
                metal(0, y, -0.067, w - 0.16, 0.074, 0.052, "9aabb6")
            shell(0, 0, 0, w + 0.066, h + 0.066, 0.105, 0.03, edge)
            panel(ink, 0, 0, 0.054, w, h)


def gate():
    with node("GateBase", (2.57, 0, 0.268)):
        metal(0, 0.193, 0, 0.472, 0.1, 0.457, "465264", 0.01)
        shell(0, 0.699, 0, 0.41, 0.977, 0.41, 0.04, GOLD)
        shell(0, 1.161, 0, 0.429, 0.144, 0.43, 0.031, "283f53")
        for s in (-1, 1):
            paint(0, 0.570, s * 0.205, 0.318, 0.571, 0.014, "e29615", 0.006)
            paint(0, 0.571, s * 0.214, 0.302, 0.547, 0.012, GOLD, 0.005)
            for j in range(4):
                paint(0, 0.42 + j * 0.022, s * 0.223, 0.227, 0.009, 0.007, INK)
        disk(0, 1.012, -0.222, 0.149, 0.095, "526071", "Alloy", 40)
    with node("ExitBar", (2.57, 1.012, 0)):
        # A single textured beam avoids coincident faces even on long lenses.
        stripes = Print(2048, 16)
        for i in range(10):
            stripes.rect(round((0.21 + 0.455 * i) * 2048 / 4.78), 0, 97, 16, RED)
        stripes.save("Reflectors")
        p, n, f = milled(4.78, 0.132, 0.073, 0.015)
        u = (2.39 - p[:, 0]) / 4.78
        add("Reflectors", p - [2.39, 0, 0], n, f, np.stack([u, 0.5 + p[:, 1] * 6], 1))
        shell(-4.784, 0, 0, 0.049, 0.142, 0.083, 0.009, "2b3946")
        disk(0, 0, 0, 0.119, 0.109, INK, "Alloy", 40)
        disk(0, 0, -0.062, 0.087, 0.022, "8795a0", "Alloy", 32)
        for j in range(4):
            disk(0.059 * sin(j * HALF), 0.059 * cos(j * HALF), -0.078, 0.012, 0.014, INK, "Alloy", 6)
    with node("Receiver", (-2.47, 0, 0)):
        cyl("Enamel", 0, 0.629, 0, 0.079, 0.964, 20, c=GOLD, b=0.014)
        for y in (0.51, 0.78, 1.012):
            cyl("Enamel", 0, y, 0, 0.081, 0.097, 20, c=INK)
        cyl("Alloy", 0, 0.17, 0, 0.139, 0.061, 16, c="516372")


def cctv():
    with node("CameraPost", (-2.73, 0, 2.67)):
        cyl("Alloy", 0, 0.19, 0, 0.197, 0.08, c="526274")
        cyl("Alloy", 0, 1.804, 0, 0.072, 3.24, 20, c="85939d")
        for y in (0.295, 2.98, 3.235):
            cyl("Alloy", 0, y, 0, 0.081, 0.06, 20, c="4e5965")
        metal(0, 3.271, 0, 0.175, 0.174, 0.175, "697981", 0.014)
        cyl("Enamel", 0, 3.416, 0, 0.125, 0.091, 32, c=WHITE)
    with node("CameraPan", (-2.73, 3.46, 2.67)):
        cyl("Enamel", 0, 0.038, 0, 0.109, 0.076, 32, c=INK, b=0.012)
        # Yoke is aligned to the camera's initial azimuth.
        with pose(r=ry(2.71)):
            shell(0, 0.045, 0, 0.35, 0.056, 0.094, 0.014, WHITE)
            for s in (-1, 1):
                shell(s * 0.159, 0.194, 0, 0.034, 0.330, 0.082, 0.015, WHITE)
                with pose((0, 0.320, 0), ry(HALF)):
                    disk(0, 0, s * 0.161, 0.038, 0.074, "4e6070", "Alloy")
        with node("CameraHead", (0, 0.320, 0), ry(2.71) @ rx(0.375)):
            shell(0, 0, -0.02, 0.27, 0.228, 0.47, 0.046, "e8edef")
            shell(0, 0.113, 0.038, 0.278, 0.046, 0.573, 0.021, WHITE)
            shell(0, 0, 0.206, 0.244, 0.202, 0.06, 0.026, "1c2b37")
            for r, z, col in [
                (0.087, 0.242, "465462"),
                (0.077, 0.252, "101c28"),
                (0.054, 0.262, "34536a"),
                (0.044, 0.268, "061326"),
            ]:
                disk(0, 0, z, r, 0.014, col, "Pane", 40)
            disk(-0.013, 0.018, 0.276, 0.009, 0.004, "a7d5ea", "Pane")
            disk(0.092, -0.061, 0.241, 0.009, 0.012, RED, "Record")
            for s in (-1, 1):
                for j in range(6):
                    paint(s * 0.135, -0.005, -0.176 + j * 0.019, 0.006, 0.075, 0.009, "667988")


def booth():
    # The cashier's window and the outer shelf are on the +X wall.
    with node("Office", (-5.06, 0, 0.40), ry(HALF)):
        box("Cement", 0, 0.219, 0, 2.93, 0.157, 2.64, 0.03)
        shell(0, 0.668, 0, 2.76, 0.814, 2.47, 0.043, "ecede7")
        paint(0, 0.407, 0, 2.78, 0.125, 2.49, BLUE, 0.01)
        paint(0, 0.986, 0, 2.78, 0.067, 2.49, GOLD, 0.008)
        for x in (-1.335, 1.335):
            for z in (-1.192, 1.192):
                metal(x, 1.806, z, 0.096, 1.569, 0.096, "d8dfe0", 0.01)
        for i in range(4):
            with pose(r=ry(i * HALF)):
                w, z = (2.66, 1.19) if i % 2 == 0 else (2.37, 1.335)
                for j in range(3):
                    x = (j - 1) * w / 3
                    box("Pane", x, 1.80, z, w / 3, 1.48, 0.036, c=["405d73", "395667", "344f63"][j])
                    metal(x - w / 6, 1.80, z, 0.048, 1.48, 0.083, "d7dfe0")
                    for k in range(5):
                        metal(x, 2.45 - 0.065 * k, z + 0.025, w / 3 - 0.046, 0.044, 0.026, "9aadb8")
                metal(0, 2.119, z, w, 0.052, 0.084, "cad6de")
                metal(0, 1.084, z, w, 0.054, 0.121, "bbc8cf")
                if i == 1:
                    paint(0, 1.39, z + 0.061, 0.932, 2.2, 0.048, "d5dfe1", 0.01)
                    box("Pane", 0, 1.744, z + 0.095, 0.82, 1.32, 0.036, c="355567")
                    metal(0.368, 1.276, z + 0.148, 0.042, 0.342, 0.073, "495265", 0.01)
                    box("Cement", 0, 0.19, z + 0.297, 1.06, 0.101, 0.506, 0.018)
        metal(0, 1.045, 1.415, 2.56, 0.064, 0.476, "e0e4df", 0.012)
        for x in (-1, 0.96):
            metal(x, 0.923, 1.366, 0.056, 0.20, 0.278, "8d9ca2")
        shell(0, 2.58, 0, 3.17, 0.206, 2.998, 0.043, NAVY)
        paint(0, 2.612, 0, 3.18, 0.068, 3.01, GOLD, 0.008)
        shell(0, 2.72, 0, 3.22, 0.106, 3.05, 0.018, "d2dbde")
        for i in range(14):
            metal(-1.43 + 0.22 * i, 2.78, 0, 0.038, 0.021, 2.97, "cad3d6")
        paint(0, 2.44, 1.512, 1.216, 0.398, 0.049, NAVY, 0.014)
        panel("StaffText", 0, 2.44, 1.539, 1.143, 0.343)
        tube("Alloy", [(-1.43, 0.15, -1.18), (-1.43, 2.471, -1.18), (-1.43, 2.55, -1.18)], 0.042)
    # Stored on the shelf, printed face up. Local +Z is the readable face
    # when rotation is reset after reparenting to a hand.
    for name, w, h, z in [("Ticket", 0.086, 0.054, 0.896), ("Invoice", 0.148, 0.21, 0.712)]:
        with node(name, (-3.61, 1.077375, z)):
            box("Paper", 0, 0, 0, w, h, 0.00075)
            panel(name + "Print", 0, 0, 0.00040, w, h)
    with node("Tablet", (-3.61, 1.089, 0.411)):
        shell(0, 0, 0, 0.274, 0.187, 0.024, 0.011, INK)
        shell(0, 0, 0.010, 0.263, 0.176, 0.008, 0.003, "070e16", "Pane")
        with node("TabletScreen", (0, 0, 0.0141)):
            panel("TabletDisplay", 0, 0, 0, 0.24, 0.15)
        disk(0, 0.081, 0.014, 0.0031, 0.001, "233d52", "Pane")
        metal(0.137, 0.039, 0, 0.003, 0.042, 0.006, "848d98", 0.001)
        metal(0.137, -0.011, 0, 0.003, 0.018, 0.006, "848d98", 0.001)


def roadbed():
    with node("Ground"):
        # Grid shading gives wheel paths and contact at island edges without decals.
        x, z = np.meshgrid(np.arange(-19, 20.01, 0.145), np.arange(14, -45.1, -0.22))

        def fade(d, s):
            return np.exp(-((d / s) ** 2))

        noise = np.random.default_rng(211).normal(0, 0.022, x.shape)
        factor = 0.87 + noise + 0.039 * np.sin(0.84 * x + 0.43 * z)
        for k in (-1.68, -0.10, 8.22, 9.79):
            factor -= 0.118 * fade(x - k, 0.36) * fade(z + 1, 9)
        for k in (-2.3, 2.3, 5.5, 10.1):
            factor -= 0.35 * fade(x - k, 0.19) * ((z < 3.71) & (z > (-6.63 if k > 10 else -16.98)))
        for s in (-1, 1):
            for j in range(6):
                for offset in (-0.76, 0.76):
                    factor -= 0.42 * fade(x - s * 8.05, 0.38) * fade(z + 19.45 + j * 2.9 + offset, 0.45)
        factor -= 0.16 * ((z > 6) & (z < 13))
        surface(
            "Asphalt",
            np.stack((x, x * 0, z), 2),
            np.stack((x, z), 2) / 5,
            c=np.repeat(factor[:, :, None], 3, axis=2),
        )
        box("Cement", 0, -0.128, -9, 152, 0.217, 128, c=0.62)
        for a, b in [(-74, -19), (float(x.max()), 74)]:
            box("Asphalt", (a + b) / 2, -0.05, 9.5, b - a, 0.1, 7, c=0.711)
        # Curb cuts are flush through both driveways.
        for a, b in [(-72, -3.2), (2.67, 5.13), (11, 72)]:
            box("Cement", (a + b) / 2, 0.05, 4.86, b - a, 0.135, 2.28, c=0.82)
            n = round((b - a) / 1.53)
            for j in range(n):
                box(
                    "Cement",
                    a + (j + 0.5) * (b - a) / n,
                    0.066,
                    5.87,
                    (b - a) / n - 0.008,
                    0.157,
                    0.227,
                    0.008,
                    c=0.97,
                )
        box("Cement", 0, 0.053, 15.11, 144, 0.152, 4.22, c=0.843)
        for j in range(-36, 36):
            box("Cement", j * 2 + 1, 0.075, 13.108, 1.99, 0.17, 0.202, 0.009)
            for k in (13.56, 14.39, 15.22):
                box("Cement", j * 2 + 1, 0.124, k, 1.985, 0.034, 0.817, c=rng.uniform(0.86, 1))
        for x in range(-60, 64, 7):
            plane("Stripe", x, 0.006, 9.5, 3.6, 0.143)
        for z in (6.35, 12.65):
            plane("Stripe", 0, 0.006, z, 132, 0.128)
        # Drainage inlets set into the gutter.
        for x in (-17, -6.57, 3.9, 13, 24):
            for z in (6.136, 12.86):
                metal(x, 0.004, z, 0.627, 0.013, 0.213, "59616a")
                for j in range(13):
                    paint(x - 0.27 + 0.045 * j, 0.012, z, 0.026, 0.004, 0.158, "16232b")
        for x in (-12, 5, 20):
            cyl("Alloy", x, 0.003, 7.06, 0.326, 0.009, 32, c="353839")
            cyl("Alloy", x, 0.009, 7.06, 0.296, 0.006, 32, c="595e60")
            for j in range(-6, 7):
                paint(
                    x, 0.013, 7.06 + j * 0.04, 2 * (0.284**2 - (j * 0.04) ** 2) ** 0.5, 0.003, 0.014, "31383a"
                )
    with node("Islands"):
        for a, b, count in [(-10.12, -2.30, 16), (2.30, 5.50, 16), (10.1, 10.83, 8)]:
            length = 1.29 * count + 0.08
            box(
                "Cement", (a + b) / 2, 0.057, 3.72 - length / 2, b - a, 0.186, length, 0.035, step=1.3, c=0.92
            )
            for x in (a + 0.071, b - 0.071):
                for i in range(count):
                    box("Cement", x, 0.084, 3.05 - 1.29 * i, 0.14, 0.175, 1.279, 0.013)
            if count == 16:
                for i in range(12):
                    x = b - 0.216 if a < 0 else a + 0.216
                    paint(x, 0.152, -15.8 + i * 0.65, 0.083, 0.009, 0.345, GOLD)
        # Exit guide line, stop line, arrows.
        for x in (-2.035, 2.035, 5.765):
            plane("Stripe", x, 0.006, -6.48, 0.087, 19.74)
        plane("Stripe", 0, 0.006, -0.489, 3.94, 0.272)
        plane("Stripe", 9.835, 0.006, -1.32, 0.087, 9.42)
        for z in (-9.6, -15.16, -25, -32.25):
            with pose((0, 0.007, z), ry(pi)):
                plane("OutArrow", 0, 0, 0, 1.52, 3.25)
        for x, z in [(7.8, 1.67), (12.84, -23), (12.84, -32)]:
            plane("InArrow", x, 0.007, z, 1.52, 3.25)

        with pose((10.61, 0.007, -12.17), ry(-0.52)):
            plane("InArrow", 0, 0, 0, 1.52, 3.25)
        with pose((7.2, 0.007, -38.45), ry(HALF)):
            plane("OutArrow", 0, 0, 0, 1.52, 3.25)


def bays():
    with node("Bays"):
        for s in (-1, 1):
            for j in range(7):
                z = -18 - 2.90 * j
                plane("Stripe", s * 6.2, 0.006, z, 5.80, 0.114)
                plane("Stripe", s * 3.23, 0.006, z, 0.136, 0.54)
            plane("Stripe", s * 9.16, 0.006, -26.7, 0.12, 17.51)
            for j in range(6):
                z = -19.45 - j * 2.9
                num = j + 1 if s < 0 else 12 - j
                with pose((s * 4.04, 0.007, z), ry(-s * HALF)):
                    plane(f"Bay{num}", 0, 0, 0, 0.79, 0.79)
                for off in (-0.76, 0.76):
                    with pose((s * 8.05, 0, z + off), ry(-s * HALF)):
                        box("Cement", 0, 0.061, 0, 0.654, 0.122, 0.203, 0.029, c=0.97)
                        for u in (-0.22, 0.22):
                            paint(u, 0.066, 0.101, 0.158, 0.047, 0.009, GOLD, 0.004)
                            cyl("Alloy", u, 0.122, 0, 0.021, 0.004, 10, c="647076")
            box("Cement", s * 9.60, 0.078, -26.7, 0.74, 0.18, 17.67, 0.026)
            hedge(s * 9.62, 0.16, -26.7, 0.31, 17.31, 0.644, 99 + s)


def fence(x, z, length, yaw=0):
    with pose((x, 0, z), ry(yaw)):
        box("Cement", 0, 0.147, 0, length, 0.332, 0.204, 0.015, step=2, c=0.86)
        count = round(length / 2.08)
        for j in range(count + 1):
            u = (j / count - 0.5) * (length - 0.10)
            metal(u, 0.958, 0, 0.059, 1.32, 0.062, "476162")
            metal(u, 1.633, 0, 0.077, 0.035, 0.079, "799290")
        for y in (0.41, 1.51):
            metal(0, y, 0, length, 0.047, 0.042, "567576")
        for j in range(round(length / 0.134)):
            u = -length / 2 + 0.057 + 0.134 * j
            metal(u, 0.96, 0, 0.014, 1.11, 0.016, "628284")


def park_edges():
    with node("Fence"):
        fence(-10.37, -19.66, 46.72, HALF)
        fence(16.21, -19.66, 46.72, HALF)
        fence(2.92, -43, 26.58)
        fence(-6.94, 3.51, 6.92)
        fence(13.52, 3.51, 5.38)
        # Guard rails along the chute end before the equipment.
        for x in (-2.62, 2.62):
            for j in range(6):
                cyl("Alloy", x, 0.55, -16.55 + 1.7 * j, 0.043, 0.824, 12, c="768d98")
            for y in (0.55, 0.934):
                tube("Alloy", [(x, y, -16.63), (x, y, -7.98)], 0.037, 10, c="b3c3c9")
        for x, z in [(-2.62, -7.44), (2.62, -7.44), (5.15, -16.54), (10.45, -6.22)]:
            bollard(x, z)
    with node("Garden"):
        for x, z, w, d, y in [
            (-6.5, -12, 6.13, 8.65, 0.15),
            (3.91, -12, 1.86, 8.7, 0.15),
            (-8.69, -1.38, 1.91, 8, 0.15),
            (13.81, 2, 3.72, 1.49, 0),
            (2.96, -41.83, 24, 1, 0),
            (15.67, -15, 0.51, 29, 0),
        ]:
            box("Cement", x, y + 0.055, z, w, 0.123, d, 0.027, c=0.82)
            box("Plaster", x, y + 0.116, z, w - 0.14, 0.018, d - 0.14, c="564b35")
            hedge(x, y + 0.115, z, w - 0.29, d - 0.39, 0.84, rng.randrange(500))
        for i, (x, z) in enumerate(
            [(-8, -13), (-8.58, -5.6), (3.99, -13.43), (14, 1.91), (-8, -41.8), (3, -41.8), (14, -41.8)]
        ):
            tree(x, 0.24 if i < 3 else 0.11, z, rng.uniform(5.3, 7.16), 17 + i, 0.91)
        for x in (-31, -18.5, -7, 6.2, 18.6, 32):
            box("Cement", x, 0.15, 14.33, 2.2, 0.18, 1.19, 0.025)
            tree(x, 0.21, 14.33, rng.uniform(5.3, 7.6), int(400 + x), 0.94, True)
            hedge(x, 0.24, 14.33, 1.85, 0.74, 0.57, int(322 + x))
    with node("LotLights"):
        for x, z, sg in [
            (-9.51, -23, 1),
            (9.51, -29, -1),
            (3.95, -8.45, 1),
            (-7.92, 2.4, 1),
            (10.48, -5.45, -1),
        ]:
            cyl("Alloy", x, 2.8, z, 0.061, 5.35, 14, c="909da1")
            cyl("Alloy", x, 0.384, z, 0.093, 0.56, 14, c="53626a")
            metal(x + 0.33 * sg, 5.43, z, 0.72, 0.062, 0.066, "65737d")
            shell(x + 0.74 * sg, 5.43, z, 0.617, 0.104, 0.33, 0.043, "526273")
            box("Lamp", x + 0.74 * sg, 5.375, z, 0.508, 0.022, 0.268)


def block(x, z, yaw, w, floors, style):
    # Japanese mid-rise facades, storefronts, balcony bands and rooftop plant.
    col = rng.choice(["dfd5c6", "bbc7c8", "d1bfaf", "c0aea1", "d1d8d3", "dedbd4", "c0c4ce"])
    trim = rng.choice(["62717b", "6c5d57", "565c61", "818587"])
    awning = rng.choice(["327772", "b6674c", "596e86", "927357", "355467"])
    h = floors * 3.03 + 0.42
    with pose((x, 0, z), ry(yaw)):
        box("Plaster", 0, h / 2 - 0.04, -4, w, h + 0.08, 8, c=col, step=3)
        box("Cement", 0, h + 0.095, -4, w + 0.26, 0.19, 8.26, c=0.914)
        box("Plaster", -w * 0.19, h + 1.06, -4.82, w * 0.35, 1.8, 2.89, c=col)
        metal(-w * 0.19, h + 1.975, -4.82, w * 0.36, 0.105, 3.01, trim)
        for j in range(2):
            box("Plaster", 1.36 + j * 1.38, h + 0.57, -2.07, 1.2, 0.82, 0.666, c="adada6")
            metal(1.36 + j * 1.38, h + 0.59, -1.727, 0.883, 0.511, 0.052, trim)
        for s in (-1, 1):
            tube("Alloy", [(s * (w / 2 - 0.18), 0, 0.097), (s * (w / 2 - 0.18), h, 0.097)], 0.059, 8, c=trim)
        n = int(w / 2.35)
        pitch = (w - 0.79) / n
        for j in range(floors):
            y = 1.64 + j * 3.03
            for k in range(n):
                u = pitch * (k - (n - 1) / 2)
                width = pitch * (0.95 if not j or style == 1 else 0.706)
                height = 2.58 if not j else (2.04 if style == 2 else 1.6)
                metal(u, y, 0.047, width + 0.113, height + 0.12, 0.122, trim)
                box(
                    "Pane",
                    u,
                    y,
                    0.123,
                    width,
                    height,
                    0.042,
                    c=rng.choice(["4c6171", "526f83", "35495c", "6c8592", "748897"]),
                )
                metal(u, y, 0.149, 0.045, height, 0.034, trim)
                if j and rng.random() < 0.56:
                    metal(u, y + height * 0.34, 0.155, width, height * 0.18, 0.022, "aeb7bc")
                if not j:
                    paint(u, 0.97, 0.156, width, 0.078, 0.038, awning)
            if j and style == 2:
                box("Plaster", 0, y - 1.207, 0.53, w - 0.29, 0.185, 1.16, c=col)
                box("Plaster", 0, y - 0.786, 1.05, w - 0.29, 0.748, 0.128, c=col)
                metal(0, y - 0.394, 1.05, w - 0.23, 0.046, 0.145, trim)
                for s in (-1, 1):
                    box("Plaster", s * (w / 2 - 0.24), y - 0.831, 0.51, 0.17, 0.69, 1.04, c=col)
            elif j:
                box("Cement", 0, y - 1.061, 0.106, w + 0.047, 0.099, 0.33, c=0.79)
            for side in (-1, 1):
                for dep in (-5.85, -2.45):
                    box("Pane", side * w / 2, y, dep, 0.074, 1.44, 1.57, c="536b7a")
        paint(0, 3.047, 0.431, w - 0.34, 0.286, 1.004, awning)
        paint(0, 2.945, 0.945, w - 0.39, 0.039, 0.032, "e8dec4")
        for s in (-1, 1):
            box("Cement", s * (w / 2 - 0.35), 1.48, 0.23, 0.336, 3, 0.508)


def town():
    with node("Buildings"):
        for i in range(-4, 5):
            block(
                i * 10.53, 17.4 + rng.uniform(0, 1.92), pi, rng.uniform(8.3, 10.36), rng.randint(2, 5), i % 3
            )
        for i in range(-4, 1):
            block(-14.32 - rng.random(), i * 10.65 - 0.32, HALF, 9.82, rng.randint(2, 4), i % 3)
            block(20.14 + rng.random(), i * 10.65 - 0.32, -HALF, 9.62, rng.randint(2, 5), (i + 1) % 3)
        for i in range(-1, 3):
            block(i * 10.35, -47.3, 0, 9.79, rng.randint(2, 4), i % 3)
        for z in (-60, 34):
            for i in range(-5, 6):
                h = rng.uniform(11, 28)
                x = i * 11.18
                box("Plaster", x, h / 2 - 0.1, z, 10, h, 9, c=rng.choice(["a9b4ba", "cfcbc4", "c5c2bf"]))
                for j in range(int(h / 3)):
                    box("Pane", x, j * 3 + 1.65, z, 9.14, 1.452, 9.062, c="66808e")
    with node("Power"):
        for z in (4.31, 16.37):
            xs = [-53, -32, -11, 12.82, 34, 56]
            for x in xs:
                cyl("Cement", x, 5.48, z, 0.177, 11.11, 14, c=0.79)
                for y in (1.34, 1.66, 6.85, 9.57, 10.48):
                    cyl("Alloy", x, y, z, 0.19, 0.072, 14, c="3d4852")
                for y in (7.51, 10.35):
                    metal(x, y, z, 0.106, 0.105, 2.38, "525e67")
                    for dz in (-0.97, -0.48, 0.48, 0.97):
                        cyl("Plaster", x, y + 0.136, z + dz, 0.074, 0.185, 8, c="d3d5cd")
                cyl("Alloy", x, 8.86, z + 0.49, 0.278, 1.006, 12, c="82929b")
                metal(x, 8.34, z + 0.326, 0.262, 0.095, 0.743, "536774")
            for x0, x1 in pairwise(xs):
                for j, dz in enumerate([-0.97, -0.48, 0.48, 0.97, -0.97, -0.48, 0.48, 0.97]):
                    y = 7.742 if j < 4 else 10.582
                    dip = rng.uniform(0.49, 1.08)
                    tube(
                        "Enamel",
                        [
                            (x0 + (x1 - x0) * a, y - 4 * a * (1 - a) * dip, z + dz)
                            for a in np.linspace(0, 1, 14)
                        ],
                        0.019 if j < 4 else 0.012,
                        5,
                        c="222836",
                        caps=False,
                    )


def build():
    colors()
    graphics()
    roadbed()
    bays()
    gate()
    machine()
    machine(True)
    signs()
    cctv()
    booth()
    park_edges()
    town()
    path = OUT / "park.glb"
    export(path, 0 if "--draft" in sys.argv else 16)
    stats = json.loads((OUT / "stats.json").read_text())
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], "little")
    doc = json.loads(data[20:end])
    doc["asset"]["generator"] = "DM-021 / Blender + town3d"
    for obj in doc["nodes"]:
        if obj["name"] in ("Ticket", "Invoice", "Tablet"):
            obj["rotation"] = [-0.5, 0.5, 0.5, 0.5]
        if obj["name"] == "World":
            obj["extras"] = {"units": "metres", "up": "+Y", "exit": "+Z", "width": 4.6}
    head = json.dumps(doc, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    path.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, 20 + len(head) + len(data) - end, len(head), 0x4E4F534A)
        + head
        + data[end:]
    )
    (OUT / "stats.json").unlink()
    assert stats["triangles"] <= 400000 and path.stat().st_size <= 25000000


if __name__ == "__main__":
    build()
