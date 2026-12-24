"""DM-009 の道：2台がピッタリ寄ればすれ違える幅（舗装 5.1m）の住宅地の道と、金森の真後ろの十字路。→ out/street.glb
本線＝Z 方向（中心 x=0）、横切る道＝X 方向（中心 z=0、幅 6.6m）。"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pickup3d")); sys.dont_write_bytecode = True
import asset
asset.OUT = HERE / "out"; asset.TMP = HERE / ".tmp"; asset.OUT.mkdir(exist_ok=True); asset.TMP.mkdir(exist_ok=True)
from asset import save
from geometry import (palette, photo, V, np, box, pose, node, mat, rx, ry, cyl, tube, surface, pi, sin, cos, Random)
from roadbed import surfacing
from plants import branch_atlas, tree, hedge
from pavement import cover, drains
from neighborhood import home
from blocks import glazing, porch, pole
rng = Random(909)
W, C, G = 2.55, 3.3, .38            # 舗装の半幅、横切る道の半幅、側溝の幅
F = W + G                           # 家の敷地の前
def asphalt(x0, x1, z0, z1, c):
    x, z = np.meshgrid(np.linspace(x0, x1, max(6, int((x1 - x0) / 1.2))), np.linspace(z1, z0, max(4, int(z1 - z0) + 1)))
    surface("Asphalt", np.stack([x, x * 0, z], 2), np.stack([(x + 4) / 8, z / 24], 2), uv2=np.stack([x, z], 2) / 2.64, c=c)
def road():
    with node("Street"):
        box("Cement", 0, -.19, 0, 240, .32, 240, c=.72)
        asphalt(-W, W, -112, 112, 1.2); asphalt(-112, -W, -C, C, 1.16); asphalt(W, 112, -C, C, 1.16)
        for x, z in [(-1.1, 21.5), (.7, -9), (6.4, .8), (-9.2, -1.2), (.9, 34)]: cover(x, z)
    with node("Gutters"):
        for s in (1, -1):
            for t in (1, -1):
                for i in range(100):       # 本線の両わき（L字の側溝。段差は低い）
                    z = t * (C + G + .5 + i)
                    box("Cement", s * (W + G / 2), .004, z, G, .03, .994, .004, c=rng.uniform(.62, .8), off=(rng.random(), 0))
                    if i % 8 == 3: drains(s * (W + G / 2), z)
                for i in range(100):       # 横切る道の両わき
                    x = t * (F + .5 + i)
                    box("Cement", x, .004, s * (C + G / 2), .994, .03, G, .004, c=rng.uniform(.62, .8), off=(rng.random(), 0))
                box("Cement", s * (W + G / 2), .004, t * (C + G / 2), G, .03, G, .004, c=.7)
def plot(seed, near, flat):
    box("Cement", 0, -.05, -3.62, 10.88, .14, 11.95, c=.87, step=2); home(0, 0, 0, seed, 2 if flat else 0, near)
    box("Block", 5.336, .579, -1.64, .158, 1.18, 7.8, step=.79); box("Cement", 5.336, 1.19, -1.64, .203, .058, 7.88)
    box("Block", 3.76, .411, 2.18, 3.1, .837, .165, step=.62); box("Cement", 3.76, .846, 2.18, 3.14, .066, .22)
    if near:
        porch(seed)
        for j in range(21): box("Trim", 2.32 + j * .141, 1.204, 2.176, .096, .677, .051, c=1 + .36 * (seed % 3))
        for h in (1.02, 1.39): box("Grate", 3.74, h, 2.12, 3.07, .046, .04)
        hedge(3.76, 0, .87, 2.1, .61, 1.24, seed)
def houses():
    H, P = .02, 10.89
    for s, key in ((-1, "West"), (1, "East")):
        for t in (1, -1):
            for i in range(7):
                z = t * (C + G + .25 + P / 2 + i * P); seed = 700 + i * 13 + s * 3 + t * 5; near = t > 0 and i < 4 or i == 0
                with node(f"{key}{'N' if t > 0 else 'S'}{i}", (s * (F + 2.36), H, z), ry(-s * pi / 2)):
                    plot(seed, near, i % 4 == 2)
                    if i % 2: tree(-4.44, 0, -.6, 4.9, seed, .45, True)
            for i in range(4):          # 横切る道にそった家
                x = s * (F + 13.2 + P / 2 + i * P)
                with node(f"Side{key}{'N' if t > 0 else 'S'}{i}", (x, H, t * (C + G + 2.36)), ry(pi if t > 0 else 0)): plot(820 + i * 7 + s + t * 3, False, i % 3 == 1)
        with node("Horizon" + key):
            for i in range(-6, 7):
                x, z = 25 * s, i * 12.6; h = rng.uniform(5, 11)
                if abs(z) < 8: continue
                box("Plaster", x, h * .5, z, 8.6, h, 11.6, c=rng.choice(["c6b8a2", "d5d1c2", "ccc6bf"])); box("Cement", x, h, z, 8.86, .3, 11.9)
            for t in (1, -1):
                for k in range(4):
                    h = rng.uniform(5, 9); box("Plaster", s * 8.6, h * .5, t * (84 + 9.3 * k), 9, h, 8.9, c=rng.choice(["ccb89c", "e2dcd3", "b8bfc1"])); box("Cement", s * 8.6, h, t * (84 + 9.3 * k), 9.6, .29, 9.2)
        h = 9; box("Plaster", s * 70, h * .5, 0, 9, h, 60, c="cfc8ba")
    for t in (1, -1): box("Plaster", 0, 6, t * 122, 40, 12, 8, c="c9c6bf")
    # 角の低い塀（十字路の見通しをよくして、横切る車が見えるように）
    with node("Corners"):
        for s in (1, -1):
            for t in (1, -1):
                box("Block", s * (F + 6.4), .45, t * (C + G + .16), 12.4, .9, .15, step=.62); box("Cement", s * (F + 6.4), .92, t * (C + G + .16), 12.5, .06, .2)
def wires():
    with node("Lines"):
        for z in range(-50, 71, 20):
            if abs(z) < 5: continue
            with pose((-F - .35, .02, z), ry(pi / 2)): pole(0, 0, z % 40 == 10)
        for a, b in [(z, z + 20) for z in range(-50, 70, 20)]:
            for h, dx in [(11.405, -1.134), (11.405, 0), (11.405, 1.134), (9.59, -.81), (6.66, .41)]:
                tube("Black", [(dx - F - .35, h - .65 * sin(pi * t), a + (b - a) * t) for t in np.linspace(0, 1, 18)], .014, 5)
def build():
    palette(); surfacing(); branch_atlas(); photo("Brick", "brick_wall_09", 2.39, "ffefe7", .45, 1024)
    road(); houses(); glazing(); wires()
    save("street", 0 if "--draft" in sys.argv else 20, dict(units="metres", halfWidth=W, crossing=C, name="crossroads", ground=0))
build()
