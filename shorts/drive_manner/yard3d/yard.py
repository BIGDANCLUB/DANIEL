"""DM-026. Nine through bays, entry at -Z, plaza to the north (+Z)."""

from build import *
from plants import branch_atlas, tree, hedge
import cv2

R = Random(260)
C, K, E, P, N = "Concrete", "Graphite", "Enamel", "Powder coat", "Nickel"
teal = "13655e"
blue = "084799"
white = "fffdf1"
red = "c7442e"
dark = "213943"

BAY = 13.5
END = BAY * 1.5
EXT = END - 16  # Move both aisles and their scenery out with the new end lines.
TIMES = [22, 21, 20, 19, 18, 18, 17, 17, 17]  # -X to +X. At 17:00 every lane is still full.


def lettering(name, text, bg, fg=white, w=1024, h=192):
    im = Image.new("RGB", (w, h), "#" + bg)
    d = ImageDraw.Draw(im)
    d.text(
        (w / 2, h * 0.46),
        text,
        "#" + fg,
        font(min(int(w * 0.906 / len(text)), int(h * 0.794)), "Black"),
        anchor="mm",
    )
    ink(name, im, rough=0.4)


def sign_art():
    im = Image.new("RGB", (1280, 1280), "#" + blue)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((23, 23, 1256, 1256), 69, outline="white", width=22)
    d.rounded_rectangle((207, 154, 818, 503), 14, fill="white")
    d.polygon([(856, 246), (973, 246), (1076, 390), (1076, 565), (856, 565)], "white")
    d.polygon([(891, 279), (957, 279), (1030, 386), (891, 386)], "#" + blue)
    d.rectangle((186, 529, 951, 569), "white")
    for x in [309, 484, 928]:
        d.ellipse((x - 89, 482, x + 89, 660), "#" + blue)
        d.ellipse((x - 68, 504, x + 68, 640), "white")
    d.text((640, 845), "大型車専用", "white", font(222, "Black"), anchor="mm")
    d.rounded_rectangle((56, 1015, 1224, 1221), 29, fill="white")
    for y, line in [(1058, "出発時間ごとに、"), (1150, "前から詰めて停めてください")]:
        d.text((640, y), line, "#" + blue, font(79, "Black"), anchor="mm")
    ink("TruckOnly", im, rough=0.38)
    im = Image.new("RGB", (1024, 1024), "#fffbe8")
    d = ImageDraw.Draw(im)
    for i in range(60):
        a = tau * i / 60

        def point(r):
            return 512 + r * sin(a), 512 - r * cos(a)

        d.line([point(464 if i % 5 else 415), point(482)], "#182934", 7 if i % 5 else 18)
        if not i % 5:
            x, y = point(342)
            d.text((x, y - 7), str(i // 5 or 12), "#172834", font(114, "Black"), anchor="mm")
    ink("Dial", im, em="fffbe8", glow=0.14)
    lettering("Meals", "定食", "bd4a2d", w=284)
    lettering("Gifts", "名物", "16655b", w=284)
    lettering("Food", "食堂  かぜの椀", "944226")
    lettering("Store", "売店  木のしずく", teal)
    lettering("Toilet", "トイレ   WC", "225479")
    lettering("Main", "みどり路  サービスエリア", dark, w=1536)
    lettering("Small", "Ｐ  普通車", blue, w=640)
    lettering("Tea", "お 茶", "326755", w=396)
    lettering("Cold", "つめたい", "0f699f", w=534)
    lettering("Noodle", "そば ・ うどん", "a4452f", w=847)
    lettering("Souvenir", "おみやげ", "176551", w=550)


def paving():
    # A patch of pavement repeats every three bays. Scuffs and porous oil bleed
    # are integrated into the albedo to keep low-angle shots free of z fighting.
    rng = np.random.default_rng(2601)
    w, h = 1050, int(END * 200)

    def noise(nx, ny):
        a = rng.standard_normal((ny, nx), dtype="f")
        return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)

    x = np.linspace(-5.25, 5.25, w, dtype="f")[None, :]
    z = np.linspace(END, -END, h, dtype="f")[:, None]
    dust = noise(w, h)
    base = 79 + noise(20, 51) * 3 + noise(122, 343) * 4 + noise(502, 1520) * 6 + dust * 12
    drive = Image.fromarray(np.uint8(np.clip(base[:1024, :1024, None] + [-3, 0, 3], 9, 255)))
    wear = noise(325, 44)
    for cx in [-3.5, 0, 3.5]:
        drift = 0.05 * noise(1, 8) + 0.009 * noise(1, 24)
        for s in [-1, 1]:
            lane = x - cx + 0.986 * s + drift
            base -= np.exp(-(lane**2) * 9) * (10 + wear * 2)
            path = lane + 0.2 * noise(1, 5) + s * 0.042 * np.maximum(0, -z - END + 5) ** 2
            base -= (
                np.clip((0.153 - abs(path)) * 49, 0, 1)
                * np.maximum(0, 8 + 6 * noise(1, 15) + 3 * wear)
                * (1 + 0.25 * np.sin(path * 144))
            )
        for zz in [-16, -10, -3, 3, 10, 16]:
            offx, offz = cx + R.uniform(-0.29, 0.29), zz + R.uniform(-1.4, 1.4)
            for j in range(10):
                u, v = R.gauss(offx, 0.143), R.gauss(offz, 0.23)
                i, k = int((u + 5.25) * 100), int((END - v) * 100)
                a, b = slice(k - 59, k + 60), slice(i - 59, i + 60)
                r = R.uniform(0.018, 0.213)
                dst = ((x[:, b] - u) ** 2 + 0.7 * (z[a] - v) ** 2) / r**2
                base[a, b] -= np.clip(1.16 - dst + wear[a, b] * 0.29 + dust[a, b] * 0.14, 0, 1) * R.uniform(
                    13, 39
                )
    for j in range(39):
        u, v = R.randrange(w), R.randrange(h)
        theta = R.uniform(-pi, pi)
        for k in range(R.randint(6, 38)):
            a = theta + R.uniform(-0.93, 0.93)
            xx, yy = int(u + cos(a) * 14), int(v + sin(a) * 14)
            cv2.line(base, (u, v), (xx, yy), R.uniform(25, 51), R.choice([1, 1, 2]))
            if R.random() < 0.14:
                cv2.line(base, (u, v), (u + R.randint(-32, 32), v + R.randint(-32, 32)), 49, 1)
            u, v = xx, yy
    im = Image.fromarray(np.uint8(np.clip(base[..., None] + [-3, 0, 3], 9, 255)))
    ink("Asphalt", im, rough=0.92, ao=0)
    ink("Drive", drive.resize((768, 768)), tile=10.24, rough=0.91, ao=0)
    for m, word in [("Large", "大型"), ("Marking", ""), ("Direction", "↑")]:
        mask = Image.new("L", (768, 512), 0 if word else 255)
        d = ImageDraw.Draw(mask)
        if word == "大型":
            d.text((384, 224), word, 255, font(366, "Black"), anchor="mm")
        if word == "↑":
            d.polygon(
                [(384, 3), (745, 189), (485, 189), (485, 505), (283, 505), (283, 189), (23, 189)], 255
            )
        mask = np.array(mask)
        a = rng.normal(218, 19, mask.shape)
        a += cv2.resize(rng.normal(0, 13, (65, 96)), (768, 512))
        mask[a < (144 if m == "Marking" else 159)] = 0
        ink(
            m,
            Image.fromarray(np.uint8(np.clip(np.stack([a, a, a - 6, mask], 2), 0, 255))),
            png=True,
            cut=0.43,
            rough=0.88,
            ao=0,
        )


def departures():
    for i, hour in enumerate(TIMES):
        x = (i - 4) * 3.5
        # The second copy remains visible between the rear cab and the minivan.
        tag = f"{hour}" if i <= 4 else f"{hour}_{i}"  # lanes may share an hour
        name = f"Departure{tag}"
        im = Image.new("RGBA", (896, 960), (250, 250, 246, 0))
        d = ImageDraw.Draw(im)
        for y, word, size in [(228, f"{hour}時", 382), (679, "出発", 410)]:
            d.text((448, y), word, "#fafaf6", font(size, "Black"), anchor="mm", stroke_width=3)
        ink(name, im, png=True, cut=0.43, rough=0.87, ao=0)
        with node(name, (x, 0.005, -END - 2.65), ry(pi)):
            # Leave a painted margin alongside the island at X=-5.25.
            offset = {3: -0.14, 2: 0.14}.get(i, 0)
            plane(name, offset, 0, 0, 2.86 if offset else 3.015, 4.86)
            if abs(x) <= 3.5:
                w, h = (2.95, 3.83) if x == 0 else (2.53, 3.12)
                plane(name, 0, 0, 4.63 - END - 2.65, w, h)
        if abs(x) > 3.5:
            continue
        # A right-pointing tab identifies the lane on the driver's right of the post.
        mark = f"TimeSign{tag}"
        im = Image.new("RGB", (640, 568), "#" + blue)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((12, 12, 627, 555), 31, outline="white", width=10)
        d.text((320, 147), f"{hour}時", "white", font(251, "Black"), anchor="mm")
        d.text((239, 400), "出発", "white", font(189, "Black"), anchor="mm")
        d.polygon(
            [(448, 391), (501, 391), (501, 349), (585, 409), (501, 469), (501, 427), (448, 427)], "#ffda6a"
        )
        ink(mark, im, rough=0.4)
        with node(mark, (x + 1.75, 0, -END - 0.48), ry(pi)):
            cyl(C, 0, 0.101, 0, 0.18, 0.202, 20, b=0.018)
            cyl(N, 0, 1.23, 0, 0.046, 2.46)
            for y in (0.47, 0.65, 0.83):
                cyl(P, 0, y, 0, 0.049, 0.09, c="ffb425")
            box(N, 0, 2.23, 0.075, 0.88, 0.79, 0.064, 0.025)
            panel(mark, 0, 2.23, 0.11, 0.86, 0.763)


def guide_map():
    # Fictional, north-up plan with a river and a highlighted rest stop.
    im = Image.new("RGB", (960, 720), "#faf3dd")
    d = ImageDraw.Draw(im)
    for x, y, r in [(60, 180, 163), (200, 70, 146), (88, 536, 112), (862, 615, 233), (765, 60, 122)]:
        d.ellipse((x - r, y - r, x + r, y + r), "#b6d5a1")
    d.line([(613, 0), (608, 114), (711, 220), (684, 353), (774, 431), (862, 720)], "#78bfdb", 54, "curve")
    for x in range(35, 920, 118):
        d.line((x, 0, x - 75, 720), "#ffffff", 14)
    for y in range(91, 720, 108):
        d.line((0, y, 960, y + 62), "#ffffff", 14)
    for road, color, width in [
        ([(59, 0), (214, 219), (547, 278), (580, 430), (427, 720)], "#e7ae52", 24),
        ([(475, 0), (436, 135), (521, 207), (718, 178), (960, 231)], "#e7ae52", 24),
        ([(0, 645), (199, 420), (447, 420), (593, 351), (804, 338), (960, 185)], "#218976", 42),
    ]:
        d.line(road, "#ffffff", width + 14, "curve")
        d.line(road, color, width, "curve")
    for x, y, t in [(190, 215, "花の丘"), (722, 174, "水の森"), (462, 622, "南口")]:
        d.rounded_rectangle((x - 87, y - 33, x + 87, y + 33), 15, "white")
        d.text((x, y - 4), t, "#213943", font(44), anchor="mm")
    d.polygon([(351, 420), (281, 329), (421, 329)], "#d83923")
    d.ellipse((275, 237, 427, 382), "#d83923")
    d.ellipse((316, 277, 386, 347), "white")
    d.rounded_rectangle((221, 452, 481, 536), 19, "#d83923")
    d.text((351, 490), "現在地", "white", font(60, "Black"), anchor="mm")
    ink("GuideMap", im, rough=0.64)


def flowers():
    with pose((1.06, 1.031, -0.022)):
        lathe(
            E,
            0,
            0,
            0,
            [
                (0.074, 0),
                (0.104, 0.04),
                (0.112, 0.154),
                (0.07, 0.235),
                (0.078, 0.26),
                (0.066, 0.26),
                (0.061, 0.231),
            ],
            c="247e83",
        )
        torus(E, 0, 0.225, 0, 0.076, 0.006, c="ffcf73")
        for i, (x, y, z, color) in enumerate(
            [
                (-0.172, 0.437, 0.012, "f39326"),
                (0.03, 0.578, -0.036, "eb5168"),
                (0.162, 0.486, 0.025, "fff5d8"),
                (-0.095, 0.558, -0.015, "fff8ee"),
                (-0.02, 0.401, 0.089, "ffbd31"),
                (0.097, 0.371, 0.098, "ed5963"),
            ]
        ):
            tube(P, [(0, 0.106, 0), (x * 0.24, 0.26, z * 0.25), (x, y, z)], 0.005, c="458041")
            with pose((x * 0.76, y * 0.48 + 0.125, z * 0.52), rz(1.08 if x < 0 else -1.08)):
                ell(P, 0, 0.046, 0, 0.026, 0.084, 0.015, 10, 5, c="578535")
            with pose((x, y, z), ry(x * 3) @ rx(-0.47 + 0.26 * cos(i))):
                for j in range(9):
                    with pose(r=rz(j * tau / 9)):
                        ell(E, 0, 0.039, 0, 0.017, 0.034, 0.012, 9, 5, c=color)
                ell(E, 0, 0, 0.012, 0.025, 0.025, 0.015, 12, 6, c="de781f")


def information():
    lettering("Information", "案 内 所", teal, w=768, h=198)
    lettering("Guidance", "ご案内", teal, w=768, h=282)
    lettering("MapRack", "エリアマップ", teal, w=664, h=170)
    guide_map()
    mat("Wall", "ffedcf", rough=0.85)
    with node("InfoDesk", (300, 0, 0), ry(pi)):
        # Open-front set. +Z in this local frame faces the customer.
        box(C, 0, -0.055, 0, 7, 0.11, 4.2, c="e5dbcc")
        box("Wall", 0, 1.82, -1.76, 7, 3.64, 0.12, step=0.6)
        box("Wood", 0, 0.511, -1.67, 7, 1.022, 0.063, c="c28b59")
        box(P, 0, 1.022, -1.615, 7, 0.045, 0.116, c=teal)
        for side in [-1, 1]:
            box("Plaster", 3.44 * side, 1.82, 0, 0.12, 3.64, 3.4, c="ffefd9")
            for j in range(15):
                box("Wood", side * (2.15 + j * 0.086), 1.81, -1.631, 0.061, 3.62, 0.144, 0.007, c="b78159")
        box("Wood", -1.39, 1.783, -1.628, 1.388, 1.075, 0.1, 0.014, c="98552f")
        box(P, -1.39, 1.783, -1.568, 1.33, 1.015, 0.024, c=white)
        panel("GuideMap", -1.39, 1.783, -1.553, 1.246, 0.935)
        box(P, 0.447, 2.152, -1.612, 1.938, 0.565, 0.16, 0.035, c=teal)
        panel("Guidance", 0.701, 2.152, -1.529, 1.398, 0.513)
        disc("Paper", -0.22, 2.152, -1.521, 0.208, 0.022)
        disc(P, -0.22, 2.257, -1.502, 0.037, 0.021, teal)
        box(P, -0.22, 2.102, -1.503, 0.061, 0.153, 0.024, c=teal)
        box("Wood", 0, 0.476, 0, 3.02, 0.94, 0.59, 0.037, c="c29366")
        box(P, 0, 0.98, 0, 3.186, 0.102, 0.746, 0.029, c="f0eadb")
        box(P, 0, 0.82, 0.302, 3, 0.079, 0.038, c=teal)
        box(K, 0, 0.083, 0.291, 3, 0.108, 0.025)
        box(E, 0, 0.484, 0.309, 1.659, 0.472, 0.017, 0.008, c=teal)
        panel("Information", 0, 0.484, 0.321, 1.64, 0.419)
        for j in range(12):
            for side in [-1, 1]:
                box("Wood", side * (0.89 + 0.051 * j), 0.471, 0.302, 0.035, 0.588, 0.028, 0.005, c="a76c42")
        flowers()
        box(K, -0.55, 1.06, 0, 0.283, 0.058, 0.212, 0.024)
        box(N, -0.55, 1.082, 0.1, 0.237, 0.009, 0.008)
        disc("Light", -0.55, 1.057, 0.107, 0.008, 0.004, c=red)
        cyl(N, -0.55, 1.11, 0, 0.032, 0.045, 24)
        tube(
            K,
            [
                (-0.55, 1.12, 0),
                (-0.55, 1.265, 0),
                (-0.533, 1.316, -0.015),
                (-0.491, 1.355, -0.053),
                (-0.315, 1.44, -0.234),
            ],
            0.013,
            12,
        )
        tube(N, [(-0.36, 1.418, -0.188), (-0.306, 1.444, -0.242)], 0.02, 14)
        with pose((-0.287, 1.454, -0.26), ry(-0.78) @ rx(0.315)):
            ell("Rubber", 0, 0, 0, 0.045, 0.045, 0.081)
        box(P, -1.14, 1.155, 0.034, 0.608, 0.221, 0.198, 0.021, c="f9f1d9")
        panel("MapRack", -1.14, 1.149, 0.135, 0.485, 0.125)
        for i in range(4):
            with pose((-1.36 + 0.147 * i, 1.292, 0.019), rz(0.051 * cos(i * 2))):
                box("Paper", 0, 0, 0, 0.132, 0.309, 0.073, 0.003, c=[red, teal, "d1963b", blue][i])
                box("Paper", 0, 0.106, 0.038, 0.106, 0.013, 0.004)
                box("Paper", 0, 0.069, 0.038, 0.076, 0.008, 0.004)
        cyl(K, 0.442, 1.051, 0.171, 0.071, 0.036, 32)
        ell(N, 0.442, 1.071, 0.171, 0.067, 0.056, 0.067)
        cyl(N, 0.442, 1.133, 0.171, 0.012, 0.034, 12)
        cyl(N, 0.442, 1.154, 0.171, 0.021, 0.013, 16)
        box("Paper", -0.21, 1.035, 0.175, 0.297, 0.008, 0.21)
        beam(P, (-0.315, 1.046, 0.131), (-0.191, 1.046, 0.218), 0.013, c=blue)


def road():
    with node("TruckBays"):
        extras["TruckBays"] = dict(width=3.5, length=BAY, line=0.15, departureHours=TIMES)
        sheet("Asphalt", [0, 0, 0], [31.5, 0, 0], [0, 0, -2 * END], (36, 41), fit=True)
        # Preserve metres of detail when tiled across the nine lanes.
        S.objects[S.name, "Asphalt"][-1][3][:, 0] *= 3
        for x, z, w, d in [
            (0, -END - 13, 120, 26),
            (0, END + 17, 120, 34),
            (-37.875, 0, 44.25, 2 * END),
            (37.875, 0, 44.25, 2 * END),
        ]:
            sheet("Drive", [x, 0, z], [w, 0, 0], [0, 0, -d], (int(w), int(d)), c=1.02)
        for i in range(10):
            x = (i - 4.5) * 3.5
            sheet("Marking", [x, 0.006, 0], [0.15, 0, 0], [0, 0, -2 * END - 0.15], (1, 21))
        for z in [-END, -BAY / 2, BAY / 2, END]:
            sheet("Marking", [0, 0.005, z], [31.5, 0, 0], [0, 0, -0.15], (18, 1))
        for i in range(-4, 5):
            with pose((i * 3.5, 0, 0), ry(pi)):
                for z in ([-14, -4.65, 14] if i == 0 else [-14, 0, 14]):
                    plane("Large", 0, 0.004, z, 2.625, 2.471)
                for z in [-18, 9.4]:
                    plane("Direction", 0, 0.004, z, 1.36, 2.346)
        for s in [-1, 1]:
            with pose((s * 21, 0, 0), ry(pi if s < 0 else 0)):
                for z in [-9, 2, 13]:
                    plane("Direction", 0, 0.003, z, 1.85, 3.55)
            for z in [-24 - EXT, 21 + EXT]:
                with pose((s * 10, 0, z), ry(pi / 2 * s)):
                    plane("Direction", 0, 0.003, 0, 1.88, 3.718)
        for i in range(11):
            plane("Marking", -17.9, 0.003, 16.72 + EXT + i * 0.934, 3.87, 0.417)
    with node("SmallLot"):
        for s in [-1, 1]:
            for z in [-10, 4, 16]:
                for i in range(10):
                    x = s * (27.55 + i * 2.85)
                    plane("Marking", x, 0.003, z, 0.114, 5.56)
                    if i == 9:
                        continue
                    plane("Marking", x + s * 1.426, 0.003, z + 2.721, 2.736, 0.12)
                    for off in [-0.59, 0.59]:
                        box(C, x + s * 1.426 + off, 0.066, z + 1.889, 0.625, 0.131, 0.172, 0.02)
            with pose((s * 26, 0, 19.23), ry(pi)):
                cyl(N, 0, 1.667, 0, 0.077, 3.33)
                box(K, 0, 2.844, 0, 2.42, 0.806, 0.09, 0.044)
                panel("Small", 0, 2.844, 0.05, 2.38, 0.774)
    instances(
        "ParkedBlue",
        [(31.825, 0, 3.7, pi), (-46.075, 0, -10.3, pi), (40.375, 0, 15.7, pi)],
        lambda: parked("426581"),
    )
    instances("ParkedPearl", [(-37.525, 0, 15.7, pi), (43.225, 0, -10.3, pi)], lambda: parked("ebebdd"))
    with node("Refuge", (-5.25, 0, -END - 1.71)):
        box(C, 0, 0.076, 0, 0.94, 0.152, 3.08, 0.068, c="efe4ce")
        for x in [-0.41, 0.41]:
            box(P, x, 0.154, 0, 0.07, 0.005, 2.93, c="edb434")
    with node("SignLarge", (-5.25, 0.152, -END - 0.95), ry(pi)):
        box(C, 0, 0.126, 0, 0.553, 0.252, 1.481, 0.074)
        cyl(N, 0, 3.365, 0, 0.105, 6.73, 24)
        for j in range(3):
            cyl(E, 0, 0.436 + 0.206 * j, 0, 0.109, 0.091, 20, "f6a322")
        cyl(K, 0, 0.268, 0, 0.205, 0.033, 20)
        for j in range(6):
            cyl(N, 0.16 * cos(j * tau / 6), 0.296, 0.16 * sin(j * tau / 6), 0.018, 0.033, 6)
        box(N, 0, 5.618, 0.129, 2.854, 2.854, 0.116, 0.057)
        panel("TruckOnly", 0, 5.618, 0.19, 2.82, 2.82)
        for y in [4.752, 6.478]:
            box(K, 0, y, 0.05, 2.451, 0.094, 0.061)
            cyl(N, 0, y, 0, 0.135, 0.146)
    with node("Clock", (-7.72, 4.48, 26.89 + EXT), ry(pi)):
        cyl(K, 0, -2.615, -0.134, 0.159, 3.61, 24)
        cyl(N, 0, -4.18, -0.134, 0.245, 0.357)
        disc(K, 0, 0, -0.12, 1.171, 0.26, n=80, b=0.037)
        disc(E, 0, 0, 0.014, 1.106, 0.027, white, n=80)
        ring(N, 0, 0, 0.023, 1.119, 0.031, n=80)
        a = np.linspace(0, tau, 97)
        x, y = np.cos(a), np.sin(a)
        add(
            "Dial",
            np.stack([x * 1.095, y * 1.095, x * 0 + 0.036], 1),
            Z,
            [(0, j, j + 1) for j in range(1, 95)],
            np.stack([0.5 + x * 0.5, 0.5 - y * 0.5], 1),
        )
        for m, z, h, w, col in [
            ("HourHand", 0.065, 0.617, 0.108, dark),
            ("MinuteHand", 0.113, 0.888, 0.069, red),
        ]:
            with node(m, (0, 0, z)):
                box(E, 0, h / 2 - 0.065, 0, w, h + 0.13, 0.031, 0.014, c=col)
        disc(K, 0, 0, 0.144, 0.101, 0.042)
        disc(N, 0, 0, 0.168, 0.042, 0.014)


def vending():
    box(E, 0, 0.967, 0, 1.108, 1.886, 0.81, 0.04, c=R.choice([red, "f4f4e7", "147188"]))
    box(K, 0, 1.284, -0.405, 1.006, 1.075, 0.046, 0.016)
    box("Light", 0, 1.297, -0.428, 0.926, 0.979, 0.014)
    box(K, 0, 0.246, -0.406, 0.747, 0.223, 0.064, 0.022)
    box(N, 0, 0.255, -0.446, 0.618, 0.091, 0.018)
    for i in range(3):
        y = 0.995 + i * 0.312
        box(N, 0, y - 0.105, -0.471, 0.955, 0.065, 0.121)
        for j in range(7):
            x = -0.391 + 0.13 * j
            col = R.choice(["185286", "e0552b", "97b349", "513624", "ebbe34", "8cded1", "228368"])
            cyl(E, x, y + 0.037, -0.465, 0.046, 0.212, 10, col)
            cyl(N, x, y + 0.156, -0.465, 0.033, 0.029, 10)
            cyl(E, x, y + 0.037, -0.465, 0.047, 0.045, 10, white)
            box(K, x, y - 0.111, -0.532, 0.094, 0.032, 0.014)
            box("Light", x, y - 0.109, -0.541, 0.054, 0.019, 0.007, c="71e8f5")
    box(K, 0.315, 0.583, -0.441, 0.292, 0.226, 0.049, 0.022)
    box(N, 0.318, 0.604, -0.469, 0.216, 0.027, 0.018)
    box("Light", 0.318, 0.551, -0.469, 0.166, 0.038, 0.019, c="70df8c")
    with pose((-0.161, 0.589, -0.412), ry(pi)):
        panel("Cold", 0, 0, 0, 0.496, 0.155)


def bench():
    for i in range(5):
        box("Wood", 0, 0.43, 0.09 * i - 0.18, 1.978, 0.073, 0.082, 0.01, c="ce996e")
    for i in range(3):
        box("Wood", 0, 0.582 + 0.131 * i, 0.216 + 0.016 * i, 1.978, 0.117, 0.062, 0.011, c="ce996e")
    for s in [-1, 1]:
        x = s * 0.756
        box(K, x, 0.226, 0, 0.064, 0.421, 0.347, 0.019)
        beam(K, (x, 0.393, 0.167), (x, 0.894, 0.283), 0.052)
        tube(K, [(x, 0.423, -0.161), (x, 0.623, -0.16), (x, 0.623, 0.234)], 0.023)


def window_display():
    # Shallow shop displays behind blue-grey reflections.
    for k in range(4):
        im = Image.new("RGB", (360, 544), "#1e3945")
        d = ImageDraw.Draw(im)
        for j in range(5):
            x = R.randint(0, 330)
            d.rectangle((x, 0, x + 41, 544), "#354f55")
            d.rectangle((x + 6, 68, x + 24, 495), "#4a5c56")
        for y in [44, 119]:
            d.rounded_rectangle((61, y, 309, y + 8), 3, "#f5daa4")
        for y in [279, 352, 425]:
            for i in range(12):
                x = i * 30 + 4
                h = R.randrange(24, 55)
                d.rectangle(
                    (x, y - h, x + 22, y),
                    R.choice(["#ad854b", "#9d6548", "#b3a07d", "#c6ac64", "#829980", "#954b34"]),
                )
                d.rectangle((x, y - 19, x + 21, y - 10), "#cebb98")
            d.rectangle((0, y, 359, y + 8), "#4c4945")
            d.rectangle((0, y + 9, 359, y + 14), "#948b73")
        d.rectangle((0, 441, 359, 543), "#394549")
        d = ImageDraw.Draw(im, "RGBA")
        d.polygon([(0, 109), (359, 140), (359, 300), (0, 276)], (164, 196, 222, 54))
        d.rectangle((0, 0, 359, 543), (35, 61, 74, 89))
        ink("Display" + str(k), im, rough=0.224, metal=0.23, em="fff4d6", glow=0.19)


def plaza():
    window_display()
    with node("Plaza"):
        box(C, 0, 0.036, 34, 108, 0.173, 15, 0.022, step=2)
        for x in range(-53, 55, 2):
            box(C, x, 0.079, 26.473, 1.989, 0.159, 0.289, 0.013)
        for i in range(104):
            x = i - 51.5
            box(P, x, 0.128, 27.922, 0.987, 0.018, 0.352, c="e7b544")
        for i in range(3):
            box(P, 0, 0.139, 27.822 + 0.098 * i, 104, 0.01, 0.023, c="f9cd54")
        for i in range(5):
            v = -13 + 6 * i
            box(P, v, 0.566, 26.78, 0.099, 0.904, 0.103, 0.026, c="ead9b1")
    with node("Hall", (0, 0.123, 32.15)):
        box("Plaster", 0, 2.755, 6.93, 52, 5.51, 13.8, step=2, c="fff6e4")
        box("Brick", 0, 1.836, 0.02, 52.1, 3.546, 0.34, step=1.6, c="d5bda3")
        box("Wood", 0, 3.745, -1.083, 53, 0.29, 3.397, step=2)
        box(P, 0, 3.79, -2.762, 53.1, 0.36, 0.14, 0.018, c=dark)
        box(P, 0, 5.619, 6.903, 53.1, 0.28, 15.26, 0.035, c=teal)
        box(N, 0, 5.489, -0.693, 53, 0.12, 0.161)
        for j in range(23):
            x = (j - 11) * 2.204
            box(K, x, 1.779, -0.188, 2.145, 3.243, 0.113, 0.015)
            box(
                "Reflect",
                x,
                1.798,
                -0.249,
                2.029,
                3.086,
                0.014,
                c=R.choice(["456773", "3d5863", "35505b"]),
            )
            if 5 <= j <= 21 and j not in [10, 18]:
                with pose((x, 1.798, -0.261), ry(pi)):
                    panel("Display" + str(j % 4), 0, 0, 0, 2.022, 3.076)
            for y in [0.9, 2.772]:
                box(N, x, y, -0.285, 2.072, 0.052, 0.09)
            if j in [3, 10, 18]:
                box(P, x, 1.432, -0.33, 0.057, 2.71, 0.089, c=white)
                for s in [-1, 1]:
                    box(E, x + s * 0.15, 1.141, -0.401, 0.043, 0.488, 0.062, c=white)
            if j % 3 == 0 and j != 6:
                cyl(P, x - 1.1, 1.83, -2.413, 0.105, 3.66, 14, c="ddcfc1")
                cyl(K, x - 1.1, 0.239, -2.413, 0.157, 0.47, 12)
            box("Light", x, 3.578, -1.11, 1.359, 0.039, 0.19)
        for x, name, w in [(-18, "Toilet", 6.7), (-2, "Store", 8.7), (15, "Food", 8.3)]:
            box(P, x, 4.706, -0.03, w + 0.114, 1.245, 0.26, 0.054, c=dark)
            with pose((x, 4.706, -0.166), ry(pi)):
                panel(name, 0, 0, 0, w, 1.15)
        box(P, -2, 6.454, 0.314, 15.83, 2.066, 0.31, 0.073, c=dark)
        with pose((-2, 6.467, 0.143), ry(pi)):
            panel("Main", 0, 0, 0, 15.49, 1.873)
        for x, m in [(-2.9, "Gifts"), (1.6, "Gifts"), (11.1, "Meals"), (17.34, "Meals")]:
            with pose((x, 0, -1.84), ry(pi)):
                box(C, 0, 0.082, 0, 0.537, 0.164, 0.393, 0.028)
                cyl(K, -0.251, 1.214, 0, 0.022, 2.41)
                tube(K, [(-0.251, 2.395, 0), (0.303, 2.395, 0)], 0.018)
                x0, y = np.meshgrid(np.linspace(-0.219, 0.283, 21), np.linspace(0.753, 2.358, 25))
                f = np.sin(x0 * 25 + y * 3) * 0.022 + np.cos(y * 6 + x0 * 9) * 0.018
                surface("Cotton", np.stack([x0, y, f], 2), c=teal if m == "Gifts" else red)
                for i in range(2):
                    with pose((0.036, 1.356 + i * 0.449, 0.046)):
                        panel(m, 0, 0, 0, 0.448, 0.333)
        for x in [-25, -11.29, 6, 24]:
            for i in range(9):
                box("Wood", x + i * 0.133, 1.822, -0.42, 0.079, 3.595, 0.145, c="b88864")
        for x, m in [(-6, "Souvenir"), (2.1, "Tea"), (13.2, "Noodle"), (19.8, "Noodle")]:
            with pose((x, 2.427, -0.386), ry(pi)):
                panel(m, 0, 0, 0, 2.052, 0.626)
        for x in [-22.58, -9.23, 7.93, 22.6]:
            for i in range(2):
                with pose((x + 1.171 * i, 0, -0.84)):
                    vending()
        for x in [-20, -5.5, 3, 12, 18]:
            with pose((x, 0, -3.55)):
                bench()
        for x in [-18, -7, 7, 18]:
            box(K, x, 5.803, 6, 4.334, 0.17, 3.129)
            for i in range(3):
                u = x - 1.4 + i * 1.4
                box(N, u, 6.391, 6, 1.354, 0.968, 1.8, 0.032)
                cyl(K, u, 6.895, 6, 0.57, 0.064, 20)
                for k in range(6):
                    with pose((u, 6.94, 6), ry(pi * k / 6)):
                        box(N, 0, 0, 0, 1.094, 0.016, 0.021)


def parked(color):
    box(E, 0, 0.647, 0, 1.743, 0.756, 3.983, 0.223, c=color)
    for a in [-1, 1]:

        def edge(y, w, z):
            return (a * w, y, z)

        low, high = edge(0.927, 0.827, -1.688), edge(1.448, 0.699, -1.225)
        nose, top = edge(0.921, 0.827, 1.243), edge(1.448, 0.699, 0.693)
        pts = [low, nose, top, high]
        quad("Reflect", *(pts if a < 0 else pts[::-1]), c="294154")
        for j in [0, 1, 2, 3]:
            beam(E, pts[j - 1], pts[j], 0.063, 0.063, 0.016, c=color)
        for z in [-0.843, 0.021]:
            beam(K, edge(0.931, 0.821, z), edge(1.433, 0.7, z), 0.055, 0.092)
        for z in [-0.91, 0.19]:
            box(K, a * 0.872, 0.819, z, 0.012, 0.033, 0.177, 0.005)
        box(K, a * 0.872, 0.436, 0, 0.013, 0.032, 1.853)
        box(K, a * 0.873, 0.671, 0.075, 0.009, 0.531, 0.012)
    for b, t in [(-1.688, -1.225), (1.243, 0.693)]:
        pts = [(-0.827, 0.924, b), (0.827, 0.924, b), (0.699, 1.448, t), (-0.699, 1.448, t)]
        quad("Reflect", *(pts if t > 0 else pts[::-1]), c="254256")
    box(K, 0, 0.249, 0, 1.597, 0.131, 3.688, 0.052)

    box(E, 0, 1.483, -0.26, 1.454, 0.103, 2.029, 0.051, c=color)
    for a in [-1, 1]:
        for b in [-1, 1]:
            with pose((a * 0.793, 0.324, b * 1.232), rz(pi / 2)):
                cyl("Rubber", 0, 0, 0, 0.324, 0.209, 14)
                cyl(N, 0, 0, 0, 0.221, 0.219, 14)
                cyl(K, 0, 0, 0, 0.173, 0.225, 14)
                for i in range(4):
                    with pose(r=ry(i * pi / 4)):
                        box(N, 0, 0, 0, 0.041, 0.228, 0.366)
                cyl(N, 0, 0, 0, 0.069, 0.233, 12)
            box(E, a * 0.591, 0.705, b * 1.984, 0.384, 0.161, 0.043, 0.016, c=red if b < 0 else white)
        box(K, a * 0.772, 1.172, -0.225, 0.059, 0.411, 0.116)
        box(E, a * 0.847, 1.038, 0.619, 0.213, 0.127, 0.142, 0.051, c=color)
        box(K, 0, 0.558, a * 1.983, 0.752, 0.224, 0.042)
        box(E, 0, 0.56, a * 2.009, 0.341, 0.163, 0.011, c=white)


def lamp():
    cyl(C, 0, 0.294, 0, 0.239, 0.588, 14, b=0.03)
    cyl(N, 0, 4.747, 0, 0.108, 8.853, 14)
    for s in [-1, 1]:
        tube(N, [(0, 8.789, 0), (0.44 * s, 9.331, 0), (1.355 * s, 9.503, 0)], 0.06, 8)
        box(K, 1.507 * s, 9.541, 0, 0.979, 0.159, 0.493, 0.066)
        box("Light", 1.507 * s, 9.471, 0, 0.725, 0.063, 0.394, 0.026)
    cyl(K, 0, 9.136, 0, 0.139, 0.292)


def perimeter():
    with node("Barrier", (0, 0, -EXT)):
        for z in [-34.6, -40.7]:
            box(C, 0, 0.51, z, 157, 1.12, 0.482, step=2)
            for i in range(-25, 26):
                box("Noise", i * 3, 2.234, z, 2.969, 2.54, 0.138, c=R.uniform(0.85, 1))
                box(N, i * 3 - 1.5, 2.246, z, 0.124, 2.719, 0.25)
            for i in range(7):
                box(N, 0, 1.062 + i * 0.412, z + 0.078, 153, 0.035, 0.044)
            box(N, 0, 3.542, z, 153, 0.128, 0.223)
        for x in range(-64, 65, 4):
            box(C, x, 0.432, -31.685, 0.136, 0.887, 0.131)
            box(E, x, 0.908, -31.685, 0.186, 0.141, 0.164, c="ffaa38")
        for h in [0.416, 0.729]:
            box(N, 0, h, -31.594, 132, 0.156, 0.125)
    with node("Horizon"):
        plane("Grass", 0, -0.098, 0, 380, 380)
        for layer in range(3):
            a, t = np.meshgrid(np.linspace(0, tau, 363), np.linspace(0, 1, 16))
            r = 63 + layer * 31 + t * 26 + 2 * np.cos(19 * a + 2 * t) + 1.7 * np.sin(33 * a + 4 * t)
            height = (
                9
                + layer * 9
                + np.sin(8 * a + layer) * 2.7
                + np.cos(13 * a - 1.2 * layer) * 1.6
                + np.cos(31 * a + layer) * 0.8
                + 0.52 * np.sin(57 * a)
            )
            y = height * t - 1.8 + np.sin(95 * a + t * 4) * 0.42 + np.sin(131 * a - 3 * t) * 0.29
            c = (
                rgb(["486953", "56756e", "6e8493"][layer])
                * (
                    0.89
                    + 0.13 * np.cos(19 * a + 2 * t)
                    + 0.08 * np.sin(33 * a + 4 * t)
                    + 0.12 * np.sin(94 * a)
                    + 0.14 * t
                )[..., None]
            )
            surface("Hill", np.stack([r * np.sin(a), y, r * np.cos(a)], 2), rev=True, c=c)
    pts = []
    for s in [-1, 1]:
        for j in range(8):
            x, z = s * 17.8, -13.6 + j * 3.8
            box(C, x, 0.102, z, 1.864, 0.207, 3.8, 0.045)
            box("Grass", x, 0.22, z, 1.516, 0.059, 3.73)
            if j % 2 == 0:
                pts.append((x, 0.229, z, R.random() * tau))
            with pose((x, 0.236, z)):
                hedge(0, 0, 0, 1.13, 3.56, 0.826, j + 34)
        pts += [(s * 57, 0.014, z, R.random() * tau) for z in range(-28, 45, 5)]
        pts += [(s * x, 0.13, 28.55 + EXT, R.random() * tau) for x in [15.5, 27, 31, 36, 42, 47, 51]]
        pts += [(s * x, 0.014, -32.89 - EXT, R.random() * tau) for x in range(3, 63, 6)]
        pts += [(s * x, 0.014, 47 + EXT, R.random() * tau) for x in range(3, 63, 6)]
    for j in range(4):
        instances("Tree" + str(j), pts[j::4], lambda: tree(0, 0, 0, 6.74 + j * 0.67, 60 + j, 1.25))
    instances(
        "Forest",
        [(61 * sin(i * 0.08), -0.07, 61 * cos(i * 0.08), i * 0.73) for i in range(79)],
        lambda: tree(0, 0, 0, 9.1, 12, 1.59, True),
    )
    instances(
        "Lamp",
        [
            (s * x, 0, z, 0)
            for s in [-1, 1]
            for x, z in [
                (17.8, -9.8),
                (17.8, 9.2),
                (25, -15),
                (25, 12),
                (34, -24),
                (48, 24),
                (13, -31 - EXT),
            ]
        ],
        lamp,
    )


def main():
    start()
    S.materials.pop("Leaf")
    branch_atlas()
    for m, src, size, scale in [
        (C, "concrete_floor_01", 768, 2.2),
        ("Plaster", "white_plaster_02", 512, 2.4),
        ("Brick", "brick_wall_09", 512, 3),
        ("Wood", "oak_wood_planks", 512, 1.82),
        ("Bark", "japanese_zelkova_bark", 512, 1.3),
        ("Noise", "concrete_block_wall", 512, 3.25),
    ]:
        photo(m, src, size, scale)
    mat("Grass", "728c51", 0.9)
    mat("Hill", rough=1, ao=0)
    mat("Light", "fff4df", 0.23, em="ffeacd", glow=0.45)
    mat("Reflect", rough=0.183, metal=0.49)
    sign_art()
    paving()
    road()
    with pose((0, 0, EXT)):
        plaza()
    departures()
    information()
    perimeter()
    scene("yard")


if __name__ == "__main__":
    main()
