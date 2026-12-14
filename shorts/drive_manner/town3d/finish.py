"""Original texture synthesis, PBR channel packing, and type for the set."""

from mesh import *
from sources import src, tex
import cv2
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(2)


def image(id, ar, quality=88, alpha=False):
    im = ar if isinstance(ar, Image.Image) else Image.fromarray(ar.astype("uint8"))
    out = BytesIO()
    if alpha:
        im.save(out, "PNG", compress_level=6)
    else:
        im.convert("RGB").save(out, "JPEG", quality=quality, subsampling=0 if quality > 92 else 2)
    return texture(id, out.getvalue())


def clip(a):
    return np.clip(a, 0, 255).astype("uint8")


def read(n, kind="diff", w=None):
    ar = cv2.imread(str(src(n, kind)))[:, :, ::-1]
    if w and w != ar.shape[1]:
        ar = cv2.resize(ar, (w, w), interpolation=cv2.INTER_AREA)
    return ar


def fb(rng, w, h, s, sy=None):
    a = rng.standard_normal((max(2, round(h / (sy or s))), max(2, round(w / s))), dtype="f")
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)


def ph(m, n, tile, mod=(1, 1, 1), strength=0.7, width=1024, rough=1, arm=True, coat=0, both=False):
    ar = read(n, w=width)
    ar = clip(ar * V(mod))
    diff = image(m + " / color", ar, 90)
    nor = image(m + " / normal", read(n, "nor_gl", width), 90) if "nor_gl" in tex[n][1] else None
    orm = None
    if "arm" in tex[n][1] and arm:
        a = read(n, "arm", min(1024, width))
        a[:, :, 2] = 0
        orm = image(m + " / occlusion roughness metal", a, 82)
    mat(m, diff=diff, nor=nor, arm=orm, tile=tile, strength=strength, rough=rough, coat=coat, both=both)


BAYS = [-6.25 + 2.5 * j for j in range(6)]
LEFT = -11
WIDTH = 22
DEPTH = 14
STOP_Z = 2.84
PAINT_END = 7.72


def asphalt():
    # Metre scale fields over the whole lot; an independent UV set retains the fine stone bump.
    path = Path(".cache/pavement.jpg")
    if path.exists() and path.stat().st_mtime > Path(__file__).stat().st_mtime:
        return texture("Lot / markings aggregate and repairs", path.read_bytes())
    rng = np.random.default_rng(123)
    R = Random(551)
    W, H = 4096, 2608
    P = W / WIDTH

    def pos(x, z):
        return (round((x - LEFT) * P), round(z * H / DEPTH))

    def field(s, t=None):
        return fb(rng, W, H, s, t)

    def patch(name, rep):
        g = cv2.cvtColor(read(name), cv2.COLOR_RGB2GRAY)
        g = cv2.resize(g, (rep, rep), interpolation=cv2.INTER_AREA).astype("f")
        g = g - g.mean()
        return np.tile(g, (1 + H // rep, 1 + W // rep))[:H, :W]

    # Local aggregate, broad binder fading, faint tyre paths.
    gravel = patch("clean_asphalt", 460)
    chip = patch("asphalt_02", 612)
    wear = patch("asphalt_04", 1950)
    fieldA = field(178)
    shade = (
        82
        + 1.23 * gravel
        + 0.38 * chip
        + 0.55 * wear
        + field(910) * 3.7
        + fieldA * 3.5
        + field(29) * 2
        + field(1) * 5
    )
    Xs = np.arange(W, dtype="f") / P + LEFT
    Zs = np.arange(H, dtype="f")[:, None] * DEPTH / H
    shade -= 11 * np.exp(-(np.maximum(Zs - 1.82, 0) * 3.8))
    shade -= 12 * np.exp(-(WIDTH * 0.5 - abs(Xs)) * 3.0)
    marks = np.zeros_like(shade)
    oils = np.zeros_like(shade)
    shadows = np.zeros_like(shade)
    for x in BAYS:
        for dx in [-0.73, 0.73]:
            cen = x + dx
            for repeat in range(4):
                x1 = cen + R.uniform(-0.16, 0.16)
                z1 = R.uniform(2.95, 4.1)
                x2 = x1 + R.uniform(-0.28, 0.28)
                cv2.line(
                    marks,
                    pos(x1, z1),
                    pos(x2, R.uniform(6, 8.5)),
                    R.random() * 5 + 1,
                    int(P * R.uniform(0.11, 0.22)),
                )
            cv2.rectangle(
                shadows, pos(cen - 0.295, STOP_Z - 0.095), pos(cen + 0.295, STOP_Z + 0.10), 35, -1
            )
        for r in range(R.randint(2, 7)):
            xx = x + R.uniform(-0.46, 0.46)
            zz = R.choice([3.42, 5.78]) + R.uniform(-0.44, 0.36)
            k = R.uniform(0.022, 0.23)
            for i in range(19):
                px = xx + R.gauss(0, k * 0.53)
                pz = zz + R.gauss(0, k * 0.6)
                cv2.circle(
                    oils,
                    pos(px, pz),
                    max(1, int(R.triangular(0.004, 0.7, 0.013) * k * P)),
                    R.uniform(0.14, 0.58),
                    -1,
                )
    for x in BAYS:
        cv2.rectangle(shadows, pos(x - 0.924, 4.55), pos(x + 0.924, 5.05), 51, -1)
        # The narrow sealed feed channel runs back from each drive unit.
        cv2.line(shadows, pos(x + 0.817, 4.61), pos(x + 0.817, 2.15), 19, 3)
    cv2.rectangle(shadows, pos(-9.17, 6.13), pos(-8.07, 6.77), 35, -1)
    shade -= cv2.GaussianBlur(marks, (0, 0), 12)
    shade -= cv2.GaussianBlur(shadows, (0, 0), 6) + 0.42 * cv2.GaussianBlur(shadows, (0, 0), 20)
    oils = cv2.GaussianBlur(oils, (0, 0), 1.4) * 0.68 + cv2.GaussianBlur(oils, (0, 0), 8) * 0.76
    shade *= 1 - np.clip(oils * (0.94 + field(5) * 0.13 + field(1) * 0.11), 0, 0.64)
    # Shrinkage cracks, seal coat and a few fine side fractures.
    cracks = np.zeros((H, W), "uint8")

    def fracture(x, z, t, length, w, branch):
        steps = max(2, int(length / 0.048))
        heading = t
        path = [pos(x, z)]
        for j in range(steps):
            heading = 0.86 * heading + 0.14 * t + R.gauss(0, 0.32)
            a = heading + R.gauss(0, 0.4)
            l = R.uniform(0.022, 0.074)
            x += cos(a) * l
            z += sin(a) * l
            path.append(pos(x, z))
            if branch and R.random() < 0.045:
                fracture(x, z, a + R.choice([-1.22, 1.22]), R.uniform(0.2, 1.8), max(1, w - 1), branch - 1)
        cv2.polylines(cracks, [np.int32(path)], False, R.randint(80, 160), w, cv2.LINE_AA)

    for v in [
        (-9, 10.36, -0.4, 6.1, 2),
        (-3.6, 2, 0.89, 5.1, 1),
        (-0.46, 4.98, -0.07, 3.1, 1),
        (7.41, 2, 1.7, 8, 2),
        (4.2, 13.5, 3.63, 4, 2),
        (-7, 4, 0.1, 2.4, 2),
        (1, 8.6, 0.67, 1.85, 1),
    ]:
        fracture(*v, 2)
    a = cracks.astype("f") / 255
    shade *= 1 - np.clip(
        0.93 * a + 0.6 * cv2.GaussianBlur(a, (0, 0), 2) + 0.29 * cv2.GaussianBlur(a, (0, 0), 8), 0, 0.8
    )
    paint = np.zeros((H, W), "uint8")
    for i in range(7):
        x = -7.5 + i * 2.5
        cv2.rectangle(paint, pos(x - 0.055, 2.3), pos(x + 0.055, PAINT_END), 255, -1)
        cv2.rectangle(paint, pos(x - 0.19, PAINT_END - 0.1), pos(x + 0.19, PAINT_END), 255, -1)
    cv2.rectangle(paint, pos(-7.555, 2.30), pos(7.555, 2.395), 255, -1)
    # Long painted numerals stay legible from a low car camera.
    digit = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 190, index=0)
    for i, x in enumerate(BAYS, 1):
        stencil = Image.new("L", (160, 256))
        ImageDraw.Draw(stencil).text((80, 128), str(i), font=digit, fill=255, anchor="mm")
        silhouette = stencil.crop(stencil.getbbox()).resize((78, 130), Image.Resampling.LANCZOS)
        u, v = pos(x, 7.06)
        paint[v - 65 : v + 65, u - 39 : u + 39] = np.array(silhouette)
    erode = cv2.distanceTransform(paint, cv2.DIST_L2, 3)
    grain = field(1)
    damage = (
        field(4) * 0.53 + grain * 0.50 + field(14) * 0.34 + fieldA * 0.26 + field(47) * 0.31 + 0.016 * chip
    )
    fac = np.clip((erode * 0.54 - 0.12 + damage), 0, 1) * np.clip((1.59 + damage) * 2, 0, 1)
    fac *= paint.astype("f") / 255
    paintval = 211 + fieldA * 4 + damage * 8 + 12 * grain + gravel * 0.93
    ret = np.stack(
        [
            clip((shade + offset) * (1 - fac) + (paintval + j) * fac)
            for offset, j in [(0, 2), (0.2, 1), (1.7, -6)]
        ],
        2,
    )
    name = image("Lot / markings aggregate and repairs", ret, 92)
    path.write_bytes(S.maps[name])
    return name


def atmosphere():
    hdr = cv2.imread("out/day.hdr", -1)[:, :, ::-1]
    # Same sky as the environment map; hide the source panorama below the horizon.
    h, w = hdr.shape[:2]
    elev = np.arange(h)[:, None, None] / h
    strength = np.clip((0.487 - elev) / 0.065, 0, 1)
    col = np.clip(hdr * 1.03, 0, 12)
    col = col * (2.51 * col + 0.03) / (col * (2.43 * col + 0.59) + 0.14)
    col = np.minimum(col, 1) ** (1 / 2.2)
    col = col * strength + (1 - strength) * [0.86, 0.92, 0.97]
    key = image("High clouds", clip(col * 255), 93)
    mat("Day sky", diff=key, unlit=True, ao=0, cast=False)
    with node("Sky"):
        u, v = np.meshgrid(np.linspace(0, 1, 81), np.linspace(0.65, 0, 29))
        t = (u - 0.5) * tau + SUN_ROT
        a = (0.5 - v) * pi
        p = np.stack([np.cos(t) * np.cos(a), np.sin(a), np.sin(t) * np.cos(a)], -1)
        surface("Day sky", 132 * p, np.stack([u, v], -1), norm=-p)


SUN_ROT = 1.66


def palette():
    ph("Brick", "brick_wall_09", 1.87, (0.92, 0.765, 0.677), 1.03, 1536)
    ph("Timber", "lacquered_cherry_wood", 1.26, (2.21, 2.03, 2.01), 0.55, 1536, coat=0.16)
    ph("Oak", "oak_wood_planks", 1.26, (0.83, 0.78, 0.68), 0.42, 1024, coat=0.12)
    ph("Floor", "wooden_floor_02", 1.97, (0.73, 0.69, 0.62), 0.71)
    ph("Cement", "concrete_floor_01", 1.7, (1.48, 1.59, 1.83), 0.57)
    ph("Lime", "white_plaster_02", 2.3, (1.51, 1.45, 1.38), 0.46)
    ph("Roof", "grey_roof_tiles", 3.05, (0.77, 0.84, 0.91), 1, 768, rough=0.69)
    ph("Pavers", "terracotta_floor_tiles", 2.06, (1.91, 2.57, 2.9), 0.67)
    ph("Bark", "japanese_zelkova_bark", 1.16, (0.58, 0.56, 0.57), 0.83, 512, rough=0.94)
    ph("Block", "concrete_block_wall", 2.8, (2.01, 2.13, 2.52), 1, 768, rough=0.85)
    ph("Soil", "gravel_floor_03", 1.22, (0.65, 0.56, 0.42), width=512, rough=0.95)
    ph("Tar", "clean_asphalt", 2.3, (1.08, 1.09, 1.11), 0.92, 1536)
    mat(
        "Parking",
        diff=asphalt(),
        nor="Tar / normal",
        arm="Tar / occlusion roughness metal",
        second=True,
        strength=0.98,
        rough=1,
        ao=0,
    )
    mat(
        "OakDark",
        "9b8373",
        0.83,
        diff="Oak / color",
        nor="Oak / normal",
        arm="Oak / occlusion roughness metal",
        tile=1.17,
        strength=0.56,
        coat=0.16,
    )
    mat("Ivory", "fff3d7", 0.54)
    mat("White", "f0efea", 0.58)
    mat("Paper", "fff9e6", 0.83, both=True)
    mat("Plaster", "ffffff", 0.88, diff="Lime / color", nor="Lime / normal", strength=0.38, tile=3.6)
    mat("Black", "161916", 0.59)
    mat("Rubber", "201f1a", 0.83)
    mat("Paint", "ffffff", 0.54)
    mat("Paint2", "ffffff", 0.72, both=True)
    mat("Metal", "ffffff", 0.36, 0.63)
    mat("Iron", "282e2a", 0.5, 0.61)
    mat("Zinc", "a2a39a", 0.47, 0.7)
    mat("Rail", "e2e0d5", 0.39, 0.32)
    mat("Nickel", "ccced0", 0.26, 0.91)
    mat("Bronze", "583c22", 0.33, 0.76)
    mat("Brass", "dda559", 0.285, 0.86, coat=0.18)
    mat("Gold", "ecc078", 0.21, 0.89)
    mat("Green", "17473b", 0.42, coat=0.17)
    mat("Jade", "226553", 0.47)
    mat("Wine", "682b1c", 0.49, coat=0.12)
    mat("Trim", "34261d", 0.31, 0.35)
    mat("Grate", "474643", 0.63, 0.69)
    mat("Glass", "abced6", 0.083, 0.29, alpha=0.189, both=True, cast=False, ao=0, coat=0.48, cr=0.115)
    mat("CaseGlass", "c8f5f1", 0.062, 0.27, alpha=0.112, both=True, cast=False, ao=0, coat=0.86, cr=0.08)
    mat("Rim", "76b8a4", 0.13, 0.1, alpha=0.62, both=True, ao=0)
    mat("Tint", "285062", 0.22, 0.48, coat=0.7)
    mat("Amber", "dc8d37", 0.2, 0.21, alpha=0.57, both=True, ao=0)
    mat("Warm", "fff0ce", 0.27, em="ffb968", glow=3.2, ao=0)
    mat("Bulb", "fff8ef", 0.35, em="ffdeaa", glow=5, ao=0)
    mat("Milk", "fff4da", 0.24, coat=0.3)
    mat("Terra", "c17551", 0.74, nor="Lime / normal", strength=0.47, tile=0.38)
    mat("Ceramic", "ffffff", 0.19, coat=0.56)
    mat("Leather", "6b2822", 0.42, nor="Lime / normal", strength=0.72, tile=0.22, coat=0.11)
    mat("Enamel", "153931", 0.22, 0.32, coat=0.55)
    rng = np.random.default_rng(25)
    a = fb(rng, 512, 512, 1) * 7 + fb(rng, 512, 512, 4) * 2 + fb(rng, 512, 512, 17) * 2
    a += np.sin(np.arange(512) * pi * 0.66) * 4
    fabric = image("Cotton canvas", clip(a[..., None] + [234, 234, 224]), 87)
    mat("Canvas", diff=fabric, nor="Lime / normal", strength=0.42, tile=0.76, rough=0.85, both=True)
    mat("Linen", diff=fabric, nor="Lime / normal", strength=0.28, tile=0.37, rough=0.95, both=True)


def shadow_texture():
    x, y = np.mgrid[-1:1:192j, -1:1:192j]
    r = np.hypot(x, y)
    a = clip(218 * (1 - np.clip((r - 0.33) / 0.65, 0, 1) ** 1.24) ** 3)
    t = np.zeros((192, 192, 4), "uint8")
    t[:, :, :3] = [39, 23, 16]
    t[:, :, 3] = a
    mat("Contact", alpha=0.65, diff=image("Occlusion", t, alpha=True), ao=0, cast=False, unlit=True)
