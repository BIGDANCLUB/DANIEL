"""DM-010 の舞台：高速道路のサービスエリアの駐車場。→ out/sa.glb
金森の区画＝中心 x=0、z −5.6〜0（青くぬるのは stage.mjs）。前の通路＝z 0〜7.6。店＝z 17 から。"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pickup3d")); sys.dont_write_bytecode = True
import asset
asset.OUT = HERE / "out"; asset.TMP = HERE / ".tmp"; asset.OUT.mkdir(exist_ok=True); asset.TMP.mkdir(exist_ok=True)
from asset import save
from geometry import palette, photo, V, np, box, pose, node, mat, rx, ry, cyl, tube, surface, pi, sin, cos, Random
from roadbed import surfacing
from plants import branch_atlas, tree, hedge
from pavement import cover
rng = Random(1010)
def asphalt(x0, x1, z0, z1, c):
    x, z = np.meshgrid(np.linspace(x0, x1, max(6, int((x1 - x0) / 1.2))), np.linspace(z1, z0, max(4, int(z1 - z0) + 1)))
    surface("Asphalt", np.stack([x, x * 0, z], 2), np.stack([(x + 4) / 8, z / 24], 2), uv2=np.stack([x, z], 2) / 2.64, c=c)
def ground():
    with node("Ground"):
        box("Cement", 0, -.21, 10, 160, .34, 120, c=.7)
        asphalt(-46, 46, -5.75, 13.1, 1.18); box("Plaster", 0, -.03, -36, 160, .1, 54, c="7f9a62", step=4); box("Plaster", -76, .02, 20, 60, .1, 90, c="86a068", step=4); box("Plaster", 76, .02, 20, 60, .1, 90, c="86a068", step=4)
        for s in (-1, 1):
            for i in range(9): tree(s * (47.5 + rng.uniform(0, 3)), .05, -8 + i * 5.2, rng.uniform(5, 7.5), 90 + i + 20 * s, .95, True)
            hedge(s * 46.6, .02, 4, .8, 24, 1.0, 130 + s)
        for x, z in [(-7.4, 4.1), (9.3, 3.2), (3.4, 6.3)]: cover(x, z)
        # 店の前の歩道（タイル）
        for i in range(46):
            for j in range(3): box("Cement", -45 + i * 2, .05, 14.1 + j * 1.3, 1.985, .13, 1.285, .006, c=rng.uniform(.84, 1.02), off=(rng.random(), rng.random()))
        for i in range(46): box("Cement", -45 + i * 2, .06, 13.3, 1.98, .17, .2, .02, c=.95)
    with node("Rear"):
        for i in range(46): box("Cement", -45 + i * 2, .06, -5.85, 1.98, .17, .2, .02, c=.92)
        box("Cement", 0, -.02, -7.6, 92, .12, 3.4, c=.58)
        for i in range(15): hedge(-42 + i * 6, .02, -6.5, 5.6, .72, .72, 40 + i)
        for i in range(23): box("Block", -44 + i * 4, .82, -7.35, 3.97, 1.64, .16, step=.66, c=.97)
        box("Cement", 0, 1.68, -7.35, 92, .08, .24)
        for i in range(12): tree(-40 + i * 7.4 + rng.uniform(-1, 1), .02, -8.9 + rng.uniform(-.4, .5), rng.uniform(5.2, 7.2), 60 + i, .85, True)
    with node("Stops"):          # 車止め
        for i in range(-13, 14):
            for s in (-.48, .48):
                if i in (1,): continue
                box("Cement", i * 3.1 + s, .055, -4.98, .58, .11, .16, .03, c=1.05)
def building():
    with node("Building", (0, .1, 17)):
        # 横長の平屋。ガラスの正面、木の庇
        box("Plaster", 0, 2.6, 7, 50, 5.2, 13, c="e9e2d3", step=3); box("Cement", 0, 5.32, 6.6, 51.4, .34, 14.6, c=.9)
        box("OakDark", 0, 3.42, -.75, 50.6, .16, 2.7, step=1.4, c=1.35); box("Trim", 0, 3.40, -2.08, 50.7, .24, .09, c=.9)
        for i in range(21):
            x = -24 + i * 2.4
            box("Trim", x, 1.65, .42, .10, 3.1, .12)
            if i < 20 and i not in (9, 10):
                box("Tint", x + 1.2, 1.75, .47, 2.3, 2.75, .03, c=1.5); box("Cement", x + 1.2, .2, .44, 2.3, .4, .14, c=.8)
        box("Tint", 0, 1.6, .47, 4.7, 3.0, .03, c=2.1)      # 自動ドア
        for x in (-2.36, -.02, .02, 2.36): box("Metal", x, 1.6, .43, .05, 3.0, .05)
        for i in range(9): cyl("Pole", -24 + i * 6, 1.7, -1.75, .075, 3.4, 14, c="d8d2c4")
        # 自動はんばい機とベンチ
        for i, c in enumerate(["d94a3a", "3b78b8", "e8e6df"]):
            box("White", 7.3 + i * 1.12, .98, -.02, 1.02, 1.9, .74, .03, c=c); box("Black", 7.3 + i * 1.12, 1.28, -.40, .84, .95, .02); box("Black", 7.3 + i * 1.12, .32, -.40, .7, .22, .02)
            for r in range(3):
                for k in range(6): box("Paint", 6.96 + i * 1.12 + k * .135, 1.0 + r * .30, -.425, .065, .17, .04, .012, c=rng.choice(["d9483b", "4f8f4b", "3f74ad", "e3b13c", "efeae0", "6b4a34"]))
        for x in (-8.5, -5.2, 13):
            box("OakDark", x, .44, -.9, 1.8, .07, .44, c=1.5); [box("Iron", x + s, .2, -.9, .06, .42, .36) for s in (-.7, .7)]
    with node("Hills"):
        for k, (x, h, w, z, c) in enumerate([(-60, 17, 60, 78, "8fa58d"), (-16, 23, 74, 88, "9db0a2"), (38, 19, 66, 82, "879f88"), (78, 25, 60, 92, "a4b5aa")]):
            n = 25; u = np.linspace(-1, 1, n); prof = h * (np.cos(u * pi / 2) ** 1.25) * (1 + .06 * np.sin(u * 11 + k))
            surface("Plaster", np.stack([np.stack([x + u * w / 2, prof * 0 - 1, u * 0 + z], 1), np.stack([x + u * w / 2, prof, u * 0 + z + 4], 1)], 0), c=c, rev=True)
        for k, (x, h, w) in enumerate([(-50, 13, 60), (0, 17, 70), (52, 14, 64)]):
            n = 25; u = np.linspace(-1, 1, n); prof = h * (np.cos(u * pi / 2) ** 1.2) * (1 + .05 * np.sin(u * 13 + k))
            surface("Plaster", np.stack([np.stack([x + u * w / 2, prof * 0 - 1, u * 0 - 62], 1), np.stack([x + u * w / 2, prof, u * 0 - 66], 1)], 0), c="8ea48e")
def lamps():
    with node("Lamps"):
        for x in (-21, -7.75, 10.85, 24):
            cyl("Pole", x, 3.4, 6.9 if abs(x) > 15 else -5.95, .065, 6.8, 12, c="c9ced0"); z = 6.9 if abs(x) > 15 else -5.95
            box("Metal", x, 6.84, z + .45, .20, .09, 1.15, .02); box("Lamp", x, 6.78, z + .75, .16, .02, .5)
def build():
    palette(); surfacing(); branch_atlas(); photo("Brick", "brick_wall_09", 2.39, "ffefe7", .45, 1024); mat("Lamp", "fff6e0", .3, 0, em="fff1cc", glow=.5)
    ground(); building(); lamps()
    save("sa", 0 if "--draft" in sys.argv else 16, dict(units="metres", name="service area", ground=0))
build()
