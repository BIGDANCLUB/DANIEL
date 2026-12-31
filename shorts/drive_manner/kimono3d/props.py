"""DM-024. python3 -B props.py (Blender bpy), metres, Y up."""

import io
import json
import sys

sys.dont_write_bytecode = True
from exporter import scene, here
from mesh import (
    np,
    V,
    X,
    Y,
    Z,
    rgb,
    unit,
    pose,
    node,
    rx,
    ry,
    rz,
    box,
    beam,
    tube,
    cyl,
    lathe,
    ell,
    torus,
    bez,
    surface,
    panel,
    add,
    mat,
    texture,
    Random,
    sin,
    cos,
    pi,
    tau,
)
from PIL import Image, ImageFont, ImageDraw


def ink(key, im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return texture(key, b.getvalue())


def palette():
    wood = here.parent / "town3d/.cache/polyhaven/oak_wood_planks_diff_1k.jpg"
    mat("Wood", diff=texture("Oak", wood.read_bytes()), tile=1.7, rough=0.87)
    mat("Earth", rough=0.97)
    mat("Paint", rough=0.43, metal=0.12)
    mat("Gold", rough=0.32, metal=0.48, coat=0.25)
    mat("Silk", rough=0.64, both=True)
    mat("Satin", rough=0.78, both=True)
    mat("Rubber", rough=0.86)
    mat("Pearl", rough=0.207, metal=0.29, coat=1, cr=0.057, both=True)
    mat("Scuff", rough=0.94, both=True)


def splinter(a, b, r, color, rng, m="Earth"):
    # Hollow core and a jagged pale end grain.
    a, b = V(a), V(b)
    h = np.linalg.norm(b - a)
    d = unit(b - a)
    u = unit(np.cross(d, Z if abs(d[2]) < 0.9 else X))
    v = np.cross(u, d)
    n = 14
    q = V([u * sin(i * tau / n) + v * cos(i * tau / n) for i in range(n + 1)])
    dz = [rng.uniform(0.12, 2.1) * (-1) ** i for i in range(n)]
    edge = b + np.outer(dz + dz[:1], d) * r
    surface(m, [a + r * q, edge + r * q], c=color, norm=np.array([q, q]))
    surface("Earth", [edge + r * q, edge + 0.68 * r * q], c="ffe6ac")
    end = b - d * min(h * 0.85, 3 * r)
    surface("Earth", [edge + 0.68 * r * q, end + 0.68 * r * q], c="976031", norm=-V([q, q]))
    tube("Earth", [end - d * 0.01, end], 0.71 * r, n, "533420")
    tube("Earth", [a, a + 0.006 * d], 0.999 * r, n, color)


def fence(broken):
    rng = Random(241)
    # Left edge of shrine3d, viewed from the yard. Pole spacing and tones match bamboo().
    with node("FenceBroken" if broken else "FenceOK", (-21, -5 if broken else 0, 0.91), ry(pi / 2)):
        for x in (-0.8925, 0.915):
            if broken:
                end = (1.065 * np.sign(x), 1.24 if x > 0 else 0.95, -0.79 if x > 0 else -1.16)
                tube("Wood", [(x, -0.055, 0), end], 0.084, 9, "91623e")
                tube("Paint", [V(end) - 0.05 * unit(end - V([x, 0, 0])), end], 0.09, 9, "3c352a")
            else:
                cyl("Wood", x, 0.757, 0, 0.084, 1.57, 9, "91623e")
                cyl("Paint", x, 1.545, 0, 0.09, 0.052, 9, "3c352a")
        for j, y in enumerate((0.26, 0.87, 1.34)):
            if not broken:
                tube("Wood", [(-1.6, y, 0.037), (1.6, y, 0.037)], 0.048, 8, "987442")
                continue
            for s in (-1, 1):
                p = V([s * 1.48, y, 0.037])
                q = V(
                    [
                        s * (0.96 + 0.06 * j),
                        y * (0.93 if s == 1 else 0.72),
                        -0.17 - j * (0.27 if s == 1 else 0.46),
                    ]
                )
                end = V([s * (0.23 + 0.12 * j), (0.11, 0.45, 0.79)[j] + s * 0.105, -0.5 - j * 0.39])
                tube(
                    "Wood", [(s * 1.6, y, 0.037), p, (p + q) * 0.5 + [0, 0.028, 0.045], q], 0.048, 8, "987442"
                )
                splinter(q, end, 0.048, "987442", rng, "Wood")
        for i in range(24):
            x = 0.91 - 10.84 + (64.5 + i) * 21.69 / 166
            h = rng.uniform(1.374, 1.496)
            col = rng.choice(["d2ba75", "c2af6d", "ecd085", "ddbf73", "b6a466"])
            a = V([x, -0.049, -0.034])
            if not broken or abs(x) > 1.435:
                cyl("Earth", x, h / 2, -0.034, 0.046, h, 7, col)
            elif abs(x) > 0.83:
                t = (1.49 - abs(x)) / 0.66
                tip = a + V([np.sign(x) * 0.14 * t, h * cos(t * 1.36), -h * sin(t * 1.36)])
                if i % 3 == 0:
                    splinter(a, tip * 0.74, 0.046, col, rng)
                else:
                    tube("Earth", [a, (a + tip) * 0.5 + [0.015, 0, 0.07], tip], 0.046, 7, col)
            else:
                # Shattered stubs below the bumper, longer lengths driven beyond the fence.
                splinter(a, [x + 0.025, rng.uniform(0.014, 0.071), -0.17], 0.044, col, rng)
                b = V([x, -0.005, -0.26])
                end = V([x + rng.uniform(-0.33, 0.33), rng.uniform(0.004, 0.14), -rng.uniform(1.19, 1.59)])
                if i % 3 == 0:
                    end[1] = -0.005
                splinter(b, end, 0.044, col, rng)
        if broken:
            for s in [-1, 1]:
                paths = (
                    [(1.32, 0.07, 1.22, 1.22), (0.97, 0.24, 1.05, 1.64), (1.54, 0.33, 1.44, 1.08)]
                    if s < 0
                    else [(1.11, 0.03, 0.92, 1.03), (1.27, 0.18, 1.1, 1.47), (1.4, 0.08, 1.367, 0.85)]
                )
                for x, z, ex, ez in paths:
                    p = V([s * x, 0.044, z])
                    q = V([s * ex, 0.044, ez])
                    splinter(p, q, 0.045, rng.choice(["ecd085", "ddbf73", "b6a466"]), rng)
                    tube("Earth", [p * 0.65 + q * 0.35, p * 0.63 + q * 0.37], 0.048, 9, "ad9158")
                for j in range(10):
                    p = V([s * rng.uniform(0.85, 1.56), 0.006, rng.uniform(0.19, 1.53)])
                    tube("Earth", [p, p + [rng.uniform(-0.09, 0.09), 0, 0.14]], [0.009, 0.002], 5, "eac782")


def bumper():
    # Copy only the strip of pearl paint between the two intakes. Shared cut with props.mjs.
    b = (here.parent / "pickup3d/out/wagon_empty.glb").read_bytes()
    end = 20 + int.from_bytes(b[12:16], "little")
    doc = json.loads(b[20:end])

    def read(i, width):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        dt = {5123: "<u2", 5125: "<u4", 5126: "<f"}[a["componentType"]]
        return np.frombuffer(b, dt, a["count"] * width, end + 8 + v["byteOffset"]).reshape(-1, width)

    frame = next(n for n in doc["nodes"] if n["name"] == "Frame")
    mesh = next(
        p
        for p in doc["meshes"][frame["mesh"]]["primitives"]
        if doc["materials"][p["material"]]["name"] == "Body"
    )
    p = read(mesh["attributes"]["POSITION"], 3).astype(float)
    n = read(mesh["attributes"]["NORMAL"], 3).astype(float)
    f = read(mesh["indices"], 1).reshape(-1, 3)
    x, y, z = p.T
    inside = (abs(x) < 0.51) & (y > 0.48) & (y < 0.72) & (z > 1.74)
    keep = inside[f].all(1)
    seam = np.intersect1d(f[keep], f[~keep])
    idx, faces = np.unique(f[keep].ravel(), return_inverse=True)
    faces = faces.reshape(-1, 3)
    p, n = p[idx], n[idx]

    def crush(x, y):
        a = (x - 0.172) / 0.209
        b = (y - 0.577 + 0.019 * np.sin(x * 13)) / 0.054
        r = np.hypot(a, b)
        return (
            -0.061 * np.exp(-2 * r * r)
            + 0.011 * np.exp(-17 * (r - 0.85) ** 2)
            - 0.017 * np.exp(-(((x + 0.238) / 0.088) ** 2) - ((y - 0.57) / 0.038) ** 2)
        )

    x, y, z = p.T
    weight = np.where(np.isin(idx, seam), 0.0, 1.0)
    delta = crush(x, y) * weight
    z += delta
    for axis, d in enumerate([(1e-5, 0), (0, 1e-5)]):
        n[:, axis] -= n[:, 2] * (crush(x + d[0], y + d[1]) - crush(x, y)) * weight * 1e5
    add("Pearl", p, unit(n), faces, c=rgb("f4f3f0") * (1 + delta[:, None] * 10))
    # Locate each tapered scrape on the deformed triangulation.
    a, b, c = p[faces].transpose(1, 0, 2)
    u, v = b - a, c - a

    def cross(u, v):
        return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

    den = cross(u, v)
    den[abs(den) < 1e-10] = np.nan

    def skin(x, y):
        d = [x, y, 0] - a
        l, r = cross(d, v) / den, cross(u, d) / den
        hit = (l >= -1e-6) & (r >= -1e-6) & (l + r <= 1.000001)
        return (a[:, 2] + l * u[:, 2] + r * v[:, 2])[hit].max()

    rng = Random(924)
    for j in range(30):
        u0 = rng.uniform(-0.36, -0.218) if j < 8 else rng.uniform(-0.015, 0.294)
        w = rng.uniform(0.028, 0.136)
        y0 = rng.uniform(0.538, 0.609)
        slope = rng.uniform(-0.16, 0.12)
        thick = rng.uniform(0.0008, 0.0048)
        rows = []
        for t in np.linspace(0, 1, 44):
            x = u0 + w * t
            y = y0 + slope * t * w + 0.001 * sin(17 * t + j)
            d = thick * (0.04 + sin(pi * t)) * rng.uniform(0.57, 1.16)
            rows.append([[x, y + s * d, skin(x, y + s * d) + 0.0012 + j * 0.000025] for s in (1, -1)])
        surface("Scuff", rows, c=rng.choice(["443e36", "756457", "9d8667", "c3aaa1", "504e52"]))
    # The fixed black holder covers the unlettered stock plate.
    box("Rubber", 0, 0.416, 1.947, 0.353, 0.181, 0.012, 0.004, "26252c")
    for y in (0.39, 0.436):
        box("Paint", 0, y, 1.954, 0.306, 0.012, 0.005, 0.001, "44414a")
    im = Image.new("RGB", (1024, 512), "#fdf9e8")
    draw = ImageDraw.Draw(im)
    green = "#164036"
    draw.rounded_rectangle((10, 10, 1013, 501), 30, outline=green, width=7)
    for label, y, size in [("〇〇　５００", 102, 126), ("00-24", 318, 284)]:
        font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", size)
        draw.text((512, y), label, font=font, anchor="mm", fill=green)
    mat("Fiction", diff=ink("Number", im), rough=0.52)
    with node("LoosePlate", (-0.108, 0.479, 1.969), rz(-0.32) @ ry(-0.122) @ rx(-0.13)):
        box("Paint", 0.108, -0.063, 0, 0.332, 0.166, 0.007, 0.003, "edece6")
        panel("Fiction", 0.108, -0.063, 0.0037, 0.329, 0.163)
        tube("Paint", [(0, 0, -0.024), (0, 0, 0.009)], 0.006, 12, "abb2ac")
        tube("Rubber", [(0.216, 0, 0.003), (0.216, 0, 0.0045)], 0.005, 12, "26242a")


def pedals():
    with node("Pedals", (600, 0, 0)):
        box("Earth", 0, -0.025, 0.06, 0.86, 0.032, 0.95, 0.006, "22232a")
        box("Rubber", 0, -0.006, 0.11, 0.61, 0.012, 0.567, 0.005, "31303b")
        for j in range(-39, 40):
            box("Rubber", j * 0.0075, -0.0005, 0.1, 0.003, 0.002, 0.53, 0.0008, "454450")
        for s in (-1, 1):
            box("Earth", s * 0.337, 0.174, 0.025, 0.064, 0.40, 0.93, 0.023, "403e48")
            box("Rubber", s * 0.30, 0.001, 0.11, 0.006, 0.005, 0.535, 0.002, "80727a")
        with pose((0, 0.198, -0.263), rx(-0.34)):
            box("Earth", 0, 0, 0, 0.74, 0.51, 0.055, 0.012, "302e36")
            for j in range(-15, 16):
                box("Rubber", j * 0.019, -0.14, 0.028, 0.006, 0.16, 0.005, 0.002, "414048")
        box("Rubber", 0, 0.434, -0.075, 0.74, 0.17, 0.459, 0.04, "302f36")
        box("Rubber", 0, 0.344, -0.098, 0.71, 0.038, 0.429, 0.01, "1a1923")
        tube("Rubber", [(-0.06, 0.395, 0.036), (-0.06, 0.27, -0.232)], 0.072, 22, "23232c")
        with pose((-0.221, 0.095, -0.096), rx(-0.79)):
            box("Rubber", 0, 0, 0, 0.079, 0.18, 0.054, 0.01, "1f1d27")
            for k in range(-5, 6):
                box("Rubber", 0, k * 0.014, 0.027, 0.069, 0.008, 0.005, 0.002, "55535a")
        for gas in [False, True]:
            x = 0.096 if gas else -0.044
            y = 0.119 if gas else 0.134
            z = -0.057 if gas else -0.021
            w, h = (0.052, 0.119) if gas else (0.112, 0.063)
            with node("Accelerator" if gas else "Brake", (x, 0.344, -0.161)):
                dy, dz = y - 0.344, z + 0.161
                path = [
                    (0, 0, 0),
                    (-0.009, -0.059, 0.014),
                    (-0.008, dy + 0.067, dz - 0.091),
                    (0, dy - 0.012, dz - 0.025),
                ]
                for a, b in zip(path, path[1:]):
                    beam("Paint", a, b, 0.022, 0.017, 0.003, "656471")
                with pose((0, dy, dz), rx(-0.85)):
                    box("Paint", 0, 0, -0.017, w + 0.001, h + 0.001, 0.01, 0.004, "898790")
                    box("Rubber", 0, 0, -0.009, w, h, 0.014, 0.006, "19191f")
                    if gas:
                        for j in range(-2, 3):
                            box("Rubber", j * 0.0086, 0, -0.002, 0.0053, h - 0.012, 0.004, 0.0016, "484751")
                    else:
                        for j in range(-2, 3):
                            for s in (-1, 1):
                                with pose((s * 0.025, j * 0.010, -0.002), rz(-s * 0.139)):
                                    box("Rubber", 0, 0, 0, 0.046, 0.005, 0.004, 0.0016, "484751")


def plum(p, r, col, rotation=np.eye(3)):
    with pose(p, rotation):
        for i in range(5):
            with pose(r=rz(i * tau / 5)):
                ell("Silk", 0, 0.55 * r, 0, 0.413 * r, 0.5 * r, 0.15 * r, 10, 5, col)
                tube("Gold", [(0, 0, 0.135 * r), (0, 0.43 * r, 0.16 * r)], 0.025 * r, 5, "fcc85b")
        ell("Gold", 0, 0, 0.14 * r, 0.207 * r, 0.207 * r, 0.116 * r, 10, 5, "ffd968")


def foot():
    with node("Foot", (600.55, 0, 0.11)):
        # Closed oval platform. Heel at Z=0, round toe at Z=-.246.
        def sole(y, scale=1):
            t = np.linspace(0, tau, 65)
            z = np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.79
            x = np.sign(np.sin(t)) * abs(np.sin(t)) ** 0.79
            return np.stack(
                [
                    x * (0.0445 - 0.0045 * z - 0.003 * np.cos(z * pi)) * scale,
                    y + np.maximum(y - 0.011, 0) * 0.265 * z,
                    -0.123 + 0.123 * z * scale,
                ],
                1,
            )

        for m, col, prof in [
            ("Rubber", "49302b", [(0, 0.001), (0, 0.96), (0.002, 0.997), (0.006, 1)]),
            ("Gold", "d99433", [(0.006, 1), (0.011, 1.013), (0.014, 1.013)]),
            ("Gold", "ffda76", [(0.014, 1.013), (0.016, 1), (0.033, 1), (0.036, 0.993)]),
            ("Silk", "9b202a", [(0.036, 0.993), (0.039, 1.006), (0.041, 1.006)]),
            ("Gold", "efb54d", [(0.041, 1.006), (0.044, 1.02), (0.049, 1.01), (0.052, 0.98)]),
            ("Silk", "fff2c6", [(0.052, 0.98), (0.054, 0.91), (0.054, 0.001)]),
        ]:
            surface(m, [sole(*row) for row in prof], c=col, loop=True)
        for y in (0.012, 0.018, 0.034, 0.045):
            tube("Gold", sole(y, 1.014), 0.001, 6, "ffec9a", False)

        # Tabi instep, heel, ankle and two toe pockets.
        def sock(p):
            for j, (_, h, w, d, cz) in enumerate(rings):
                p[j, :, 0] *= w
                p[j, :, 2] = p[j, :, 2] * d + cz
                p[j, :, 1] += 0.101 * (p[j, :, 2] + 0.123) * max(0, 1 - (h - 0.054) / 0.065)
            return p

        rings = [
            (1, 0.05, 0.035, 0.071, -0.092),
            (1, 0.054, 0.042, 0.09, -0.098),
            (1, 0.067, 0.044, 0.093, -0.099),
            (1, 0.08, 0.043, 0.091, -0.097),
            (1, 0.094, 0.04, 0.075, -0.081),
            (1, 0.115, 0.036, 0.054, -0.059),
            (1, 0.14, 0.032, 0.04, -0.049),
            (1, 0.16, 0.031, 0.038, -0.046),
            (1, 0.197, 0.034, 0.041, -0.043),
            (1, 0.26, 0.039, 0.044, -0.044),
        ]
        lathe("Satin", 0, 0, 0, [(r, h) for r, h, *_ in rings], 36, "fffdf9", warp=sock)
        for x, z, w, d in [(-0.027, -0.194, 0.016, 0.041), (0.016, -0.189, 0.027, 0.041)]:
            ell("Satin", x, 0.0615, z, w, 0.022, d, 28, 16, "fffcfa")
        for y in [0.133, 0.143, 0.165, 0.19]:
            with pose((0, y, -0.046), scale=1):
                ring = V(
                    [[0.032 * sin(t), 0.0015 * sin(t * 3), 0.039 * cos(t)] for t in np.linspace(0, tau, 37)]
                )
                tube("Satin", ring, 0.0017, 6, "ece6de", False)
        # Red velvet underside, braided gold edging and small flowers on the straps.
        tube("Silk", [(-0.010, 0.037, -0.199), (-0.010, 0.094, -0.195)], 0.006, 10, "cc172e")
        for side in [-1, 1]:
            curve = bez(
                [-0.01, 0.091, -0.195],
                [0.036 * side, 0.109, -0.181],
                [0.056 * side, 0.089, -0.122],
                [0.038 * side, 0.049, -0.083],
                k=32,
            )
            tube("Silk", curve, 0.011, 14, "ab1230")
            tube("Silk", curve + Y * 0.004, 0.0102, 14, "e73543")
            tube("Gold", curve + [side * 0.007, 0.009, 0], 0.0017, 7, "ffe18c")
            tube("Gold", curve + [-side * 0.006, 0.012, 0], 0.0013, 7, "ffe18c")
            for j in [7, 12, 17, 22]:
                plum(curve[j] + [0.004 * side, 0.013, 0], 0.0052, "fff0bf", rz(-side * 0.39) @ rx(-pi / 2))
        # Broad overlapping furisode hem with scalloped brocade and a pale inner lining.
        with node("Hem", (0, 0.153, -0.05)):

            def cloth(h, t, scale=1):
                r = (0.081 + 0.019 * h + 0.006 * np.sin(6 * t + h * 1.4) + 0.004 * np.cos(9 * t - h)) * scale
                return np.stack(
                    [r * np.sin(t), h + 0.009 * np.sin(t + 0.4) + 0.008 * np.cos(3 * t), r * 1.12 * np.cos(t)],
                    -1,
                )

            def trim(a, b, c, sc=1):
                t, h = np.meshgrid(np.linspace(0, tau, 97), np.linspace(a, b, 5))
                surface("Silk", cloth(h, t, sc), c=c, loop=True)

            trim(-0.014, 0.1, "fff1d7", 0.91)
            trim(-0.009, 0.025, "761330", 0.96)
            trim(0, 0.39, "d51242")
            trim(0.003, 0.008, "ffcf65", 1.012)
            trim(0.027, 0.03, "ee9931", 1.012)
            for j in range(15):
                t = tau * (j + 0.25) / 15
                h = 0.062 + 0.041 * (j % 3)
                p = cloth(h, t)
                plum(p, 0.025 if j % 3 == 0 else 0.018, ["ffede1", "f86d7f", "ffd582"][j % 3], ry(t))
                for k in range(3):
                    a = np.linspace(t - 0.21, t + 0.21, 19)
                    tube(
                        "Gold",
                        cloth(h + 0.028 + 0.006 * k + 0.009 * np.cos((a - t) * 11), a, 1.013),
                        0.0012,
                        5,
                        "ffe59c",
                    )
            a = np.linspace(0, 0.355, 40)
            tube("Gold", cloth(a, 3.85 - 0.9 * a, 1.012), 0.002, 7, "ffdf8b")


def steam():
    u, v = np.meshgrid(np.linspace(-1, 1, 256), np.linspace(1, 0, 512))
    mask = 0
    for dx, y, w, h in [
        (0, 0.13, 0.082, 0.083),
        (0.06, 0.25, 0.15, 0.13),
        (-0.15, 0.386, 0.18, 0.133),
        (-0.28, 0.51, 0.23, 0.121),
        (-0.04, 0.606, 0.262, 0.136),
        (0.177, 0.7, 0.267, 0.126),
        (0.044, 0.78, 0.33, 0.12),
    ]:
        mask = mask + np.exp(-(((u - dx - 0.037 * np.sin(34 * v + u * 7)) / w) ** 2) - ((v - y) / h) ** 2)
    im = Image.new("RGBA", (256, 512), "white")
    im.putalpha(Image.fromarray(np.clip(mask * (1 - v**2) * 202, 0, 255).astype("uint8")))
    mat("Mist", diff=ink("Mist", im), alpha=0.82, both=True, unlit=True)
    with node("Smoke", (0.09, 0.917, 1.77)):
        for i, (x, z, h, a) in enumerate(
            [(-0.109, -0.029, 0.58, -0.55), (0, 0.025, 0.71, 0.26), (0.127, -0.018, 0.47, 0.59)]
        ):
            with node("Wisp" + str(i + 1), (x, 0, z), ry(a)):
                panel("Mist", 0, h * 0.5, 0, h * 0.55, h)


def bough(a, b, rng, scale=1):
    a, b = V(a), V(b)
    d = unit(b - a)
    u = unit(np.cross(d, Z))
    v = np.cross(d, u)
    tube("Earth", [a, b], [0.006 * scale, 0.002 * scale], 6, "664128")
    for j in range(23):
        t = j / 24
        p = a + (b - a) * t
        angle = j * 2.4
        r = (u * cos(angle) + v * sin(angle)) * rng.uniform(0.044, 0.076) * (1 - 0.68 * t * t)
        q = p + (r + 0.095 * d) * scale
        tube("Silk", [p, q], [0.009 * scale, 0.0005], 4, rng.choice(["104534", "236140", "3c7942", "749444"]))


def adorn():
    rng = Random(2412)
    with node("Kadomatsu", (-4.94, 0.115, 0.03)):
        cyl("Earth", 0, 0.194, 0, 0.179, 0.388, 36, "91602e")
        for a in np.arange(68) * tau / 68:
            x, z = 0.177 * sin(a), 0.177 * cos(a)
            h = rng.uniform(0.377, 0.407)
            cyl("Earth", x, h / 2, z, 0.009, h, 6, rng.choice(["ffd88e", "d89b4f", "eeb865", "dbad6c"]))
        for y in (0.056, 0.081, 0.251, 0.276, 0.301):
            torus("Rubber", 0, y, 0, 0.187, 0.007, 40, 6, "362629")
        for x, z, h in [(0, -0.072, 1.27), (0.077, 0.055, 1.066), (-0.077, 0.055, 0.912)]:

            def cut(p):
                p[:, :, 1] -= 1.68 * p[:, :, 2] * (p[:, :, 1] > 0.55)
                return p

            for color, prof in [
                ("52803c", [(0.064, 0.32), (0.064, h - 0.009)]),
                ("ffe19a", [(0.064, h - 0.009), (0.063, h), (0.051, h), (0.051, h - 0.014)]),
                ("73552e", [(0.051, h - 0.014), (0.051, h - 0.26), (0.001, h - 0.26)]),
            ]:
                lathe("Earth", x, 0, z, prof, 32, color, warp=cut)
            for y in [0.53, 0.735, 0.96]:
                if y < h - 0.12:
                    cyl("Earth", x, y, z, 0.066, 0.016, 24, "a6ac51", 0.003)
                    torus("Earth", x, y + 0.009, z, 0.064, 0.0026, 24, 6, "e9d883")
        for j in range(29):
            a = j * tau / 29
            u = V([sin(a), 0, cos(a)])
            p = 0.1 * u + 0.32 * Y
            q = p + u * rng.uniform(0.085, 0.19) + Y * rng.uniform(0.155, 0.422)
            bough(p, q, rng, 1.14)
            if j % 3 == 0:
                tip = q + 0.03 * Y
                tube("Earth", [p, tip], 0.004, 5, "744329")
                for k in range(6):
                    b = tip + V([0.045 * sin(k * 2.4), 0.022 * k - 0.031, 0.05 * cos(k * 2.4)])
                    tube("Earth", [q - 0.055 * Y, b], 0.0025, 4, "9a392d")
                    ell("Paint", *b, 0.018, 0.02, 0.018, 10, 6, "df2019")
        for j in range(3):
            with pose((0, 0.31, 0.185 + 0.005 * j), rz((j - 1) * 0.055)):
                for s in [-1, 1]:
                    curve = V(
                        [
                            [s * 0.115 * (1 - cos(a)), 0.075 * sin(a) + 0.041 * (1 - cos(a)), 0.015 * sin(a)]
                            for a in np.linspace(0, tau, 32)
                        ]
                    )
                    tube("Silk", curve, 0.0045, 6, ["ce1021", "ffe6a1", "fff8ed"][j])
                    tube(
                        "Silk",
                        bez((0, 0, 0), (s * 0.036, -0.107, 0.026), (s * 0.141, -0.138, 0.013)),
                        0.007,
                        6,
                        "e0281b" if j < 2 else "fee395",
                    )
        plum((0, 0.31, 0.216), 0.086, "c61c27")
    with node("Shimekazari", (-5.36, 1.283, -1.39)):
        tube("Silk", [(0, 0.147, 0.035), (0, 0.198, -0.006)], 0.005, 7, "aa3321")
        # Twisted straw ring, paired folded shide, pine and daidai.
        for j in range(3):
            t = np.linspace(0, tau, 241)
            a = t * 18 + j * tau / 3
            r = 0.147 + 0.012 * np.cos(a)
            p = np.stack([r * np.sin(t), r * np.cos(t), 0.024 + 0.012 * np.sin(a)], 1)
            tube("Earth", p, 0.0125, 9, ["ffdc89", "c18a42", "e6b359"][j], False)
        for s in (-1, 1):
            for j in range(11):
                p = V([s * 0.016, 0.065, 0.04])
                tube(
                    "Earth",
                    [p, p + [s * rng.uniform(0.04, 0.11), rng.uniform(-0.363, -0.281), -0.006]],
                    [0.004, 0.0015],
                    5,
                    "f5c878",
                )
            for j in range(4):
                bough((0, 0.035, 0.053), (s * (0.128 + 0.023 * j), 0.175 - 0.045 * j, 0.061), rng, 0.56)
            with pose((s * 0.086, 0.031, 0.081), rz(s * 0.265)):
                for j in range(4):
                    x = s * 0.021 * (j % 2)
                    with pose((x, -j * 0.056, 0.005 * j), rz(s * (-1) ** j * 0.39)):
                        box("Silk", 0, -0.026, 0, 0.047, 0.078, 0.002, 0.0005, "fff9eb")
            for j in range(3):
                with pose((s * (0.056 + 0.023 * j), 0.135 + 0.022 * j, 0.066), rz(-s * 0.84)):
                    ell("Silk", 0, 0, 0, 0.026, 0.073, 0.012, 14, 6, "418139")
        plum((-0.095, 0.084, 0.099), 0.045, "dc1526")
        plum((0.109, 0.057, 0.096), 0.039, "fff4d6")
        ell("Paint", 0, 0.076, 0.117, 0.062, 0.058, 0.06, 26, 14, "ff7809")
        tube("Earth", [(0, 0.121, 0.117), (0.007, 0.149, 0.117)], 0.005, 7, "4c5420")
        with pose((0.04, 0.147, 0.119), rz(-1.23)):
            ell("Silk", 0, 0, 0, 0.019, 0.055, 0.012, 14, 6, "367533")


if __name__ == "__main__":
    palette()
    fence(False)
    fence(True)
    with node("Dent"):
        bumper()
    pedals()
    foot()
    steam()
    adorn()
    scene("props")
