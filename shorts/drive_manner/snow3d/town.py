"""DM-025. A snowbound residential street. Metres, Y up, traffic towards +X."""

from common_snow import *
import cv2

cv2.setNumThreads(1)
E = "Enamel"
M = "Powder coat"
C = "Concrete"
G = "Graphite"
R = Random(25)
dark = "353a43"
cream = "faeed8"
red = "b63f31"
teal = "137975"


def tracks(name, width, length, centers, lot=False):
    # Long streaks broken by salt, churned slush and much shorter tread marks.
    rng = np.random.default_rng(207 + len(centers))
    w, h = (1536, 1280) if lot else (896, 2048)

    def noise(x, y):
        a = rng.standard_normal((y, x), dtype="f")
        return cv2.resize(np.vstack([a, a, a]), (w, h * 3), interpolation=cv2.INTER_CUBIC)[h : h * 2]

    x = np.linspace(-width / 2, width / 2, w, dtype="f")[None, :]
    y = np.linspace(length, 0, h, dtype="f")[:, None]
    dust = noise(w, h)
    ice = noise(97, 45) * 0.049 + noise(320, 245) * 0.051 + dust * 0.061
    coarse = noise(24, 14)
    melt = noise(500, 13) * 0.047 + noise(660, 186) * 0.055
    cover = np.ones((h, w), "f")
    for j, a in enumerate(centers):
        q = x - a + 0.046 * noise(1, 6) + 0.011 * noise(1, 19)
        if lot:
            q = q + (1 if j % 2 else -1) * np.maximum(0, 7.4 - y) ** 2 * 0.022
        dist = abs(abs(q) - (0.807 if j % 2 else 0.729))
        lane = np.clip((dist - 0.119 + ice * 0.66) * 2.35, 0, 1)
        rings = np.sin(dist * 127) * 0.034 + np.cos(dist * 64) * 0.031
        lane = lane * (0.75 if lot else 0.257) + rings * (dist < 0.22) + 0.025 + ice * 0.62 + melt
        lane += 0.48 * np.clip((abs(q) - 1.18) * 2, 0, 1)
        if lot:
            lane += 0.45 * np.clip(y - 10, 0, 1)
        cover = np.minimum(cover, lane)
    cover += coarse * 0.058
    cover += np.maximum(0, ice - 0.085) * 1.4
    if not lot:
        cover += 0.36 * np.clip((abs(x) - width * 0.45) * 4, 0, 1)
    base = 43 + 8 * dust + coarse * 4 + noise(300, 232) * 5
    c = np.clip(cover, 0, 1)
    a = base * (1 - c) + c * (207 + 7 * dust)
    im = np.stack([a - 5, a + 3, a + 11 + 8 * c], 2).clip(0, 255).astype("uint8")
    ink(name, Image.fromarray(im), rough=0.72, ao=0)


def sign(name, title, base, accent, symbol):
    im = Image.new("RGB", (1280, 256), "#" + base)
    p = ImageDraw.Draw(im)
    p.rounded_rectangle((8, 8, 1271, 247), radius=16, outline="#" + accent, width=6)
    p.ellipse((48, 38, 228, 218), fill="#" + accent)
    p.text((138, 122), symbol, "#" + base, font=font(120), anchor="mm")
    p.text((735, 119), title, "#" + accent, font=font(min(155, int(912 / len(title)))), anchor="mm")
    ink(name, im, rough=0.47)


def materials():
    palette()
    for m, src, tile in [
        (C, "concrete_floor_01", 2),
        ("Block", "concrete_block_wall", 2.3),
        ("Brick", "brick_wall_09", 3.5),
        ("Wall", "white_plaster_02", 2.5),
        ("Plank", "oak_wood_planks", 2),
        ("Bark", "japanese_zelkova_bark", 1.4),
    ]:
        photo(m, src, 512, tile)
    tracks("Asphalt", 6.6, 17, [-1.65, 1.65])
    tracks("Packed", 16.5, 13.7, [-4.95, -1.65, 1.65, 4.95], True)
    tracks("Bay", 4.3, 17, [0])
    mat("Window", rough=0.22, metal=0.38)
    mat("Pane", "b4d6e6", 0.18, 0.31, alpha=0.16)
    mat("Lamplight", "ffe8bd", em="ffc477", glow=0.65)
    mat("Road paint", "e1ddd2", 0.76)
    mat("Visor", "262e36", 0.5, 0.2, both=True)
    sign("Rent", "メゾン かざはな", "27556a", "fff1cb", "花")
    sign("Bread", "こむぎのしっぽ", "aa3922", "fff0cc", "麦")
    sign("Wash", "あわいろ洗房", "086e83", "f4fffb", "洗")
    sign("Tea", "喫茶 ほしの匙", "264842", "ffe9af", "珈")
    sign("Fruit", "青果 みのり雫", "ffdd83", "314a35", "菜")
    im = Image.new("RGB", (256, 315), "#164792")
    p = ImageDraw.Draw(im)
    p.rounded_rectangle((6, 6, 249, 308), radius=16, width=9, outline="white")
    p.text((128, 104), "P", "white", font=font(166), anchor="mm")
    p.text((128, 237), "月 極", "white", font=font(56), anchor="mm")
    ink("Parking", im)
    disk = Image.new("RGB", (256, 256), "#505050")
    p = ImageDraw.Draw(disk)
    for j in range(26):
        for i in range(25):
            x, y = i * 11 + 5 * (j % 2), j * 10
            p.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#fffafa")
    ink("LED", disk)
    for a in ["Main", "Opposite", "East", "West"]:
        for b, col in [("Red", "ff0100"), ("Green", "08ffab"), ("Yellow", "ffb800")]:
            active = b == "Red" if a in ["Main", "Opposite"] else b == "Green"
            mat(a + b, "25333d", 0.42, 0.2, diff="LED", em=col, glow=5 if active else 0, ao=0)


def instances(name, positions, make):
    # Generate at the first location, instance its local mesh at the rest.
    x, y, z, a = positions[0]
    with node(name, (x, y, z), ry(a)):
        make()
    repeats[name] = [(u, v, w, b - a) for u, v, w, b in positions[1:]]


def bank(a, b, z, scale=1):
    # Ploughed berm with a dirty, scalloped cut and a higher bank on the walk.
    x, t = np.meshgrid(np.linspace(a, b, max(4, int((b - a) * 4))), np.linspace(-1, 1, 10))
    noise = ripple(x, t, z)
    y = (0.336 + 0.096 * np.sin(1.17 * x) + 0.086 * noise) * np.sqrt(np.maximum(0, 1 - t * t))
    zz = z + scale * (t * (0.397 + 0.053 * np.sin(2 * x)) + 0.077 * noise)
    surface(
        "Powder",
        np.stack([x, scale * y - 0.032, zz], 2),
        c=shade(y * 2 + 0.065 * noise + 0.1),
        rev=True,
    )
    for i in range(int((b - a) * 1.5)):
        xx = R.uniform(a, b)
        r = R.uniform(0.035, 0.178) * scale
        lump(
            xx,
            r * 0.12,
            z + R.choice([-1, 1]) * scale * R.uniform(0.21, 0.58),
            1.38 * r,
            r,
            r,
            i,
            7,
            "Drift",
        )


def mound(x, z, w, h, d):
    lump(x, 0.048, z, w, h, d, x, 28)
    for i in range(18):
        a = 2.4 * i
        r = R.uniform(0.45, 1.1)
        b = R.uniform(0.2, 0.44)
        lump(
            x + w * r * cos(a),
            h * 0.84 * max(0, 1 - r * r),
            z + d * r * sin(a),
            w * b,
            b * h * 1.18,
            b * d,
            i,
            14,
        )


def roadway():
    plane("Drift", -20, -0.048, 0, 420, 320)
    with node("MainRoad"):
        sheet("Asphalt", (-22, 0, 0), Z * 6.6, X * 204, (12, 135), offset=(0, 0), fit=True)
        # One repeat per 17 m, even at the crossing.
        S.objects["MainRoad", "Asphalt"][-1][3][:, 1] *= 12
        for x in np.arange(-120, 80, 8):
            if abs(x - 20) > 9:
                box("Road paint", x, 0.0008, 0, 4, 0.002, 0.127)
        for s in [-1, 1]:
            for a, b in (
                [(-124, 16.7), (23.3, 80)]
                if s == 1
                else [(-124, -94.3), (-77.8, -10), (6.4, 16.7), (23.3, 80)]
            ):
                with pose(((a + b) * 0.5, 0, s * 4.68)):
                    box(C, 0, 0.057, 0, b - a, 0.123, 2.76, c="aeb4b9")
                    cap(0, 0.10, 0, b - a + 0.07, 0.122, 2.89, (int((b - a) * 2), 1, 7))
                bank(a, b, s * 3.34)
                box("Road paint", (a + b) / 2, 0.001, s * 2.931, b - a, 0.002, 0.096)
            # Fade out beyond the action with the lane still in perspective.
            center = -175 if s < 0 else 131
            sheet("Asphalt", (center, 0, 0), Z * 6.6, X * 102, (4, 18), fit=True)
            S.objects[S.name, "Asphalt"][-1][3][:, 1] *= 6
            for u in [-1, 1]:
                box("Drift", center, 0.027, u * 3.81, 102, 0.169, 1.02)
                for i in range(4):
                    xx = center + s * (i * 18 - 41)
                    h = R.uniform(4, 10)
                    box("Wall", xx, h / 2, u * 13, 15, h, 11, c="a5b4bc")
                    cap(xx, h, u * 13, 15.21, 0.298, 11.28, (4, 1, 4))
                    for y in np.arange(1.63, h, 3):
                        box(M, xx, y, u * 13, 15.05, 1, 11.06, c="53697a")
    with node("Junction", (20, 0, 0)):
        for s in [-1, 1]:
            sheet("Asphalt", (0, 0, 28.8 * s), X * 6.6, -Z * 51, (10, 55), fit=True)
            S.objects[S.name, "Asphalt"][-1][3][:, 1] *= 3
            for i in [-1, 1]:
                with pose((3.37 * i, 0, 28.8 * s), ry(pi / 2)):
                    bank(-25.5, 25.5, 0)
            for x in range(12, 50, 8):
                box("Road paint", 0, 0.001, x * s, 0.113, 0.002, 4)
        for k in range(4):
            with pose(r=ry(k * pi / 2)):
                box("Road paint", -7.5, 0.0017, -1.65, 0.43, 0.003, 3.3)
                for j in range(-3, 4):
                    box("Road paint", -5.21, 0.0016, j * 0.894, 2.84, 0.003, 0.446)
    with node("PullOff"):
        sheet("Bay", (-2, 0, -5.45), Z * 4.3, X * 17, (13, 40), fit=True)
        box(C, -2, 0.049, -9.03, 17, 0.127, 2.86)
        cap(-2, 0.108, -9.03, 17.15, 0.185, 3, (40, 1, 6))
        bank(-10.5, 6.5, -7.77, 1.05)
        for x in [-10.5, 6.5]:
            with pose((x, 0, -5.42), ry(pi / 2)):
                bank(-2.05, 2.05, 0)
        for x in [-9.41, 5.64]:
            mound(x, -7.022, 0.96, 0.71, 0.786)
        for x in range(-9, 6, 2):
            box("Road paint", x, 0.001, -3.15, 0.935, 0.002, 0.125)


def parking():
    with node("ParkingLot", (-86.05, 0, 0)):
        sheet("Packed", (0, 0, -10.15), X * 16.5, -Z * 13.7, (40, 30), fit=True)
        # Keep the cleared lot and turnout at road level.
        for x in [-6.6, -3.3, 0, 3.3, 6.6]:
            box("Road paint", x, 0.001, -13.6, 0.105, 0.002, 5.65)
            box("Road paint", x, 0.001, -10.82, 0.56, 0.002, 0.105)
        for x in [-4.95, -1.65, 1.65, 4.95]:
            for a in [-0.736, 0.736]:
                box(C, x + a, 0.062, -15.47, 0.62, 0.125, 0.177, 0.028)
                cap(x + a, 0.125, -15.47, 0.644, 0.063, 0.19)
                for t in [-1, 1]:
                    box(E, x + a + t * 0.21, 0.071, -15.38, 0.076, 0.049, 0.005, c="ed9835")
        for s in [-1, 1]:
            with pose((s * 7.87, 0, -10.155), ry(pi / 2)):
                bank(-6.83, 6.83, 0, 1.47)
            for j in range(4):
                mound(
                    s * (7.29 + R.uniform(-0.3, 0.3)),
                    -14.51 + 3.22 * j,
                    R.uniform(0.67, 1.18),
                    R.uniform(0.68, 1.38),
                    1.55,
                )
            mound(s * 3.6, -16.39, 2.6, 0.54, 0.64)
            mound(s * 5.25, -4.04, 2.38, 0.64, 0.798)
        x = -6.62
        cyl("Steel", x, 1.38, -6, 0.061, 2.76, 14)
        box(M, x, 2.39, -6, 0.88, 1.11, 0.071, 0.03, dark)
        panel("Parking", x, 2.39, -5.959, 0.85, 1.067)
        cap(x, 2.93, -6, 0.989, 0.181, 0.236, (9, 2, 3))
        for x in [-4.87, 4.87]:
            for y in [0.55, 0.727, 0.891]:
                tube("Steel", [(x - 1.97, y, -4.37), (x + 1.97, y, -4.37)], 0.032, 8)
            for dx in [-1.96, 0, 1.96]:
                cyl(M, x + dx, 0.445, -4.37, 0.044, 0.91, 10, cream)
            cap(x, 0.906, -4.37, 4.04, 0.109, 0.138)


def window(x, y, z, w, h, bars=False):
    with pose((x, y, z)):
        box(M, 0, 0, 0, w + 0.135, h + 0.12, 0.127, c=dark)
        box(M, 0, 0, 0.071, w + 0.062, h + 0.052, 0.036, c="b6b8b0")
        col = R.choice(["36475a", "56717b", "466077", "524b46", "657582"])
        for s in [-1, 1]:
            box("Window", s * w * 0.253, 0, 0.098, w * 0.475, h, 0.024, c=col)
            box(
                M,
                s * 0.394 * w,
                0,
                0.113,
                w * 0.162,
                h * 0.987,
                0.009,
                c=R.choice(["afada3", "a09c8e", "809499"]),
            )
            box(M, s * 0.34 * w, 0, 0.119, 0.023, h * 0.997, 0.011, c="d0cdc4")
        box(M, 0, 0.081 - h * 0.23, 0.116, w, 0.034, 0.018, c="aea99f")
        box(M, 0, -h * 0.5 - 0.048, 0.082, w + 0.184, 0.08, 0.243, c="787b78")
        cap(0, -h * 0.5, 0.157, w + 0.13, 0.091, 0.153)
        if bars:
            for i in range(11):
                box(M, (i - 5) * w / 10, -h * 0.5 + 0.26, 0.266, 0.024, 0.568, 0.029, c=dark)
            for dy in [0, 0.54]:
                box(M, 0, -h * 0.5 + dy, 0.265, w + 0.08, 0.044, 0.057, c=dark)
            cap(0, -h * 0.5 + 0.56, 0.266, w + 0.14, 0.078, 0.102)


def ac(x, y, z):
    with pose((x, y, z)):
        box(M, 0, 0, 0, 0.773, 0.579, 0.335, 0.024, "c7c7be")
        disc(G, -0.089, 0, 0.175, 0.226, 0.018)
        for i in range(-6, 7):
            box(M, -0.089, i * 0.034, 0.197, 0.484, 0.012, 0.021, c="aaa9a0")
        for i in range(-2, 3):
            box(M, -0.089 + i * 0.084, 0, 0.198, 0.011, 0.503, 0.024, c="aaa9a0")
        box(M, 0.274, 0.19, 0.184, 0.135, 0.049, 0.011, c="418098")
        cap(0, 0.288, 0, 0.832, 0.146, 0.401)
        tube(
            M,
            [(0.366, 0.1, 0), (0.46, 0.1, 0), (0.548, 0.268, -0.02), (0.548, 1.1, -0.174)],
            0.032,
            7,
            "aaa79b",
        )


def door(x, y, z, color):
    with pose((x, y, z)):
        box(G, 0, 1.11, 0, 1.062, 2.22, 0.164)
        box("Plank", 0, 1.069, 0.084, 0.941, 2.1, 0.056, c=color)
        box("Window", -0.249, 1.28, 0.122, 0.194, 1.431, 0.037, c="474e53")
        box("Nickel", 0.341, 1.04, 0.18, 0.032, 0.389, 0.059)
        box(E, 0.69, 1.355, 0.061, 0.138, 0.221, 0.045, c=cream)
        box(G, 0.69, 1.393, 0.088, 0.107, 0.084, 0.018)
        box(M, 0, 2.368, 0.153, 0.383, 0.143, 0.266, 0.025, dark)
        box("Lamplight", 0, 2.36, 0.193, 0.342, 0.102, 0.233)
        box(C, 0, 0.04, 0.206, 1.493, 0.08, 0.794)


def apartment():
    box("Brick", 0, 4.39, -4.1, 16.2, 8.78, 8.2, c="e8cbaf")
    for s in [-1, 1]:
        box("Wall", s * 7.86, 4.42, 0.51, 0.274, 8.84, 1.29, c="e7d7c5")
        cyl(M, s * 7.53, 4.38, 0.185, 0.071, 8.75, 9, "685950")
        with pose((s * 8.11, 0, -4.24), ry(s * pi / 2)):
            for i in range(3):
                for j in [-2, 2]:
                    window(j, i * 2.87 + 1.78, 0, 1.38, 1.25)
    for i in range(3):
        y = 0.165 + 2.87 * i
        box("Wall", 0, y - 0.088, 0.593, 16.32, 0.186, 1.373, c="d5cbbe")
        for j in [-6, -2, 2, 6]:
            door(j - 0.308, y, 0.048, "b27b53")
            window(j + 1.018, y + 1.437, 0, 0.697, 0.751)
            if i:
                box("Wall", j, y + 0.396, 1.209, 3.934, 0.762, 0.122, c="e6dac8")
                for u in range(8):
                    box(M, j + (u - 3.5) * 0.499, y + 0.884, 1.21, 0.027, 0.302, 0.044, c=dark)
        if i:
            box(M, 0, y + 1.039, 1.205, 15.89, 0.052, 0.069, c=dark)
            cap(0, y + 1.054, 1.205, 15.994, 0.131, 0.172, (66, 1, 2))
        for j in [-4, 0, 4]:
            box("Wall", j, y + 1.376, 1.133, 0.242, 2.79, 0.304, c="dfd3c5")
    box(M, 0, 8.86, -3.42, 16.775, 0.22, 9.89, c=dark)
    cap(0, 8.967, -3.42, 17.02, 0.401, 10.21, (43, 2, 21))
    box(E, 0, 2.869, 1.362, 3.15, 0.678, 0.195, 0.035, dark)
    panel("Rent", 0, 2.869, 1.465, 3.066, 0.613)
    cap(0, 3.204, 1.367, 3.256, 0.171, 0.284)
    for x in [-7.145, 7.039]:
        ac(x, 0.547, 0.357)
    for j in range(6):
        box(M, -4.51 + j * 0.423, 1.223, 0.196, 0.41, 0.642, 0.335, 0.023, "8b8985")
        box(G, -4.51 + j * 0.423, 1.323, 0.369, 0.311, 0.069, 0.015)
        box(E, -4.51 + j * 0.423, 1.188, 0.369, 0.131, 0.051, 0.016, c=cream)
    cap(-3.45, 1.54, 0.211, 2.594, 0.117, 0.39)


def gable(w, d, h, angle):
    # Two sloped roofs, bargeboards and eaves gutters.
    for s in [-1, 1]:
        with pose((s * (w / 4 + 0.081), h + (w / 4 - 0.13) * np.tan(angle), -d / 2), rz(-s * angle)):
            length = (w * 0.5 + 0.56) / cos(angle)
            box(M, 0, 0, 0, length, 0.221, d + 1.107, c="3e4b53")
            cap(0, 0.101, 0, length + 0.175, 0.315, d + 1.29, (13, 1, 16))
            box(M, 0, -0.038, d / 2 + 0.572, length, 0.113, 0.056, c="855143")
        tube(
            M,
            [(s * (w / 2 + 0.34), h - 0.162, -d - 0.52), (s * (w / 2 + 0.34), h - 0.162, 0.52)],
            0.075,
            8,
            "454951",
        )
        for end in [0, -d]:
            a = [0, h + w * 0.5 * np.tan(angle), end]
            add(
                "Wall",
                [[0, h - 0.07, end], a, [s * w * 0.51, h - 0.07, end]],
                (Z if end == 0 else -Z),
                [[0, 2, 1] if (s > 0) == (end == 0) else [0, 1, 2]],
                c="eee3d3",
            )


def house(k):
    w = 8.3 if k % 2 else 8.8
    h = 5.85 + k * 0.19
    wall = ["decab4", "f1eaa9", "c1cbd2", "f1e6dd", "d2a88c", "e7ddca"][k]
    box("Wall", 0, h / 2, -3.87, w, h, 7.74, c=wall)
    box("Block", 0, 0.31, -3.85, w + 0.05, 0.62, 7.8, c="998e7e")
    if k % 2:
        box("Brick", 0, 1.663, -3.855, w + 0.026, 2.71, 7.766, c="e7c7ae")
    for s in [-1, 1]:
        with pose((s * w * 0.5, 0, -3.85), ry(s * pi / 2)):
            for j in [-1.75, 1.75]:
                window(j, 4.47, 0, 1.374, 1.19)
                window(j, 1.678, 0, 1.1, 0.874)
        cyl(M, s * (w * 0.5 - 0.127), h / 2, 0.121, 0.058, h, 9, "6f6661")
    if k % 3 != 2:
        gable(w, 7.74, h, 0.246 + k * 0.033)
    else:
        box(M, 0, h, -3.86, w + 0.548, 0.261, 8.39, c="505464")
        cap(0, h + 0.113, -3.86, w + 0.756, 0.363, 8.57)
    for j in [-2.34, 0.3, 2.689]:
        window(j, 4.48, 0.018, 1.79, 1.58, k % 2 == 0)
    if k % 2:
        box(M, 0, 3.53, 0.472, 7.639, 0.21, 1.026, c=dark)
        for j in range(37):
            box(M, (j - 18) * 0.201, 4.07, 0.944, 0.033, 1.045, 0.046, c=dark)
        box(M, 0, 4.59, 0.949, 7.627, 0.056, 0.066, c=dark)
        cap(0, 4.61, 0.944, 7.695, 0.131, 0.132)
        cap(0, 3.622, 0.578, 7.677, 0.198, 0.933)
    door(-1.633, 0.18, 0.023, "b07350")
    window(1.832, 1.788, 0, 2.45, 1.417)
    box(M, -1.53, 2.946, 0.469, 2.648, 0.138, 1.037, c=dark)
    cap(-1.53, 3.011, 0.47, 2.824, 0.228, 1.187)
    ac(3.569, 0.824, 0.196)
    for x, l in [(-3.721, 2.519), (2.035, 5.589)]:
        box("Block", x, 0.569, 1.725, l, 1.154, 0.186, c="bcb8ad")
        box(M, x, 1.158, 1.725, l + 0.041, 0.065, 0.252, c="655f59")
        cap(x, 1.182, 1.725, l + 0.138, 0.221, 0.388)
        for u in [-1, 1]:
            box("Block", x + u * (l * 0.5 - 0.108), 0.66, 1.725, 0.241, 1.32, 0.278)
            cap(x + u * (l * 0.5 - 0.108), 1.306, 1.725, 0.343, 0.163, 0.411)
    box(E, -0.912, 1.096, 1.884, 0.4, 0.291, 0.172, 0.026, red)
    box(G, -0.912, 1.15, 1.981, 0.33, 0.043, 0.023)
    cap(-0.912, 1.226, 1.878, 0.454, 0.116, 0.278)
    for j in range(5):
        x = 1.281 + j * 0.557
        ell("Leaf", x, 1.056, 1.137, 0.435, 0.64, 0.434, 11, 6, "40513d")
        lump(x, 1.551, 1.144, 0.448, 0.244, 0.445, j, 10)


def store(k):
    title, color = [("Bread", "b6432c"), ("Wash", "128b9e"), ("Tea", "276056"), ("Fruit", "d6812d")][k]
    box("Brick" if k % 2 == 0 else "Wall", 0, 3.132, -4.1, 9.56, 6.264, 8.2, c="eadcc7")
    box(M, 0, 6.25, -4, 10.173, 0.212, 8.954, c=dark)
    cap(0, 6.348, -4, 10.421, 0.37, 9.245)
    for x in [-3.27, -1.09, 1.09, 3.27]:
        window(x, 4.919, 0.074, 1.576, 1.322)
    for s in [-1, 1]:
        with pose((s * 4.78, 0, -4.023), ry(s * pi / 2)):
            for x in [-2.16, 1.848]:
                window(x, 4.84, 0, 2.44, 1.36)
            window(1.828, 1.645, 0, 2.808, 1.586)
    box(M, 0, 1.328, 0.082, 8.457, 2.65, 0.245, c=dark)
    for j in range(8):
        x = (j - 3.5) * 1.03
        box("Window", x, 1.432, 0.220, 0.952, 2.141, 0.055, c="264355")
        box(M, x, 2.124, 0.252, 0.986, 0.048, 0.048, c=dark)
        box("Lamplight", x, 2.344, 0.252, 0.934, 0.338, 0.011)
        if j in (3, 4):
            box("Nickel", x * 0.288, 1.142, 0.307, 0.045, 0.475, 0.054)
        else:
            for y in [0.436, 0.935]:
                box("Plank", x, y, 0.357, 1.034, 0.106, 0.297, c="bd8b61")
                for i in range(4):
                    u = x - 0.354 + i * 0.235
                    col = R.choice([cream, color, "dc973e", "8baa94"])
                    if k == 0:
                        ell(E, u, y + 0.16, 0.353, 0.105, 0.11, 0.096, 10, 6, "d4974e")
                        for j in [-1, 1]:
                            beam(
                                E,
                                (u + j * 0.041, y + 0.241, 0.405),
                                (u + j * 0.046, y + 0.262, 0.354),
                                0.015,
                                c=cream,
                            )
                    elif k == 3:
                        ell(
                            E,
                            u,
                            y + 0.157,
                            0.335,
                            0.099,
                            0.096,
                            0.108,
                            10,
                            6,
                            R.choice(["a6c84c", "ea6f17", "d53822"]),
                        )
                        ell("Leaf", u + 0.02, y + 0.25, 0.329, 0.047, 0.011, 0.025, 7, 4, "587143")
                    elif k == 2:
                        cyl(E, u, y + 0.152, 0.337, 0.083, 0.193, 12, col, 0.009)
                        cyl(G, u, y + 0.254, 0.337, 0.091, 0.026, 12)
                        disc(E, u, y + 0.152, 0.421, 0.044, 0.006, cream, 10)
                    else:
                        box(E, u, y + 0.184, 0.335, 0.162, 0.263, 0.141, 0.026, col)
                        cyl(M, u, y + 0.349, 0.336, 0.049, 0.067, 10, cream)
                        box(E, u, y + 0.172, 0.411, 0.128, 0.112, 0.005, c=cream)
    with pose((0, 2.683, 0.513), rx(0.234)):
        for j in range(23):
            x = (j - 11) * 0.392
            col = color if j % 3 < 2 else cream
            box(E, x, 0, 0, 0.392, 0.071, 1.147, c=col)
            box(E, x, -0.073, 0.563, 0.392, 0.182, 0.041, c=col)
            disc(E, x, -0.121, 0.566, 0.193, 0.04, col, 12)
        cap(0, 0.037, 0, 9.196, 0.22, 1.184, (31, 1, 4))
    box(M, 0, 3.514, 0.224, 5.428, 1.106, 0.415, 0.044, dark)
    panel(title, 0, 3.514, 0.439, 5.301, 1.047)
    cap(0, 4.06, 0.232, 5.564, 0.196, 0.508)
    for s in [-1, 1]:
        for y in [2.061, 3.54]:
            box(M, 4.41 * s, y, 0.462, 0.08, 0.116, 0.984, c=dark)
        box(M, 4.41 * s, 2.8, 0.834, 0.138, 1.59, 0.747, c=dark)
        for a in [-1, 1]:
            with pose((4.41 * s + 0.074 * a, 2.8, 0.834), ry(a * pi / 2)):
                with pose(r=rz(pi / 2)):
                    panel(title, 0, 0, 0, 1.524, 0.662)
        cap(4.41 * s, 3.59, 0.835, 0.262, 0.18, 0.863)
    # Frosted glass reflections and mullions in front of the shelves.
    for j in range(9):
        box(M, (j - 4) * 1.03, 1.328, 0.522, 0.042, 2.481, 0.065, c="3e4847")
    for s in [-1, 1]:
        box("Pane", s * 2.575, 1.369, 0.509, 3.06, 2.353, 0.008)
        box(M, s * 2.575, 1.537, 0.537, 3.06, 0.035, 0.032, c=dark)
        cap(s * 2.575, 0.155, 0.566, 3.16, 0.089, 0.217)
    # Pavement sandwich board.
    with pose((-3.25, 0, 1.163), ry(0.366)):
        for s in [-1, 1]:
            with pose((0, 0.61, s * 0.142), rx(-s * 0.235)):
                box("Plank", 0, 0, 0, 0.678, 1.119, 0.077, c="a97649")
                box(E, 0, 0.054, 0.041, 0.582, 0.838, 0.024, c="2c403f")
                for i in range(6):
                    box(
                        E,
                        -0.041 * cos(i),
                        0.319 - i * 0.113,
                        0.058,
                        0.327 + 0.088 * sin(i),
                        0.03,
                        0.01,
                        c=cream,
                    )
        cap(0, 1.146, 0, 0.742, 0.109, 0.207)


def blocks():
    with node("Apartment", (-86.05, 0, -18.46)):
        apartment()
    variants = [[] for _ in range(6)]
    shops = [[] for _ in range(4)]
    for s in [-1, 1]:
        for i, x in enumerate(
            [-118, -107, -96, -85, -74, -63, -52, -41, -30, -19, -8, 3, 12, 28.8, 40, 51, 62, 73]
        ):
            if s < 0 and x in [-96, -85, -74]:
                continue
            if x == 12:
                x = 11.05
            if x == 3:
                x = 0.617
            if x == -8:
                x = -9.87
            z = 12.51 if s < 0 and x in [-9.87, 0.617] else 8.254 + R.random() * 0.647
            a = 0 if s < 0 else pi
            shop = {
                (-1, -63): 1,
                (-1, -30): 3,
                (-1, 11.05): 0,
                (1, -96): 2,
                (1, -41): 0,
                (1, 0.617): 2,
                (1, 28.8): 1,
                (1, 51): 3,
            }.get((s, x))
            if shop != None:
                shops[shop].append((x, 0, s * (z - 1.42), a))
            else:
                variants[(i * 5 + s) % 6].append((x, 0, s * z, a))
        for j in range(3):
            for u in [-1, 1]:
                variants[(j + u) % 6].append((20 + u * 8.451, 0, s * (23.4 + j * 11), -u * pi / 2))
    for i, points in enumerate(variants):
        instances("House" + str(i), points, lambda: house(i))
    for i, points in enumerate(shops):
        instances("Shop" + str(i), points, lambda: store(i))
    # Small auxiliary wings close the line of sight beyond the apartment lot.
    for i, (x, z) in enumerate([(-73.24, -19.5), (-98.71, -19.94)]):
        with node("Annex" + str(i), (x, 0, z)):
            house(i + 1)
    with node("Horizon"):
        # Distant, overlapping wooded foothills.
        for s in [-1, 1]:
            x, t = np.meshgrid(np.linspace(-195, 143, 224), np.linspace(0, 1, 12))
            h = 16 + 8 * np.sin(0.069 * x) + 4 * np.cos(0.15 * x) + 3 * ripple(x, t, s)
            col = (
                rgb("58718a")
                + (rgb("dde6ef") - rgb("58718a")) * np.clip(t**2 + 0.45 * ripple(x, t), 0, 1)[..., None]
            )
            surface("Drift", np.stack([x, h * t, s * (62 + 47 * t + ripple(x, t) * 4)], 2), c=col)

        for i in range(64):
            x = R.uniform(-158, 118)
            z = R.choice([-1, 1]) * R.uniform(31, 70)
            if abs(x - 20) < 16:
                continue
            h = R.uniform(6, 22)
            box("Wall", x, h / 2, z, 15, h, 12, c=R.choice(["cdc8bc", "a1a9b8", "d4dbda"]))
            for y in np.arange(3, h - 0.5, 3):
                box(M, x, y, z, 15.1, 1.23, 12.1, c="697783")
                for u in range(-3, 4):
                    box(M, x + u * 2.159, y, z, 0.433, 1.251, 12.128, c="c7cacf")
            cap(x, h, z, 15.47, 0.432, 12.32, (5, 1, 4))


def signal(name, x, z, angle):
    # Same local convention as slope3d/junction.py. +Z looks back at traffic.
    with node(name, (x, 0, z), ry(angle)):
        cyl(C, 0, 0.211, 0, 0.236, 0.416, 16)
        tube("Steel", [(0, 0.15, 0), (0, 4.4, 0), (0, 6.13, 0)], [0.14, 0.11, 0.092], 16)
        for y in [0.59, 1.37, 4.515, 5.082, 5.558, 6.113]:
            cyl(G, 0, y, 0, 0.159 - y * 0.008, 0.079, 14)
        box(M, 0, 1.431, 0.121, 0.252, 0.474, 0.184, 0.016, "7a8179")
        cap(0, 1.654, 0.125, 0.321, 0.166, 0.262)
        for y in [5.082, 5.558]:
            tube("Steel", [(0, y, 0), (3.06, y, 0)], 0.057, 10)
        tube(G, [(0, 4.515, 0), (1.457, 5.082, 0)], 0.039, 8)
        tube(G, bez((1.57, 5.111, 0), (1.644, 4.68, 0), (2.427, 4.93, 0.22)), 0.019, 6)
        cap(1.543, 5.604, 0, 3.116, 0.117, 0.132)
        for u in [1.94, 2.786]:
            box(G, u, 5.336, 0.062, 0.083, 0.662, 0.177)
        with pose((2.37, 5.319, 0.191)):
            box(M, 0, 0, 0, 1.336, 0.517, 0.158, 0.071, "737e83")
            box(G, 0, 0, 0.068, 1.286, 0.47, 0.066, 0.032)
            cap(0, 0.247, 0, 1.418, 0.193, 0.311, (13, 2, 4))
            for i, color in enumerate(["Green", "Yellow", "Red"]):
                u = (i - 1) * 0.419
                disc("Rubber", u, 0, 0.124, 0.194, 0.074)
                ring(G, u, 0, 0.164, 0.17, 0.014, 36)
                with node(name + color, (u, 0, 0.171)):
                    theta = np.linspace(0, tau, 45)
                    pts = np.stack([np.cos(theta), np.sin(theta), theta * 0], 1)
                    add(
                        name + color,
                        np.vstack([Z * 0.011, pts * 0.155]),
                        unit(np.vstack([Z, Z + pts * 0.161])),
                        [[0, i + 1, i + 2] for i in range(44)],
                        np.vstack([[0.5, 0.5], 0.5 + pts[:, :2] * 0.5]),
                    )
                a = np.linspace(-1.893, 1.893, 26)
                pts = np.stack([u + 0.187 * np.sin(a), 0.187 * np.cos(a), a * 0 + 0.144], 1)
                edge = pts + (0.104 + 0.138 * np.maximum(np.cos(a), 0))[:, None] * Z
                surface("Visor", [pts, edge])
                tube(G, edge, 0.006, 5)
                lump(u, 0.194, 0.264, 0.154, 0.065, 0.147, i, 10)


def pole():
    tube(C, [(0, 0, 0), (0, 10.83, 0)], [0.201, 0.114], 16, c="b0b4b5")
    for y in [0.461, 0.753, 1.1, 1.954, 4.602, 5.75, 6.745, 8.92, 10.33]:
        cyl(M, 0, y, 0, 0.222 - y * 0.0084, 0.071, 12, dark)
    for i in range(6):
        cyl(M, 0, 0.702 + i * 0.171, 0, 0.21, 0.084, 16, "f5b845")
    for y in [6.77, 10.33]:
        box("Steel", 0, y, 0, 0.117, 0.112, 2.314)
        cap(0, y + 0.049, 0, 0.149, 0.12, 2.345)
        for s in [-1, 0, 1]:
            for j in range(3):
                cyl(E, 0.103, y + 0.114 + 0.051 * j, s * 0.961, 0.074, 0.043, 9, cream)
    for s in [-1, 1]:
        cyl(M, 0, 8.29, 0.421 * s, 0.244, 1.168, 15, "748389")
        for y in [7.827, 8.714, 8.88]:
            cyl(G, 0, y, 0.421 * s, 0.266, 0.045, 14)
        lump(0, 8.92, 0.421 * s, 0.286, 0.141, 0.287, s, 11)
        tube(G, bez((0, 8.89, 0.421 * s), (0.332, 9.33, 0.572 * s), (0.121, 10.554, s * 0.96)), 0.02, 6)
    tube(M, [(0, 4.735, 0), (0, 5.17, 0.677), (0, 5.26, 1.047)], 0.045, 8, dark)
    box(M, 0, 5.271, 1.154, 0.302, 0.18, 0.71, 0.073, dark)
    box("Lamplight", 0, 5.192, 1.16, 0.259, 0.045, 0.598, 0.021)
    cap(0, 5.338, 1.135, 0.355, 0.177, 0.759)
    box(M, 0, 2.023, 0.195, 0.227, 0.546, 0.105, 0.019, "ddddc7")
    box(M, 0, 2.166, 0.255, 0.19, 0.078, 0.021, c=teal)


def utilities():
    positions = []
    with node("Wires"):
        for s, xs in [
            (-1, [-120, -98, -72, -47, -25, -11, 7, 32, 53, 76]),
            (1, [-112, -81, -54, -31, -10, 14, 36, 64]),
        ]:
            z = s * 4.398
            positions.extend((x, 0, z, pi if s > 0 else 0) for x in xs)
            for a, b in zip(xs, xs[1:]):
                for h, d in [
                    (10.54, -0.96),
                    (10.54, 0),
                    (10.54, 0.96),
                    (6.97, -0.96),
                    (6.97, 0.96),
                    (6.58, 0.12),
                    (5.731, 0.07),
                ]:
                    tube(
                        G,
                        bez(
                            (a, h, z + d),
                            ((a + b) / 2, h - 0.0024 * (a - b) ** 2, z + d),
                            (b, h, z + d),
                            k=15,
                        ),
                        0.014 if h > 7 else 0.026,
                        5,
                    )
                if not (a in [-98, -11]):
                    tube(
                        G,
                        bez((a, 6.69, z), (a + 2, 4.794, z * 1.38), (a + 3.35, 5.08, z * 2.08), k=11),
                        0.017,
                        5,
                    )
    instances("Pole", positions, pole)


def tree(seed, hero=False):
    rng = Random(seed)

    def wood(path, r):
        tube("Bark", path, r, 9 if r[0] > 0.06 else 5, "866a54", caps=False, flute=0.096)

    wood(
        [
            (0, 0.018, 0),
            (0.074, 1.29, 0),
            (-0.09, 2.27, 0.029),
            (0.12, 3.46, 0),
            (0.096, 4.69, -0.085),
            (0.15, 5.98, -0.086),
        ],
        [0.257, 0.186, 0.167, 0.124, 0.089, 0.028],
    )
    lump(0, 0.193, 0, 0.466, 0.264, 0.443, seed, 10)
    for i in range(11):
        a = i * 2.4 + seed
        if hero and abs((a + pi) % tau - pi) < 0.86:
            a += 1.41
        h = 2.385 + 0.296 * i
        t = V([sin(a), 0, cos(a)])
        b = V([cos(a), 0, -sin(a)])
        root = V([0.018, h, 0])
        p = root + t * rng.uniform(0.364, 0.756) + 0.581 * Y
        q = p + t * rng.uniform(0.53, 1.01) + Y * rng.uniform(0.314, 0.747)
        end = q + t * 0.478 + b * 0.269 + Y * rng.uniform(0.486, 1.27)
        wood([root, p, q, end], [0.092, 0.076, 0.042, 0.012])
        tube(
            "Powder",
            [p + Y * 0.065, (p + q) / 2 + Y * 0.107, q + Y * 0.065],
            [0.053, 0.141, 0.078],
            8,
            "e2eefa",
        )
        for s in [-1, 1]:
            fork = q + b * s * rng.uniform(0.235, 0.642) + Y * 0.278
            tip = fork + t * rng.uniform(0.19, 0.662) + Y * rng.uniform(0.228, 0.833)
            wood([p, fork, tip], [0.042, 0.026, 0.008])
            tube(
                "Powder",
                [p + Y * 0.062, (p + fork) / 2 + Y * 0.089, fork + Y * 0.035],
                [0.032, 0.104, 0.051],
                7,
                "d8e5f2",
            )
            lump(*((fork + p) / 2 + Y * 0.085), 0.225, 0.125, 0.188, i, 9)
            for j in range(3):
                u = (fork + tip) / 2 if j == 1 else tip if j == 0 else end
                v = (
                    u
                    + b * rng.uniform(-0.361, 0.391)
                    + t * rng.uniform(-0.314, 0.46)
                    + Y * rng.uniform(0.115, 0.672)
                )
                wood([u, v], [0.016, 0.0035])
                if j == 1:
                    wood([v * 0.36 + u * 0.64, v - b * 0.32 + Y * 0.044], [0.01, 0.003])
                else:
                    wood(
                        [v * 0.63 + u * 0.37, v + t * 0.116 + b * 0.094 * s + Y * 0.171], [0.007, 0.002]
                    )
    if hero:
        wood(
            [
                (0, 2.086, 0),
                (0.256, 2.75, 0.638),
                (0.792, 3.163, 1.47),
                (1.208, 3.364, 2.454),
                (1.013, 3.505, 3.722),
            ],
            [0.193, 0.151, 0.122, 0.094, 0.035],
        )
        for s in [-1, 1]:
            wood(
                [
                    (0.792, 3.163, 1.47),
                    (0.809 + s * 0.61, 3.347, 2.117),
                    (0.94 + s * 0.786, 3.44, 2.93),
                    (0.952 + s * 1.32, 3.704, 3.35),
                ],
                [0.094, 0.073, 0.048, 0.018],
            )
            wood(
                [
                    (0.94 + s * 0.786, 3.44, 2.93),
                    (1.12 + s * 0.835, 3.696, 3.237),
                    (1.33 + s * 1.226, 4.131, 3.552),
                ],
                [0.036, 0.023, 0.006],
            )
        # Local +Z points across the lay-by. Separate the complete falling mass.
        with node("BranchSnow", (1, 3.417, 2.41)):
            lump(0, 0.204, 0, 0.852, 0.343, 1.217, 31, 30)
            for i in range(17):
                x = R.uniform(-0.683, 0.661)
                z = R.uniform(-1.036, 0.88)
                lump(x, 0.159 + 0.088 * z, z, 0.353, 0.24, 0.484, i, 15)
            for s in [-1, 1]:
                lump(s * 0.798, 0.131, 0.41, 0.253, 0.198, 0.538, s, 14)
        tube(
            "Powder",
            [(0.076, 2.54, 0.279), (0.287, 2.943, 0.626), (0.71, 3.317, 1.358)],
            [0.116, 0.172, 0.058],
            9,
            "e2e9fb",
        )


def street_trees():
    for i, xs in enumerate(
        [
            [-113, -79, -59, -42, -14, 12, 28, 48, 71],
            [-104, -68, -50, -34, -19, 2, 30, 55, 73],
            [-117, -90, -62, -39, -1, 10, 34, 60],
        ]
    ):
        pts = [
            (x, 0, (-4.84 if i == 0 or (i == 1 and x not in [2, -104]) else 4.77), x * 0.27) for x in xs
        ]
        instances("Tree" + str(i), pts, lambda: tree(i + 2))
    with node("SnowTree", (-3, 0, -8.4)):
        tree(7, True)


if __name__ == "__main__":
    materials()
    roadway()
    parking()
    blocks()
    for params in [
        ("Main", 24.8, -4.017, -pi / 2),
        ("Opposite", 15.2, 4.017, pi / 2),
        ("East", 24.017, 4.8, pi),
        ("West", 15.983, -4.8, 0),
    ]:
        signal(*params)
    utilities()
    street_trees()
    scene("town")
