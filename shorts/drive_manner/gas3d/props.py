"""Small hand props and animated instrument inserts for DM017."""

from base import *


def cone():
    rounded("Rubber", 0, 0.029, 0, 0.385, 0.058, 0.385, 0.039, edge=0.008)
    rounded("Plastic", 0, 0.063, 0, 0.36, 0.02, 0.36, 0.032, "fd4512")
    for s in [-1, 1]:
        for a in [-1, 1]:
            cyl("Rubber", s * 0.15, 0.075, a * 0.15, 0.012, 0.004)
    lathe(
        "Enamel",
        0,
        0,
        0,
        [
            (0.172, 0.07),
            (0.172, 0.087),
            (0.154, 0.107),
            (0.042, 0.664),
            (0.041, 0.69),
            (0.035, 0.7),
            (0.025, 0.7),
            (0.023, 0.691),
            (0.025, 0.658),
            (0.13, 0.086),
        ],
        48,
        c="ed3e12",
    )
    for y in [0.234, 0.442]:
        r = 0.155 - (y - 0.107) * 0.112 / 0.557
        lathe("Rail", 0, 0, 0, [(r, y), (r - 0.02, y + 0.1)], 48)
    torus("Plastic", 0, 0.09, 0, 0.168, 0.005, 40, c="f04512")


def can():
    # Stamped steel tank, rolled weld, cap with vents, pressed X ribs and a folded handle
    for y, w, h, d, r, col in [
        (0.013, 0.421, 0.026, 0.294, 0.057, "981221"),
        (0.12, 0.416, 0.214, 0.285, 0.059, "dc2021"),
        (0.128, 0.43, 0.017, 0.30, 0.06, "b91b1b"),
        (0.222, 0.401, 0.038, 0.276, 0.069, "e4241e"),
        (0.243, 0.347, 0.017, 0.243, 0.052, "db2824"),
    ]:
        rounded("Enamel", 0, y, 0, w, h, d, r, col, 0.009, 12)
    for s in [-1, 1]:
        with pose(r=ry(pi * (s > 0))):
            for i in [-1, 1]:
                for h in [0.077, 0.178]:
                    beam(
                        "Enamel",
                        (i * 0.142, h + 0.029, 0.141),
                        (i * 0.089, h - 0.028, 0.141),
                        0.013,
                        0.014,
                        0.005,
                        c="c82021",
                    )
            sticker(label("ガソリン", white, red, 63), 0, 0.178, 0.144, 0.171, 0.057)
            sticker(label("火気厳禁   20 L", "a00c12", white, 54), 0, 0.072, 0.144, 0.161, 0.039)
    for x, r in [(-0.136, 0.043), (0.146, 0.02)]:
        cyl("Steel", x, 0.257, 0, r, 0.03, 32, b=0.004)
        cyl("Steel", x, 0.28, 0, r + 0.005, 0.029, 32, b=0.004)
        for j in range(18):
            a = j * tau / 18
            cyl("Steel", x + (r + 0.004) * cos(a), 0.281, (r + 0.004) * sin(a), 0.003, 0.021, 8)
        torus("Steel", x, 0.294, 0, r * 0.667, 0.0017, 32)
    for s in [-1, 1]:
        curve(
            "Enamel",
            [
                (-0.078, 0.25, s * 0.024),
                (-0.068, 0.312, s * 0.024),
                (-0.042, 0.329, s * 0.024),
                (0.081, 0.329, s * 0.024),
                (0.109, 0.314, s * 0.024),
                (0.119, 0.25, s * 0.024),
            ],
            0.012,
            12,
            "c3191d",
        )
    box("Enamel", 0.02, 0.333, 0, 0.16, 0.016, 0.061, 0.008, c="dc2420")
    curve(
        "Rubber",
        [(-0.132, 0.266, 0.035), (-0.132, 0.231, 0.106), (-0.079, 0.226, 0.123), (0.054, 0.225, 0.121)],
        0.004,
    )
    tube("Black", [(-0.102, 0.256, -0.084), (0.105, 0.256, -0.084)], 0.018, 14)
    for j in range(21):
        with pose((-0.071 + j * 0.007, 0.256, -0.084), rz(pi / 2)):
            torus("Rubber", 0, 0, 0, 0.018, 0.0019, 14, 5)


def triangle():
    for s in [-1, 1]:
        beam("Iron", (-0.207, 0.015, s * 0.155), (0.207, 0.015, -s * 0.155), 0.019, 0.017, 0.004)
        for a in [-1, 1]:
            box("Rubber", a * 0.207, 0.01, s * 0.155, 0.047, 0.02, 0.049, 0.005)
        beam("Steel", (0, 0.025, 0), (s * 0.16, 0.069, 0), 0.014, 0.015)
    box("Black", 0, 0.046, 0, 0.39, 0.041, 0.035, 0.006)
    center = V([0, 0.183, 0])
    for j in range(3):
        with pose(center, rz(j * tau / 3)):
            box("Rubber", 0, -0.121, 0, 0.432, 0.063, 0.021, 0.006)
            box("Enamel", 0, -0.118, 0.012, 0.421, 0.061, 0.014, 0.006, c="b00518")
            box("Enamel", 0, -0.077, 0.002, 0.302, 0.025, 0.011, 0.004, c="ff601f")
            panel("Prism", 0, -0.119, 0.02, 0.372, 0.046)
            for s in [-1, 1]:
                screw(s * 0.194, -0.128, 0.02, 0.006)
    disk("Steel", 0, 0.029, 0, 0.015, 0.048)


def prism():
    y, x = np.mgrid[:96, :768]
    f = np.sin(x * 0.81) + 0.62 * np.sin(y * 1.15 + x * 0.8) + 0.74 * np.sin(y * 1.15 - x * 0.8)
    mat(
        "Prism",
        rough=0.24,
        metal=0.33,
        em="ff1010",
        glow=0.47,
        diff=pic("Reflex", f[:, :, None] * [26, 8, 10] + [227, 21, 23], 96),
    )


def instrument(i):
    n = 896
    yy, xx = np.mgrid[-1:1:896j, -1:1:896j]
    r = np.sqrt(xx * xx + yy * yy)
    f = 0.4 + 0.6 * r**2 + 0.36 * np.cos(np.arctan2(xx, yy) * 2) * r**3
    a = Image.fromarray(np.uint8(np.clip(f[:, :, None] * [12, 18, 27] + [4, 7, 11], 0, 255)))
    d = ImageDraw.Draw(a)

    def pos(t, v):
        return (448 + v * sin(rad(t)), 448 - v * cos(rad(t)))

    def arc(v, t1, t2, col, w):
        d.arc((448 - v, 448 - v, 448 + v, 448 + v), t1 - 90, t2 - 90, "#" + col, w)

    for v, col, w in [
        (425, "1a2839", 21),
        (398, "5999bf", 4),
        (302, "233d51", 2),
        (257, "27384a", 3),
        (239, "102431", 15),
        (191, "1a3246", 2),
    ]:
        arc(v, -131, 131, col, w)
    # Two hundred km/h full scale and an 8k tachometer
    steps = 80 if i == 0 else 100
    for j in range(steps + 1):
        t = -130 + j * 260 / steps
        col = "ff5134" if i == 0 and j >= 64 else "faffff"
        if j % 10 == 0:
            text(a, str(j // 10 if i == 0 else j * 2), *pos(t, 316), 65, col, 103)
        r0, w = (354, 10) if j % 10 == 0 else (366, 6) if j % 5 == 0 else (380, 3)
        d.line([pos(t, r0), pos(t, 394)], "#" + col, w)
    if i == 0:
        arc(419, 78, 130, "f13524", 16)
    text(a, "×1000 r/min" if not i else "km/h", 448, 281, 44, "b6dceb")
    if not i:
        text(a, "P   R   N   D   S", 448, 647, 46, "a2b3c5")
        d.rounded_rectangle((299, 607, 363, 684), 10, "#d9f8ff")
        text(a, "P", 331, 646, 48, ink)
    else:
        d.rounded_rectangle((273, 583, 623, 742), 17, "#436079")
        d.rounded_rectangle((277, 588, 619, 738), 14, "#0f2336")
        for j, (title, val) in enumerate([("ODO", "48275"), ("TRIP A", "50.0")]):
            text(a, title, 349, 629 + j * 68, 29, "90c9ea")
            text(a, val, 493, 625 + j * 68, 47, "e9faff")
            text(a, "km", 588, 634 + j * 68, 25, "90c9ea")
    m = ["Tacho", "Speed"][i]
    mat(m, rough=0.52, diff=pic(m, a, 96), em="e8f5ff", glow=0.49, ao=0.12)
    disk("Lens", 0, 0, -0.007, 0.081, 0.009, 96)

    # Circular UV chart. The black recess, rings and indicator all have real depth.
    def face(m, r, z):
        angles = np.linspace(0, tau, 145)
        p = np.stack([np.cos(angles), np.sin(angles)], 1)
        add(
            m,
            np.column_stack((p * r, np.full(len(p), z))),
            Z,
            [[0, j, j + 1] for j in range(1, len(p) - 1)],
            p * [0.5, -0.5] + 0.5,
        )

    face(m, 0.0787, -0.002)
    for r, t, z, m in [
        (0.081, 0.004, 0.008, "Iron"),
        (0.079, 0.0015, 0.011, "Steel"),
        (0.0775, 0.00056, 0.003, "Metal"),
        (0.0765, 0.00058, 0.002, "Tint"),
    ]:
        rim(m, 0, 0, z, r, t, 128, 9)
    with pose(r=rx(pi / 2)):
        lathe(
            "Black",
            0,
            0,
            0,
            [(0.083, -0.017), (0.084, 0.007), (0.081, 0.012), (0.078, 0.009), (0.076, -0.002)],
            128,
        )
    needle(0.068, -105 if i == 0 else -130)
    face("Glass", 0.078, 0.0097)


def needle(length, angle):
    s = length / 0.068
    with pose((0, 0, 0.003), rz(rad(-angle)), s):
        p = [(-0.003, -0.014, 0), (0.003, -0.014, 0), (0.0009, length / s, 0), (-0.0009, length / s, 0)]
        add("Needle", p, Z, [[0, 1, 2], [0, 2, 3]])
        box("Needle", 0, 0.029, -0.0007, 0.0016, 0.076, 0.0013, 0.0004)
        box("Iron", 0, -0.011, 0.0005, 0.0069, 0.009, 0.002, 0.0009)
        disk("Iron", 0, 0, 0.0001, 0.0101, 0.0042, 48, b=0.001)
        rim("Steel", 0, 0, 0.0022, 0.0086, 0.00067)
        disk("Rubber", 0, 0, 0.0025, 0.0079, 0.003, 48, b=0.001)


def meter():
    mat("Needle", "ff371a", 0.3, em="ff1806", glow=1.34, both=True)
    mat("Dash", "1c2129", 0.62)
    # A padded brow wraps over the two deep wells.
    box("Dash", 0, 0.003, -0.034, 0.42, 0.186, 0.061, 0.026, step=0.032)
    box("Black", 0, 0.002, -0.01, 0.411, 0.176, 0.012, 0.005)
    for s in [-1, 1]:
        with pose((s * 0.111, 0, 0)):
            instrument(int(s > 0))
        for y in [-0.071, 0.073]:
            screw(s * 0.188, y, -0.003, 0.0029)
        with pose((s * 0.013, 0.07, -0.001), rz(-s * pi / 2)):
            add("Iron", [(-0.005, 0, 0), (0.005, 0, 0), (0, 0.006, 0)], Z, [[0, 1, 2]])
            panel("Iron", 0, -0.002, 0, 0.005, 0.005)
    box("Dash", 0, 0.098, -0.011, 0.396, 0.013, 0.092, 0.006)
    box("Black", 0, 0.092, 0.014, 0.384, 0.006, 0.047, 0.002)
    fuel = Image.new("RGB", (374, 584), "#080d14")
    dr = ImageDraw.Draw(fuel)
    for j in range(9):
        t = rad(-56 + j * 14)
        col = "#ff4322" if j <= 1 else "#e8f9ff"

        def pos(r):
            return (187 + r * sin(t), 268 - r * cos(t))

        dr.line([pos(141 if j % 2 == 0 else 162), pos(178)], col, 11 if j % 2 == 0 else 6)
    text(fuel, "E", 45, 237, 58, "ff4a2b")
    text(fuel, "F", 329, 237, 58)
    text(fuel, "1/2", 187, 49, 37)
    text(fuel, "12°C", 187, 507, 61, "b8dff1")
    dr.line((25, 422, 349, 422), "#37556c", 4)
    box("Iron", 0, 0.008, -0.003, 0.052, 0.093, 0.006, 0.002)
    sticker(fuel, 0, 0.008, 0.0003, 0.049, 0.088, True)
    with node("FuelNeedle", (0, 0.0116, 0)):
        needle(0.022, -54)
    # A dim amber diffusion halo stays with the lamp when it is switched off.
    v, u = np.mgrid[-1:1:96j, -1:1:96j]
    a = np.exp(-4.5 * (u * u + v * v))
    mat(
        "Diffuser",
        diff=pic(
            "Amber falloff", np.uint8(np.dstack([np.full((96, 96, 3), [255, 117, 3]), a * 141])), png=True
        ),
        alpha=0.73,
        unlit=True,
        ao=0,
        cast=False,
    )
    with node("FuelLamp", (0, -0.002, 0.002)):
        panel("Diffuser", 0, 0, -0.0007, 0.036, 0.033)
        fuel_icon("Amber", 0, 0, 0, 0.012)
        add("Amber", [(-0.011, 0, 0), (-0.007, -0.0029, 0), (-0.007, 0.0029, 0)], Z, [[0, 1, 2]])
    for x in [-0.016, 0.016]:
        disk("Black", x, -0.065, 0.002, 0.004, 0.015, 20, b=0.001)
        rim("Iron", x, -0.065, 0.009, 0.0033, 0.00035, 24)
    sticker(label("TRIP", ink, white, 49), -0.016, -0.055, 0.001, 0.014, 0.005)
    sticker(label("ODO", ink, white, 49), 0.016, -0.055, 0.001, 0.014, 0.005)


def heater():
    box("Black", 0, 0, -0.017, 0.3, 0.124, 0.04, 0.011)
    box("Iron", 0, 0, -0.003, 0.294, 0.117, 0.018, 0.008)
    box("Dash", 0, 0, 0.003, 0.289, 0.111, 0.012, 0.005)
    for j in range(3):
        x = (j - 1) * 0.094
        with pose((x, 0.006, 0.01)):
            disk("Rubber", 0, 0, 0.001, 0.045, 0.006, 80, b=0.001)
            rim("Steel", 0, 0, 0.0036, 0.0448, 0.00071, 96)
            if j == 1:
                for k in range(27):
                    with pose((0, 0, 0.0041), rz(rad(130 - 10 * k))):
                        col = "168cff" if k < 11 else "e9edef" if k <= 15 else "ff4121"
                        box(
                            "Enamel",
                            0,
                            0.039,
                            0,
                            0.0054,
                            0.0032 + 0.0039 * abs(k - 13) / 13,
                            0.001,
                            0.00028,
                            c=col,
                        )
            elif j == 0:
                for k, val in enumerate(["OFF", "1", "2", "3", "4"]):
                    a = rad(-107 + 53.5 * k)
                    sticker(
                        label(val, "202128", white, 68),
                        0.039 * sin(a),
                        0.039 * cos(a),
                        0.0045,
                        0.0097 if not k else 0.0066,
                        0.0065 if not k else 0.009,
                        True,
                    )
            else:
                for k in range(5):
                    a = rad(-116 + 58 * k)
                    with pose((0.038 * sin(a), 0.038 * cos(a), 0.0046)):
                        if k == 4:
                            curve(
                                "White",
                                [
                                    (-0.005, 0.004, 0),
                                    (-0.003, -0.003, 0),
                                    (0.003, -0.003, 0),
                                    (0.005, 0.004, 0),
                                    (0, 0.005, 0),
                                    (-0.005, 0.004, 0),
                                ],
                                0.00044,
                                6,
                            )
                            for xx in [-0.002, 0, 0.002]:
                                box("White", xx, 0, 0, 0.00057, 0.005, 0.0006)
                        else:
                            disk("White", 0.002, 0.0036, 0, 0.00143, 0.0007, 14)
                            tube(
                                "White",
                                [
                                    (0.002, 0.0017, 0),
                                    (0.002, -0.002, 0),
                                    (-0.001, -0.002, 0),
                                    (-0.002, -0.005, 0),
                                ],
                                0.00085,
                                7,
                            )
                            for dy in [[0.001], [0.001, -0.003], [-0.003], [-0.003, 0.003]][k]:
                                box("White", -0.003, dy, 0, 0.005, 0.00091, 0.0006)
                                add(
                                    "White",
                                    [(-0.002, dy - 0.0016, 0), (-0.0002, dy, 0), (-0.002, dy + 0.0016, 0)],
                                    Z,
                                    [[0, 1, 2]],
                                )
            rim("Iron", 0, 0, 0.005, 0.033, 0.0018, 80)
            with node(["Fan", "HeatKnob", "Mode"][j], (0, 0, 0.005), rz(rad([0, -89, 54][j]))):
                disk("Rubber", 0, 0, 0.009, 0.03, 0.02, 96, b=0.002)
                for k in range(60):
                    with pose(r=rz(k * tau / 60)):
                        box("Iron", 0, 0.0299, 0.011, 0.00144, 0.00161, 0.013, 0.00044, c=0.51)
                rim("Steel", 0, 0, 0.019, 0.0275, 0.00159, 96)
                disk("Black", 0, 0, 0.019, 0.0267, 0.0051, 80, b=0.0014)
                rim("Iron", 0, 0, 0.022, 0.023, 0.00045, 72)
                box("Bulb", 0, 0.022, 0.022, 0.0029, 0.009, 0.0018, 0.0007)
                disk("Dash", 0, 0, 0.022, 0.0193, 0.004, 64, b=0.0014)
            sticker(label(["A/C", "TEMP", "MODE"][j], "1c2129", white, 63), 0, 0, 0.0293, 0.022, 0.007, True)
            if j == 0:
                box("Signal", 0, -0.008, 0.0295, 0.008, 0.002, 0.001, 0.0004)
    for s in [-1, 1]:
        box("Rubber", s * 0.047, -0.04, 0.011, 0.055, 0.021, 0.012, 0.004)
        sticker(
            label("外気導入" if s < 0 else "内気循環", "23272d", white, 56),
            s * 0.047,
            -0.04,
            0.0173,
            0.032,
            0.008,
            True,
        )
        box("Amber" if s > 0 else "Iron", s * 0.047 - 0.021, -0.04, 0.017, 0.004, 0.004, 0.001)


def paper(name, w, h, im, bg):
    mat(name + "Print", rough=0.82, diff=pic(name, im, 97), ao=0.29)
    u, v = np.meshgrid(np.linspace(-0.5, 0.5, 31), np.linspace(-0.5, 0.5, 41))
    p = np.stack(
        [u * w, v * h, 0.011 * u**2 - 0.008 * v**2 + 0.004 * u * v + 0.00032 * np.sin(v * 11 + u)], -1
    )
    surface(name + "Print", p, np.stack([u + 0.5, 0.5 - v], -1))
    surface("Plastic", p - Z * 0.00017, c=bg, rev=True)


def papers():
    im = Image.new("RGB", (760, 1440), "#fffdf4")
    d = ImageDraw.Draw(im)
    text(im, "救 援 作 業　請 求 書", 380, 123, 64, ink, 678)
    d.line((57, 196, 703, 196), "#192635", 6)
    text(im, "高速道路　／　昼間　　給油作業", 380, 260, 35, ink)
    text(im, "ご請求金額（税込）", 380, 383, 46, ink)
    d.rectangle((44, 442, 716, 648), "#e6eef0")
    text(im, "35,360円", 380, 541, 145, "102338", 636, "Black")
    for j, (s, val) in enumerate(
        [
            ("基本料", "31,410"),
            ("作業料", "1,200"),
            ("燃料代　10 L", "1,750"),
            ("通行料", "1,000"),
            ("合 計", "35,360"),
        ]
    ):
        y = 755 + j * 101
        text(im, s, 203, y, 42, ink)
        text(im, val + " 円", 553, y, 44, ink)
        d.line((60, y + 49, 700, y + 49), "#213e4a", 2 if j < 3 else 5)
    text(im, "非会員料金　　料金は一例です", 380, 1312, 32, ink)
    with node("Bill"):
        paper("Invoice", 0.101, 0.192, im, "fffcf1")
    im = Image.new("RGB", (630, 888), "#a5dafa")
    d = ImageDraw.Draw(im)
    for i in range(31):
        y = 40 + 26 * i
        d.line((25, y, 605, y), "#406eaa", 2)
        if i in (1, 12, 24, 28):
            d.rectangle((26, y, 604, y + 23), "#609ccf")
        for x in range(45, 593, 11):
            if U(0, 1) < 0.43:
                d.rectangle((x, y + 5, x + U(3, 8), y + U(10, 21)), "#4074a5")
    for x in [26, 145, 394, 515, 604]:
        d.line((x, 40, x, 820), "#306692", 3)
    with node("Ticket"):
        paper("Ticket", 0.105, 0.148, im, "a4d6f6")


if __name__ == "__main__":
    init()
    prism()
    with node("Can"):
        can()
    with node("Cone"):
        cone()
    with node("Triangle"):
        triangle()
    with node("Nozzle"):
        nozzle(red)
    with node("Meter"):
        meter()
    with node("Heater"):
        heater()
    papers()
    save_asset("props", 40)
