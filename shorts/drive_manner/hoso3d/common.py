"""DM-020. Y-up geometry in metres, shared with the nursery street."""

import sys, io
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TMP = ROOT / ".tmp"
TOWN = ROOT.parent / "town3d"
sys.path[:0] = [str(TOWN), str(TOWN / ".cache/packages")]
from mesh import (
    S,
    V,
    X,
    Y,
    Z,
    np,
    sin,
    cos,
    pi,
    tau,
    sqrt,
    Random,
    rgb,
    unit,
    mat,
    texture,
    node,
    pose,
    rx,
    ry,
    rz,
    panel,
    surface,
    box,
    beam,
    torus,
    lathe,
    ell,
    cyl,
    tube,
    bez,
    smooth_profile,
    flatten,
    occlusion,
)
from PIL import Image, ImageDraw, ImageFont

teal, coral, sun, ivory = "398f8b", "e46f55", "f6b74a", "fff5d8"
colors = [teal, coral, sun, "94bd65", "6cacbc", "f2a080"]


def font(size, weight="Bold"):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc", size, index=0)


def ink(name, im, png=False, **kw):
    f = io.BytesIO()
    im.save(f, "PNG" if png else "JPEG", quality=94, subsampling=0)
    return mat(name, diff=texture(name, f.getvalue()), **kw)


def photo(name, src, size, scale, rough=0.7):
    path = next((TOWN / ".cache/polyhaven").glob(src + "_diff_*jpg"))
    ink(
        name,
        Image.open(path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS),
        tile=scale,
        rough=rough,
    )


def basics():
    mat("Enamel", rough=0.39)
    mat("Powder coat", rough=0.52, metal=0.17)
    mat("Nickel", "bfc9ca", 0.29, 0.76)
    mat("Graphite", "253039", 0.45, 0.25)
    mat("Rubber", "1b1c21", 0.78)
    mat("Paper", rough=0.86)
    mat("Cotton", rough=0.93, both=True)
    mat("Leaf", rough=0.54, both=True)
    mat("Clay", rough=0.81)


def disc(m, x, y, z, r, d, c=1, n=32, b=0.001):
    with pose((x, y, z), rx(pi / 2)):
        cyl(m, 0, 0, 0, r, d, n, c, b)


def ring(m, x, y, z, r, t, c=1, n=40):
    with pose((x, y, z), rx(pi / 2)):
        torus(m, 0, 0, 0, r, t, n, 8, c)


def pot(x, y, z, s=1, seed=13, paint="cb7452", blooms=False):
    R = Random(seed)
    with pose((x, y, z), scale=s):
        lathe(
            "Clay",
            0,
            0,
            0,
            [
                (0, 0),
                (0.099, 0),
                (0.111, 0.007),
                (0.14, 0.19),
                (0.148, 0.193),
                (0.148, 0.216),
                (0.141, 0.22),
                (0.128, 0.218),
                (0.125, 0.201),
            ],
            32,
            paint,
        )
        torus("Clay", 0, 0.168, 0, 0.136, 0.004, 32, 6, "ffdda1")
        cyl("Clay", 0, 0.197, 0, 0.129, 0.011, 24, "49322a")
        for i in range(12 if blooms else 16):
            a = i * 2.4
            with pose(r=ry(a)):
                h = R.uniform(0.085, 0.24) if blooms else 0.074 + i * 0.028
                w = R.uniform(0.11, 0.235) if i < 11 else R.uniform(0.08, 0.15)
                o = V([0, 0.2, 0.033])
                p = V([0, 0.2 + h, w * 0.58])
                tube(
                    "Leaf",
                    bez(o, [0, 0.2 + h * 0.7, 0.046], p, k=5),
                    [0.004, 0.004, 0.003, 0.003, 0.002],
                    5,
                    "618044",
                )
                for side in [-1, 1]:
                    with pose(p, ry(0.48 * side) @ rx(0.29 if i < 7 else -0.4)):
                        l = R.uniform(0.12, 0.204)
                        t, u = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 5), indexing="ij")
                        q = np.stack(
                            [
                                u * l * 0.3 * np.sin(t * pi) ** 0.7,
                                l * (0.32 * np.sin(t * pi) + 0.13 * t - 0.11 * u * u * np.sin(t * pi)),
                                l * t,
                            ],
                            2,
                        )
                        surface(
                            "Leaf",
                            q,
                            c=rgb(R.choice(["477841", "79a549", "60974a", "98b952", "457a48"]))
                            * (0.69 + 0.29 * t + 0.24 * (u == 0))[..., None],
                            rev=True,
                        )
                if blooms:
                    with pose(p, rx(1.1)):
                        for j in range(5):
                            with pose(r=ry(j * tau / 5)):
                                ell(
                                    "Enamel",
                                    0,
                                    0.006,
                                    0.024,
                                    0.014,
                                    0.009,
                                    0.023,
                                    8,
                                    4,
                                    ["fff4d7", "ff8267", "ffc542"][seed % 3],
                                )
                        ell("Enamel", 0, 0.013, 0, 0.014, 0.01, 0.014, 8, 4, sun)
