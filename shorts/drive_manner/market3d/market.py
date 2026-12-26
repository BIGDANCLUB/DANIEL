"""DM-012 の舞台：スーパーの駐車場。→ out/market.glb（sa3d/sa.py から）
得田さんの車＝中心 x=0、z −5.6〜0。前の通路＝z 0〜7.6。店＝z 17 から。"""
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
rng = Random(1212)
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
        # スーパー：横長の2階だて風の箱。緑の帯の看板、ガラスの正面、店先の野菜台
        box("Plaster", 0, 3.3, 7, 52, 6.6, 13, c="efe9dc", step=3); box("Cement", 0, 6.72, 6.6, 53, .34, 14.4, c=.95)
        box("Paint", 0, 5.05, .30, 52.2, 1.9, .34, c="2f8f4e"); box("Paint", 0, 4.02, .30, 52.2, .14, .36, c="f2b632")
        for k in range(26): box("Paint", -25 + k * 2, 3.52, -.72, 1.99, .06, 2.3, c="2f8f4e" if k % 2 else "f4f1e6")          # しま模様のひさし
        for k in range(26): box("Paint", -25 + k * 2, 3.38, -1.86, 1.99, .30, .05, c="2f8f4e" if k % 2 else "f4f1e6")
        for i in range(21):
            x = -24 + i * 2.4
            box("Trim", x, 1.65, .42, .10, 3.1, .12)
            if i < 20 and i not in (9, 10):
                box("Tint", x + 1.2, 1.75, .47, 2.3, 2.75, .03, c=1.7); box("Cement", x + 1.2, .2, .44, 2.3, .4, .14, c=.85)
        box("Tint", 0, 1.6, .47, 4.7, 3.0, .03, c=2.3)
        for x in (-2.36, -.02, .02, 2.36): box("Metal", x, 1.6, .43, .05, 3.0, .05)
        # 店先の台（野菜は stage.mjs）
        for i, x in enumerate((-9.6, -7.6, -5.6, 5.6, 7.6, 9.6)):
            box("OakDark", x, .42, -.55, 1.84, .10, 1.0, step=1.2, c=1.6); [box("OakDark", x + a, .2, -.55 + b, .08, .42, .08, c=1.3) for a in (-.84, .84) for b in (-.42, .42)]
            for a in (-.46, .46): box("OakDark", x + a, .56, -.55, .88, .18, .94, .01, c=1.9)
        # カート
        for i in range(7):
            x = 13.2 + i * .24
            for s in (-.24, .24): tube("Metal", [(x - .3, .10, -.6 + s), (x + .3, .10, -.6 + s), (x + .36, .92, -.6 + s)], .013); tube("Metal", [(x - .36, .78, -.6 + s), (x + .30, .62, -.6 + s)], .011)
            tube("Iron", [(x + .36, .96, -.86), (x + .36, .96, -.34)], .017)
            for k in range(5): tube("Metal", [(x - .36 + k * .15, .78 - .03 * k, -.84), (x - .36 + k * .15, .50, -.6), (x - .36 + k * .15, .78 - .03 * k, -.36)], .006)
    with node("Town"):
        r = Random(77)
        for k in range(15):
            x = -66 + k * 9.4; h = r.uniform(5, 13); c = r.choice(["d9d2c4", "c7ccd0", "e3dccf", "bfb5a6", "cfd6cf"]); z = 52 + r.uniform(0, 14); box("Plaster", x, h / 2, z, 8, h, 8, c=c, step=3)
            z = -24 - r.uniform(0, 10); h = r.uniform(5, 11); box("Plaster", x, h / 2, z, 8, h, 8, c=c, step=3); box("Roof" if False else "Cement", x, h + .12, z, 8.4, .24, 8.4, c=.7)
            for f in range(int(h // 3)):
                for q in (-2.4, 0, 2.4): box("Tint", x + q, 1.7 + f * 2.9, z + 4.02, 1.3, 1.25, .04, c=1.5); box("Trim", x + q, 1.7 + f * 2.9, z + 4.0, 1.44, 1.39, .04)
def gate():
    """出口（x −21 の通路）：島、精算機、バー。バーは stage.mjs で動かす"""
    with node("Gate"):
        box("Cement", -21.4, .08, 1.9, 3.6, .16, 1.05, .05, c=1.0)
        for x in (-22.9, -19.9):
            cyl("Paint", x, .55, 1.9, .075, .95, 14, c="f0b51d"); cyl("Black", x, .62, 1.9, .078, .12, 14)
        box("White", -20.75, .92, 1.9, .62, 1.52, .56, .04, c="f1f3f2"); box("Paint", -20.75, 1.60, 1.9, .64, .22, .58, .03, c="2f6fb2")
        box("Paint", -22.1, .60, 1.9, .34, 1.0, .40, .03, c="e9e9e4")
def lamps():
    with node("Lamps"):
        for x in (-21, -7.75, 10.85, 24):
            cyl("Pole", x, 3.4, 6.9 if abs(x) > 15 else -5.95, .065, 6.8, 12, c="c9ced0"); z = 6.9 if abs(x) > 15 else -5.95
            box("Metal", x, 6.84, z + .45, .20, .09, 1.15, .02); box("Lamp", x, 6.78, z + .75, .16, .02, .5)
def build():
    palette(); surfacing(); branch_atlas(); photo("Brick", "brick_wall_09", 2.39, "ffefe7", .45, 1024); mat("Lamp", "fff6e0", .3, 0, em="fff1cc", glow=.5)
    ground(); building(); gate(); lamps()
    save("market", 0 if "--draft" in sys.argv else 16, dict(units="metres", name="supermarket", ground=0))
build()
