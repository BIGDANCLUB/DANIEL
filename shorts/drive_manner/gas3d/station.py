"""DM017 self-service fuel stop."""

from base import *


def grades():
    # A laminated face, deep louvres, individual LED bars behind each opening.
    v, u = np.mgrid[-1:1:48j, -1:1:48j]
    led = np.clip((1.09 - u * u - v * v) * 3.7, 0.17, 1)[:, :, None] * [255, 250, 222]
    mat("LED", "ff681b", 0.32, em="ff490d", diff=pic("LED cell", led, png=True), glow=3.5, ao=0)
    mat("Off", "352328", 0.43, ao=0)
    mat("Board", "11151a", 0.55, ao=0.25)
    header = label("セルフ", navy, white, 168, 608)
    with node("PriceTower", (-8.5, 0, -7), ry(pi + 0.55)):
        plane("Contact", 0, -0.003, 0, 4.47, 2.326)
        box("Cement", 0, 0.131, 0, 2.23, 0.278, 0.87, 0.045)
        box("Steel", 0, 0.29, 0, 1.97, 0.06, 0.64, 0.012)
        for s in (-1, 1):
            box("Enamel", s * 0.78, 0.91, 0, 0.31, 1.31, 0.31, 0.035, c=navy)
            box("Steel", s * 0.78, 0.38, 0, 0.44, 0.115, 0.52, 0.012)
            for a in [-0.16, 0.16]:
                for b in [-0.21, 0.21]:
                    cyl("Iron", s * 0.78 + a, 0.455, b, 0.032, 0.055, 6)
        box("Enamel", 0, 3.375, 0, 2.29, 4.25, 0.468, 0.064, c=navy)
        for s in (-1, 1):
            box("Steel", s * 1.151, 3.36, 0, 0.036, 4.06, 0.278, 0.016)
        for a in (0, pi):
            with pose(r=ry(a)):
                sticker(header, 0, 5.067, 0.236, 1.84, 0.578, cut=True)
                box("Enamel", 0, 4.676, 0.242, 2.25, 0.065, 0.024, 0.008, c=gold)
                sticker(
                    label("現金価格　 円 / L（税込）", navy, white, 82, 750),
                    0,
                    1.475,
                    0.238,
                    1.86,
                    0.205,
                    cut=True,
                )
                for j, (t, col) in enumerate(fuels):
                    y = 4.107 - j * 0.998
                    box("Iron", 0, y, 0.247, 2.13, 0.965, 0.055, 0.025)
                    box("Board", 0, y, 0.282, 2.069, 0.907, 0.036, 0.015)
                    box("Enamel", -0.717, y, 0.313, 0.591, 0.871, 0.042, 0.013, c=col)
                    fg = ink if j == 1 else white
                    with pose((-0.717, y + 0.144, 0.34), scale=0.282):
                        fuel_icon("Iron" if j == 1 else "White", 0, 0, 0, 1)
                    sticker(
                        label(t, col, fg, 126),
                        -0.717,
                        y - 0.179,
                        0.338,
                        0.568 if j != 2 else 0.442,
                        0.219 if j != 2 else 0.274,
                        cut=True,
                    )
                    for x in [-1.039, 1.039]:
                        for h in [-0.39, 0.39]:
                            screw(x, y + h, 0.278, 0.015)
                    box("Enamel", 0, y + 0.46, 0.316, 2.14, 0.04, 0.21, 0.01, c="26323a")
        for key, nums in [("Price205", ["205", "216", "184"]), ("Price175", ["175", "186", "154"])]:
            with node(key):
                for a in (0, pi):
                    with pose(r=ry(a)):
                        for j, numsrow in enumerate(nums):
                            for i, d in enumerate(numsrow):
                                with pose((-0.147 + i * 0.46, 4.107 - j * 0.998, 0.306)):
                                    box("Board", 0, 0, -0.003, 0.442, 0.831, 0.01, 0.004)
                                    for k, (x, y, rot) in enumerate(
                                        [
                                            (0, 0.326, 0),
                                            (0.163, 0.163, 1),
                                            (0.163, -0.163, 1),
                                            (0, -0.326, 0),
                                            (-0.163, -0.163, 1),
                                            (-0.163, 0.163, 1),
                                            (0, 0, 0),
                                        ]
                                    ):
                                        active = (
                                            "abcdefg"[k]
                                            in [
                                                "abcdef",
                                                "bc",
                                                "abdeg",
                                                "abcdg",
                                                "bcfg",
                                                "acdfg",
                                                "acdefg",
                                                "abc",
                                                "abcdefg",
                                                "abcdfg",
                                            ][int(d)]
                                        )
                                        with pose(
                                            (x + y * 0.057, y, 0.004), rz(pi / 2 - 0.057 if rot else 0)
                                        ):
                                            p = V(
                                                [
                                                    [-0.155, 0, 0],
                                                    [-0.109, -0.041, 0],
                                                    [0.109, -0.041, 0],
                                                    [0.155, 0, 0],
                                                    [0.109, 0.041, 0],
                                                    [-0.109, 0.041, 0],
                                                ]
                                            )
                                            add(
                                                "LED" if active else "Off",
                                                p,
                                                Z,
                                                [[0, j, j + 1] for j in range(1, 5)],
                                                uv=p[:, :2] / 0.013,
                                            )


def pump_display():
    im = Image.new("RGB", (696, 296), "#19242c")
    dr = ImageDraw.Draw(im)
    for j, (s, val, u) in enumerate([("金　額", "0", "円"), ("給油量", "0.00", "L")]):
        y = 75 + j * 144
        dr.rounded_rectangle((143, y - 59, 583, y + 59), 7, "#aec2ae")
        text(im, s, 73, y, 36, white, 119)
        text(im, u, 631, y, 47)
        for i, n in enumerate(reversed(val)):
            text(im, n, 529 - i * 70, y + (38 if n == "." else 0), 106, "162522", 67)
    return im


def console():
    box("Enamel", 0, 1.312, 0.228, 1.23, 0.798, 0.126, 0.026, c="e8eae7", step=0.18)
    box("Rubber", -0.205, 1.502, 0.297, 0.725, 0.327, 0.047, 0.022)
    sticker(pump_display(), -0.205, 1.503, 0.322, 0.683, 0.286, True)
    box("Enamel", 0.365, 1.356, 0.297, 0.394, 0.633, 0.097, 0.021, c=ink)
    im = Image.new("RGB", (420, 292), "#e4eff0")
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 420, 58), "#103c4c")
    text(im, "お支払い方法", 210, 28, 35)
    text(im, "ご希望の方法をお選びください", 210, 89, 25, ink)
    for j, s in enumerate(["現金", "カード", "電子マネー"]):
        a = 9 + j * 137
        dr.rounded_rectangle((a, 124, a + 126, 236), 10, ["#008587", "#006497", "#4c6292"][j])
        text(im, s, a + 63, 182, 31, white, 110)
    text(im, "係員呼出　　　　　取り消し", 210, 264, 23, navy)
    sticker(im, 0.365, 1.503, 0.347, 0.338, 0.233, True)
    # A shallow glare hood, recessed selector LEDs and a grille above the intercom
    box("Iron", 0.365, 1.643, 0.348, 0.392, 0.023, 0.092, 0.009)
    for j in range(9):
        box("Grate", -0.524 + 0.023 * j, 1.777, 0.324, 0.01, 0.051, 0.006, 0.002)
    for i in range(4):
        disk("Signal" if i == 0 else "Iron", -0.457 + 0.166 * i, 1.182, 0.296, 0.008, 0.007, 14)
    for i in [-1, 1]:
        box("Steel", -0.205 + i * 0.351, 1.501, 0.321, 0.005, 0.254, 0.005)

    for j, (s, bg) in enumerate([("満タン", teal), ("金額指定", navy), ("数量指定", navy), ("取消", red)]):
        x = -0.456 + 0.166 * j
        box("Rubber", x, 1.255, 0.303, 0.156, 0.089, 0.034, 0.009)
        box("Plastic", x, 1.26, 0.324, 0.143, 0.072, 0.025, 0.011, c=bg)
        sticker(label(s, bg, white, 49), x, 1.263, 0.337, 0.119, 0.052)
    for j, (t, col) in enumerate(fuels):
        x = -0.434 + j * 0.224
        sticker(label(t, col, ink if j == 1 else white, 62), x, 1.066, 0.296, 0.209, 0.088)
    for i, (y, s) in enumerate([(1.309, "カード"), (1.195, "紙幣"), (1.084, "レシート")]):
        box("Steel", 0.418, y, 0.352, 0.229, 0.081, 0.038, 0.01)
        box("Black", 0.418, y, 0.374, 0.196, 0.023, 0.025, 0.006)
        panel("Signal", 0.418, y + 0.026, 0.372, 0.142, 0.007)
        sticker(label(s, ink, white, 40), 0.237, y, 0.347, 0.109, 0.039)
    for x in [-0.588, 0.588]:
        for y in [0.961, 1.664]:
            screw(x, y, 0.292, 0.008)
    box("Plastic", 0.439, 0.819, 0.272, 0.263, 0.291, 0.088, 0.022, c=gold)
    disk("Rubber", 0.439, 0.84, 0.32, 0.092, 0.024, b=0.008)
    rim("Steel", 0.439, 0.84, 0.332, 0.082, 0.003)
    sticker(label("静電気除去", gold, ink, 56), 0.439, 0.721, 0.318, 0.251, 0.048)
    sticker(label("タッチ", "28282a", white, 48), 0.439, 0.843, 0.333, 0.12, 0.044)
    im = Image.new("RGB", (415, 272), "#fffefa")
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 415, 68), "#b7211e")
    text(im, "給油前にご確認ください", 207, 34, 35, white)
    for i, s in enumerate(
        ["① エンジンを停止してください", "② 静電気除去シートにタッチ", "③ 油種をお確かめください"]
    ):
        text(im, s, 207, 107 + i * 61, 27, ink, 387)
    sticker(im, 0.365, 0.477, 0.256, 0.357, 0.225)
    disk("Steel", 0.177, 0.806, 0.261, 0.056, 0.027)
    disk("Enamel", 0.177, 0.806, 0.289, 0.046, 0.049, c=red, b=0.008)
    sticker(label("緊急停止", white, red, 38), 0.216, 0.708, 0.256, 0.121, 0.042)
    for j in range(7):
        box("Iron", 0.351, 0.29 + j * 0.009, 0.256, 0.298, 0.004, 0.005)
    box("Grate", -0.222, 0.371, 0.256, 0.538, 0.118, 0.009, 0.004)
    for j in range(12):
        box("Steel", -0.464 + j * 0.044, 0.371, 0.262, 0.014, 0.094, 0.005, 0.002)
    for x in [-0.581, 0.576]:
        for y in [0.298, 0.618]:
            screw(x, y, 0.256, 0.006)


def extinguisher(x, z):
    with pose((x, 0.16, z), ry(-pi / 2)):
        cyl("Rubber", 0, 0.028, 0, 0.111, 0.056, 24)
        lathe(
            "Enamel",
            0,
            0,
            0,
            [
                (0.084, 0.019),
                (0.093, 0.051),
                (0.093, 0.383),
                (0.083, 0.419),
                (0.051, 0.45),
                (0.027, 0.453),
                (0.027, 0.488),
            ],
            32,
            c="ca121f",
        )
        cyl("Steel", 0, 0.484, 0, 0.031, 0.035, 12)
        box("Iron", -0.05, 0.509, 0, 0.201, 0.022, 0.041, 0.006)
        beam("Enamel", (0.043, 0.505, 0), (-0.132, 0.559, 0), 0.02, 0.03, 0.005, c=red)
        curve(
            "Rubber",
            [(0.02, 0.48, 0), (0.115, 0.465, 0), (0.141, 0.403, 0), (0.119, 0.296, 0), (0.108, 0.178, 0)],
            0.012,
        )
        cyl("Iron", 0.108, 0.157, 0, 0.021, 0.112)
        rim("Enamel", 0, 0.537, 0.027, 0.023, 0.005, c=gold)
        sticker(label("消火器", white, red, 64), 0, 0.298, 0.095, 0.133, 0.059)


def island():
    rounded("Cement", 0, 0.08, 0, 1, 0.16, 5.5, 0.475, 1, 0.017, 16)
    rounded("Enamel", 0, 0.107, 0, 1.002, 0.048, 5.502, 0.476, "eba023", 0.002, 16)
    for s in [-1, 1]:
        z = s * 2.414
        curve(
            "Steel",
            [
                (-0.302, 0.16, z),
                (-0.302, 0.485, z),
                (-0.284, 0.578, z),
                (-0.204, 0.622, z),
                (0.204, 0.622, z),
                (0.284, 0.578, z),
                (0.302, 0.485, z),
                (0.302, 0.16, z),
            ],
            0.041,
            16,
        )
        tube("Steel", [(-0.301, 0.386, z), (0.301, 0.386, z)], 0.024, 12)
        for a in [-1, 1]:
            cyl("Steel", a * 0.302, 0.175, z, 0.082, 0.03, 18, b=0.005)
            for i in range(4):
                cyl(
                    "Iron",
                    a * 0.302 + 0.062 * cos(i * pi / 2),
                    0.195,
                    z + 0.062 * sin(i * pi / 2),
                    0.011,
                    0.014,
                    6,
                )
            cyl("Enamel", a * 0.302, 0.446, z, 0.042, 0.091, c=gold)
        z = s * 1.834
        box("Cement", 0, 0.298, z, 0.594, 0.276, 0.594, 0.034)
        box("Steel", 0, 0.456, z, 0.525, 0.057, 0.522, 0.009)
        box("Enamel", 0, 2.616, z, 0.425, 4.302, 0.423, 0.028, c="eff1eb", step=0.3)
        box("Enamel", 0, 0.817, z, 0.44, 0.718, 0.44, 0.021, c=navy)
        for h, col in [(1.188, gold), (1.237, teal), (3.85, teal)]:
            box("Enamel", 0, h, z, 0.443, 0.048, 0.443, 0.01, c=col)
        for bx in [-0.222, 0.222]:
            for bz in [-0.222, 0.222]:
                cyl("Iron", bx, 0.501, z + bz, 0.019, 0.041, 6)
        for a in [-1, 1]:
            box("Zinc", a * 0.211, 2.562, z, 0.007, 0.013, 0.414)
            box("Zinc", 0, 2.562, z + a * 0.211, 0.414, 0.013, 0.007)
        if s < 0:
            box("Steel", 0, 3.73, z + 0.27, 0.131, 0.112, 0.157, 0.014)
            with pose((0, 3.608, z + 0.407), rx(0.623)):
                box("Ivory", 0, 0, 0, 0.193, 0.172, 0.362, 0.027)
                box("Metal", 0, 0.094, 0.047, 0.216, 0.033, 0.384, 0.011)
                disk("Black", 0, 0, 0.185, 0.067, 0.066, 24)
                disk("Tint", 0, 0, 0.221, 0.054, 0.016, 24)
                disk("Signal", 0.066, -0.053, 0.185, 0.008, 0.007, 12)
        box("Metal", 0, 4.486, z, 0.623, 0.24, 0.628, 0.023)
        for a in [0, pi / 2, pi, -pi / 2]:
            with pose((0, 0, z), ry(a)):
                sticker(label("火気厳禁", red, white, 76), 0, 1.82, 0.214, 0.357, 0.108)
                sticker(label("エンジン停止", white, red, 65), 0, 1.706, 0.214, 0.357, 0.084)
        cyl("Metal", 0.248, 2.53, z, 0.042, 4.23)
        for y in [0.65, 2.3, 3.8]:
            cyl("Steel", 0.248, y, z, 0.048, 0.036)
    extinguisher(0, -1.314)
    # Open bucket, squeegee, tap and stand
    with pose((0, 0.16, 1.205)):
        lathe(
            "Plastic",
            0,
            0,
            0,
            [
                (0, 0),
                (0.142, 0),
                (0.179, 0.333),
                (0.187, 0.34),
                (0.185, 0.35),
                (0.17, 0.349),
                (0.135, 0.016),
                (0, 0.016),
            ],
            32,
            c=teal,
        )
        cyl("Tint", 0, 0.255, 0, 0.166, 0.009, 28)
        with pose((-0.042, 0.317, 0), rz(0.334)):
            cyl("Steel", 0, 0.048, 0, 0.014, 0.643)
            box("Rubber", 0, 0.35, 0, 0.031, 0.051, 0.27, 0.008)
            box("Ivory", 0, 0.36, 0, 0.044, 0.037, 0.258, 0.01)
        curve(
            "Steel",
            [
                (0, 0, 0.25),
                (0, 0.615, 0.25),
                (0, 0.698, 0.245),
                (0, 0.719, 0.162),
                (0, 0.69, 0.099),
                (0, 0.638, 0.087),
            ],
            0.018,
            12,
        )
        box("Enamel", 0, 0.581, 0.268, 0.109, 0.024, 0.037, 0.007, c=blue)
    box("Rubber", 0, 0.211, 0, 0.565, 0.102, 1.27, 0.02)
    box("Enamel", 0, 0.627, 0, 0.509, 0.772, 1.217, 0.034, c="deded5", step=0.135)
    box("Enamel", 0, 1.352, 0, 0.471, 0.791, 1.212, 0.039, c=navy)
    box("Enamel", 0, 1.765, 0, 0.646, 0.139, 1.374, 0.034, c=teal)
    box("Enamel", 0, 1.835, 0, 0.631, 0.026, 1.342, 0.009, c=gold)
    for z in [-0.687, 0.687]:
        box("Steel", 0, 1.424, z, 0.169, 2.49, 0.112, 0.019)
    box("Enamel", 0, 2.614, 0, 0.792, 0.328, 1.85, 0.053, c="f3f3ed")
    box("Enamel", 0, 2.788, 0, 0.821, 0.071, 1.88, 0.028, c=navy)
    for a in [-1, 1]:
        with pose(r=ry(a * pi / 2)):
            console()
            box("Enamel", -0.226, 0.88, 0.245, 0.679, 0.052, 0.036, 0.007, c=navy)
            box("Rubber", -0.218, 0.684, 0.262, 0.642, 0.379, 0.055, 0.019)
            sticker(label("給 油 機", navy, white, 97, 420), 0, 2.615, 0.398, 0.802, 0.204)
            box("Bulb", 0, 2.451, 0.29, 0.978, 0.011, 0.113)
            for j, (t, col) in enumerate(fuels):
                x = -0.435 + j * 0.221
                box("Iron", x, 0.72, 0.29, 0.167, 0.249, 0.075, 0.019)
                box("Black", x, 0.757, 0.331, 0.118, 0.138, 0.013, 0.006)
                box("Enamel", x, 0.592, 0.329, 0.135, 0.065, 0.107, 0.016, c=col)
                with pose((x, 0.614, 0.374), rx(-0.095)):
                    nozzle(col)
                # Hoses droop below the handles and rise along the outer edge.
                dx = -0.996 + j * 0.104
                zp = 0.332 + j * 0.057
                hose = smooth_profile(
                    [
                        (x, 0.489, 0.397),
                        (x, 0.336, 0.442),
                        (x - 0.08, 0.255, 0.465 + j * 0.055),
                        (dx + 0.149, 0.267 + j * 0.021, 0.473 + j * 0.067),
                        (dx, 0.45, 0.461 + j * 0.061),
                        (dx - 0.041, 1.08, zp + 0.073),
                        (dx, 2.17, zp),
                        (dx + 0.095, 2.354, 0.289),
                        (dx + 0.134, 2.471, 0.268),
                    ],
                    12,
                )
                tube("Rubber", hose, 0.019, 14)
                tube("Enamel", hose[66:69], 0.021, 14, c=col)
                cyl("Steel", dx + 0.134, 2.433, 0.268, 0.034, 0.075, 16)
                for k in range(4):
                    cyl("Rubber", dx + 0.134, 2.393 + k * 0.011, 0.268, 0.031, 0.007)

            for x in [-0.584, 0.584]:
                for h in [1.085, 1.596]:
                    screw(x, h, 0.293, 0.008)
        with pose((0, 0, a * 0.61), ry(0 if a == 1 else pi)):
            box("Enamel", 0, 1.238, 0.072, 0.439, 0.897, 0.087, 0.02, c=navy)
            sticker(label("セルフ", navy, white, 61), 0, 1.564, 0.118, 0.374, 0.111)
            for i, (t, col) in enumerate(fuels):
                sticker(label(t, col, ink if i == 1 else white, 55), 0, 1.373 - i * 0.19, 0.118, 0.349, 0.135)


def canopy():
    with node("Canopy", (3.5, 0, 0)):
        box("Metal", 0, 4.818, 0, 18, 0.435, 11.8, 0.042, step=1)
        box("Enamel", 0, 5.069, 0, 18.081, 0.706, 11.88, 0.056, c=navy)
        box("Enamel", 0, 4.743, 0, 18.121, 0.093, 11.912, 0.021, c=gold)
        box("Enamel", 0, 5.394, 0, 18.092, 0.102, 11.897, 0.019, c=teal)
        box("Steel", 0, 5.457, 0, 18.123, 0.053, 11.929, 0.016)
        box("Zinc", 0, 5.481, 0, 17.78, 0.041, 11.6)
        for j in range(-29, 30):
            box("Ivory", j * 0.3, 4.599, 0, 0.014, 0.01, 11.57)
            box("Metal", j * 0.3, 5.516, 0, 0.045, 0.057, 11.57)
        for j in range(-2, 3):
            box("Steel", 0, 4.593, j * 2.37, 17.81, 0.017, 0.027)
        for x in [-6.075, -1, 1, 6.075]:
            for z in [-3.56, 0, 3.56]:
                box("Grate", x, 4.58, z, 0.47, 0.06, 1.41, 0.021)
                box("Metal", x, 4.555, z, 0.413, 0.055, 1.375, 0.012)
                for a in [-1, 1]:
                    box("Bulb", x + a * 0.092, 4.523, z, 0.159, 0.023, 1.299, 0.009)
        for j in range(4):
            with pose(r=ry(j * pi / 2)):
                w = 9.04 if j % 2 == 0 else 5.94
                z = 5.941 if j % 2 == 0 else 9.042
                for x in np.arange(-w + 1.5, w - 0.1, 1.5):
                    box("Iron", x, 5.07, z, 0.009, 0.54, 0.003)
                box("Enamel", w - 2.23, 5.067, z, 3.76, 0.533, 0.019, c=navy)
            for x in np.arange(-w + 0.23, w - 0.1, 0.75):
                for y in [4.893, 5.289]:
                    disk("Steel", x, y, z + 0.002, 0.009, 0.008, 8)
                sticker(
                    label("セルフ 給油所", navy, white, 128, 742),
                    w - 2.23,
                    5.067,
                    z + 0.012,
                    2.71,
                    0.423,
                    cut=True,
                )
        for x in [-3.5, 3.5]:
            for z in [-1.835, 1.835]:
                box("Metal", x, 4.586, z, 3.88, 0.048, 0.453, 0.022)
                for a in [-1, 1]:
                    box("Zinc", x + a * 1.788, 4.558, z, 0.09, 0.021, 0.412)
        for i, x in enumerate([-6.1, -0.9, 6.1]):
            for a in [-1, 1]:
                with pose((x, 0, 4.677 * a), ry(pi if a == -1 else 0)):
                    for s in [-1, 1]:
                        cyl("Steel", s * 0.472, 4.44, 0, 0.014, 0.34)
                    box("Enamel", 0, 4.058, 0, 1.402, 0.535, 0.117, 0.032, c=teal)
                    sticker(label(str(i + 1), teal, white, 116), -0.451, 4.053, 0.06, 0.36, 0.439, cut=True)
                    sticker(label("セルフ", teal, white, 73), 0.192, 4.057, 0.06, 0.716, 0.27, cut=True)


def arrow(x, z, a=0):
    with pose((x, 0.005, z), ry(a)):
        sheet("Marking", (0, 0, 0.556), X * 0.207, -Z * 1.405)
        for s in [-1, 1]:
            p = [(0, 0, -1.345), (-0.512 * s, 0, 0.068), (0, 0, -0.144)]
            add("Marking", p, Y, [[0, 1, 2] if s == 1 else [0, 2, 1]])


def ground():
    photo("Asphalt", "clean_asphalt", 6.6, "dadde0", 0.55, 1024)
    mat(
        "Marking",
        rough=0.81,
        diff=pic(
            "stripe", original("concrete_floor_01", size=512).mean(2)[:, :, None] * 0.52 + [167, 166, 161]
        ),
        tile=1.5,
        ao=0.1,
    )
    gen = np.random.default_rng(17)
    size = 2048
    a = original("concrete_floor_01", size=1024).mean(2)
    field = (
        np.tile((a - a.mean()) * 0.23, (2, 2)).astype("f")
        + noise(gen, size, size, 105) * 4.9
        + noise(gen, size, size, 5) * 2.2
    )
    y, x = np.ogrid[-1:1:2048j, -1:1:2048j]
    x = 3.5 + x * 10.5
    y = y * 8.25
    for tx in [-2.6, 2.6, 9.6]:
        for s in [-1, 1]:
            field -= np.exp(-(((x - tx - s * 0.81 - 0.04 * np.sin(y * 2)) / 0.26) ** 2)) * (
                12 + noise(gen, size, size, 28, 185) * 7
            )
        fieldmask = np.zeros_like(field)
        for j in range(43):
            r = U(0.021, 0.238)
            xx = U(-0.61, 0.61) + tx
            yy = U(-2.61, 0.2)
            cv2.ellipse(
                fieldmask,
                (int((xx + 7) * size / 21), int((yy + 8.25) * size / 16.5)),
                (int(r * 102), int(r * 62)),
                U(0, 180),
                0,
                360,
                U(6, 34),
                -1,
            )
        field -= cv2.GaussianBlur(fieldmask, (13, 13), 3)
    for a in [0, 7]:
        field -= np.exp(-(((x - a) / 0.91) ** 2) - (y / 3.1) ** 6) * 41
    field -= 12 * np.exp(-(((x - 3.5) / 8.7) ** 6) - (y / 5.5) ** 6)
    field += noise(gen, size, size, 1) * 6
    mat(
        "Apron",
        rough=0.81,
        diff=pic("Broom concrete", field[:, :, None] + [174, 171, 164], 93),
        nor=pic("Pores", original("concrete_floor_01", "nor_gl")),
        strength=0.41,
        second=False,
        ao=0.18,
    )
    with node("Forecourt"):
        box("Cement", 3.5, -0.007, 0, 21, 0.0115, 16.5)
        for x in [0, 7]:
            plane("Contact", x, 0.002, 0, 2.04, 8.411)

        sheet("Asphalt", (3.5, -0.008, 0), X * 390, -Z * 390, (160, 160))
        sheet("Apron", (3.5, 0, 0), X * 21, -Z * 16.5, (168, 132), fit=True)
        for x in np.arange(-7, 14.01, 3.5):
            box("Grate", x, 0.0001, 0, 0.016, 0.002, 16.5, c=0.67)
        for z in np.arange(-8.25, 8.3, 2.75):
            box("Grate", 3.5, 0.0003, z, 21, 0.002, 0.013, c=0.79)
        for x in [-2.6, 2.6, 9.6]:
            for s in [-1, 1]:
                arrow(x, s * 5.47)
                sheet("Marking", (x + s * 1.574, 0.003, 0), X * 0.105, -Z * 6.22)
                for a in [-1, 1]:
                    sheet("Marking", (x + s * 1.306, 0.003, a * 3.063), X * 0.429, -Z * 0.098)
        for z in [-8.16, 8.16]:
            box("Iron", 3.5, 0.0005, z, 21, 0.005, 0.172)
            for a in [-0.08, 0, 0.08]:
                box("Steel", 3.5, 0.002, z + a, 21, 0.006, 0.008)
            for j in range(525):
                box("Zinc", -6.98 + j * 0.04, 0.003, z, 0.011, 0.007, 0.159)
        for j, (_, col) in enumerate(fuels):
            with pose((-5.738 + 1.197 * j, 0, 7.147)):
                cover(0, 0)
                torus("Enamel", 0, 0.016, 0, 0.283, 0.018, 48, 7, c=col)
        for x, z in [(-4.91, -3.628), (11.91, 3.302)]:
            cover(x, z)


def service():
    for i, m in enumerate(["Vending", "Cash"] + ["Drink" + str(i) for i in range(7)]):
        mat(m, ["f8ecd8", "386049", "9a7656", "ff9a60", "eec774", "83b652", "7db9d9", "d0d5ed", "dbd77a"][i])
    with node("ServiceRoom", (14.55, 0, 0), ry(-pi / 2)):
        box("Cement", 0, 0.087, -1.869, 12.73, 0.18, 7.49, 0.053, step=0.52)
        box("Plaster", 0, 1.854, -5.37, 12, 3.4, 0.24, step=0.64)
        for a in [-1, 1]:
            box("Plaster", a * 5.89, 1.85, -2.69, 0.222, 3.39, 5.38, step=0.61)
            for z in [-0.051, -5.3]:
                box("Metal", a * 5.854, 1.872, z, 0.356, 3.42, 0.38, 0.023)
        box("Metal", 0, 3.497, -2.148, 12.62, 0.274, 7, 0.021)
        box("Enamel", 0, 3.791, -2.148, 12.67, 0.542, 7.042, 0.035, c=navy)
        box("Enamel", 0, 3.521, -2.148, 12.69, 0.08, 7.06, 0.018, c=gold)
        box("Steel", 0, 4.068, -2.148, 12.71, 0.057, 7.078, 0.017)
        sticker(label("サービスルーム", navy, white, 103), 0.1, 3.805, 1.376, 2.745, 0.36, cut=True)
        for x in [-4, -2, 0, 2, 4]:
            for z in [-4, -1.99, 0.84]:
                box("Metal", x, 3.327, z, 1.343, 0.084, 0.362, 0.023)
                box("Bulb", x, 3.276, z, 1.272, 0.037, 0.298)
        for x in np.linspace(-5.76, 5.76, 9):
            box("Steel", x, 1.766, 0.024, 0.083, 3.18, 0.11, 0.008)
        for y in [0.27, 2.731, 3.302]:
            box("Steel", 0, y, 0.024, 11.609, 0.148, 0.11, 0.006)
        for j in range(8):
            x = (j - 3.5) * 1.44
            panel("Glass", x, 1.82, 0.023, 1.416, 3.01)
            for y in [1.201, 1.233]:
                box("Enamel", x, y, 0.055, 1.382, 0.016, 0.012, c=teal)
            if j in [3, 4]:
                box("Steel", x, 0.364, 0.027, 1.389, 0.086, 0.116)
                box("Steel", x * 0.108, 1.459, 0.104, 0.029, 0.492, 0.041, 0.009)
                sticker(label("自動", teal, white, 44), x, 1.217, 0.067, 0.22, 0.086)
        for x in [-5.67, -3.83, -1.82, 1.82, 3.83, 5.67]:
            cyl("Steel", x, 0.501, 1.671, 0.059, 0.642, 16, b=0.01)
            cyl("Enamel", x, 0.751, 1.671, 0.061, 0.082, 16, c=gold)
            cyl("Grate", x, 0.193, 1.671, 0.106, 0.035, 16)
        box("Rubber", 0, 0.19, 0.503, 2.94, 0.032, 0.936, 0.013)
        for x in np.arange(-1.42, 1.44, 0.052):
            box("Iron", x, 0.206, 0.503, 0.022, 0.006, 0.887)
        # Timber slats, return counter, register, pin pad, two product gondolas
        box("OakDark", 1.55, 0.695, -2.526, 3.615, 1.053, 0.735, step=0.21)
        for x in np.arange(-0.18, 3.34, 0.1):
            box("Paint", x, 0.71, -2.151, 0.044, 0.93, 0.044, c="b58f69")
        box("Ivory", 1.55, 1.239, -2.51, 3.823, 0.079, 0.912, 0.019)
        for x in [1.003, 2.573]:
            box("Black", x, 1.305, -2.6, 0.358, 0.06, 0.295, 0.015)
            cyl("Iron", x, 1.427, -2.6, 0.048, 0.263)
            box("Iron", x, 1.604, -2.595, 0.551, 0.358, 0.054, 0.023)
            box("Black", x - 0.255, 1.346, -2.247, 0.141, 0.136, 0.21, 0.014)
            panel("Tint", x - 0.255, 1.358, -2.14, 0.111, 0.095)
        for x in [-4.96, -3.441, 3.78, 2.261, 0.742]:
            z = -4.663 if x > 0 else -2.63
            box("Ivory", x, 1.252, z - 0.265, 1.49, 2.15, 0.067)
            for s in [-1, 1]:
                box("Zinc", x + s * 0.719, 1.222, z, 0.047, 2.062, 0.521)
            for j in range(5):
                y = 0.416 + j * 0.371
                box("Metal", x, y, z, 1.477, 0.053, 0.526)
                for k in range(8):
                    col = ["286a80", "d2a055", "b4402a", "e1cfad", "354b5f", "489389"][
                        (j + k // 4 + int(x)) % 6
                    ]
                    px = x + (k - 3.5) * 0.164
                    box("Paint", px, y + 0.163, z + 0.044, 0.139, 0.269, 0.273, c=col)
                    panel("White", px, y + 0.18, z + 0.182, 0.112, 0.081)
                    panel("Paint", px, y + 0.216, z + 0.184, 0.092, 0.026, c=navy)
        vending(4.376, -1.533)
        for i, x in enumerate([-4.842, -2.169, 3.256]):
            bg = [teal, "3061a5", "cf5128"][i]
            im = Image.new("RGB", (239, 376), "#" + bg)
            d = ImageDraw.Draw(im)
            text(im, ["タイヤ点検", "安全運転", "ひとやすみ"][i], 120, 54, 37, white, 223)
            d.ellipse((37, 107, 212, 282), "#ffda80")
            d.polygon(
                [(0, 207), (61, 152), (118, 211), (196, 187), (239, 231), (239, 376), (0, 376)], "#123947"
            )
            d.polygon([(0, 376), (180, 220), (217, 220), (127, 376)], "#d2dfe3")
            text(im, ["空気圧チェック", "早めの休憩を", "温かいコーヒー"][i], 120, 326, 23, white, 221)
            sticker(im, x, 1.843, 0.059, 0.767, 1.218)
        for i in range(3):
            x = -5.366 + i * 0.529
            box("Steel", x, 0.593, 0.603, 0.5, 0.838, 0.524, 0.034)
            box("Enamel", x, 1.061, 0.603, 0.507, 0.203, 0.534, 0.036, c=navy)
            box("Black", x, 1.064, 0.872, 0.328, 0.102, 0.028, 0.014)
            sticker(
                label(["缶・びん", "ペットボトル", "燃えるごみ"][i], white, navy, 54),
                x,
                0.818,
                0.87,
                0.408,
                0.126,
            )
        with pose((5.48, 0.176, 1.074)):
            box("Enamel", 0, 0.632, 0, 0.53, 1.264, 0.415, 0.043, c=teal)
            box("Steel", 0, 0.051, 0, 0.588, 0.113, 0.465, 0.02)
            disk("Iron", 0, 0.956, 0.21, 0.188, 0.061, 36)
            disk("White", 0, 0.956, 0.24, 0.169, 0.017, 36)
            for t in np.linspace(-2.27, 2.27, 33):
                with pose((0, 0.956, 0.251), rz(t)):
                    panel("Iron", 0, 0.146, 0, 0.005, 0.022)
            beam("Enamel", (0, 0.956, 0.255), (0.081, 1.037, 0.255), 0.013, c=red)
            sticker(label("空気入れ", navy, white, 62), 0, 0.581, 0.211, 0.441, 0.184)
            pts = [(0.277, 0.802, 0.036)] + [
                (0.393 + 0.19 * cos(t), 0.653 + 0.341 * sin(t), 0.021 + 0.007 * t)
                for t in np.linspace(pi, pi * 9, 173)
            ]
            tube("Rubber", pts, 0.014, 9)
            box("Steel", 0.355, 0.978, 0, 0.271, 0.042, 0.449)


def parked():
    # Reuse our lower detail fleet, packing the fixed trim materials into vertex colours.
    import fleet
    from unittest.mock import patch

    for typ, col, key in [
        ("sedan", "dadde0", "FarSedan"),
        ("compact", "a32221", "FarHatch"),
        ("wagon", "233c54", "FarWagon"),
    ]:
        stage = S.__dict__.copy()
        S.reset()
        with patch.object(fleet, "save", lambda *a: None):
            fleet.car(typ, True)
        raw = S.objects
        meta = S.materials
        S.__dict__.update(stage)
        for (_, m), chunks in raw.items():
            tint = rgb(col) if m == "Paint" else V(meta[m]["pbrMetallicRoughness"]["baseColorFactor"][:3])
            dst = (
                "Tint"
                if m == "Window"
                else "Enamel" if m in ("Paint", "Chrome", "Indicator", "Stop") else "Plastic"
            )
            for p, n, f, u, c, u2 in chunks:
                S.objects[key, dst].append((p, n, f, u, c * tint, u2))
        S.parents[key] = "World"
        S.pivots[key] = V([0, 0, 0])
        with node(key):
            plane("Contact", 0, 0.003, 0, 3.67, 6.78)


def surroundings():
    branch_atlas()
    parked()
    from details import hills, roof_kit

    hills()
    roof_kit()
    for j in range(4):
        with node("Tree" + str(j)):
            tree(0, 0, 0, 6.7, j + 345, 1.2, j > 1)
    with node("Bed"):
        box("Cement", 0, 0.104, 0, 5, 0.223, 2.33, 0.053)
        box("Paint", 0, 0.218, 0, 4.778, 0.021, 2.144, c="5d582e")
        hedge(0, 0.226, 0, 4.44, 1.738, 0.843, 70)
        hedge(0, 0.235, 0, 4.47, 1.797, 0.562, 110)
        plane("Contact", 0, 0.232, 0, 5.12, 2.396)
    with node("Lamp"):
        cyl("Cement", 0, 0.309, 0, 0.252, 0.66, 12)
        cyl("Zinc", 0, 4.355, 0, 0.102, 8.321, 12)
        box("Iron", 0, 8.54, 0, 2.961, 0.137, 0.333, 0.037)
        for s in [-1, 1]:
            box("Bulb", s * 1.01, 8.449, 0, 0.859, 0.061, 0.298)
            beam("Steel", (0, 7.84, 0), (s * 0.867, 8.518, 0), 0.067)
    for j in range(124):
        t = j * tau / 124
        r = U(60, 73)
        place("Tree" + str(2 + j % 2), r * cos(t), 0, r * sin(t), t * 9, U(1, 1.85))
    for x, z, a, count in [
        (-11.87, 2.71, pi / 2, 4),
        (24, 1, pi / 2, 5),
        (4, 31, 0, 7),
        (6, -32, 0, 7),
        (-33, -5, pi / 2, 6),
    ]:
        for j in range(count):
            p = V([x, 0, z]) + ry(a) @ X * ((j - (count - 1) / 2) * 5)
            place("Bed", *p, a)
            yaw, scale = U(-3, 3), U(0.764, 1.324)
            # Leave the sight line to both price panels clear.
            if x == -11.87 and j == 3:
                p[2] += 1.13
                scale *= 0.79
            place("Tree" + str(j % 2), p[0], 0.223, p[2], yaw, scale)
    for x in [-20, 19, -31, 30]:
        for z in [-17, 14]:
            place("Lamp", x, 0, z)
    with node("FarParking"):
        for i, (start, z) in enumerate([(-27, 20), (-27, 26), (-25, -24), (19, 20), (-46, -33)]):
            for j in range(14):
                x = start + j * 2.81
                sheet("Marking", (x, -0.004, z), X * 0.117, -Z * 5.412, c=0.87)
                if j == 13:
                    continue
                for s in [-1, 1]:
                    box(
                        "Cement",
                        x + 1.405 + s * 0.743,
                        0.071,
                        z + (1 if i % 2 else -1) * 2.13,
                        0.536,
                        0.159,
                        0.193,
                    )
                if U(0, 1) < 0.61:
                    place(
                        ["FarSedan", "FarWagon", "FarHatch"][int(U(0, 2.999))],
                        x + 1.405,
                        -0.008,
                        z,
                        (i % 2) * pi + U(-0.023, 0.023),
                    )
        for x, z, a in [
            (-5, -12, -pi / 2),
            (3, -14, -pi / 2),
            (14, -14, 0),
            (-17, 0, 0),
            (1, 14, pi / 2),
            (11, 14, pi / 2),
        ]:
            arrow(x, z, a)
        for x, z, a in [(1, 39, pi), (-43, 6, pi / 2), (41, -5, -pi / 2)]:
            with pose((x, 0, z), ry(a)):
                box("Plaster", 0, 2.933, 0, 30, 5.889, 10)
                box("Metal", 0, 5.352, 0.557, 31, 0.854, 11.721)
                box("Paint", 0, 5.129, 0.605, 31.136, 0.224, 11.698, c="98683e")
                box("Grate", 0, 4.211, 5.623, 30, 0.293, 2.125)
                for j in range(-5, 6):
                    box("Tint", j * 2.644, 2.197, 5.025, 2.579, 3.528, 0.11)
                    box("Steel", j * 2.644, 2.193, 5.098, 0.062, 3.531, 0.055)
                    box("Paint", j * 2.644 + 1.311, 2.191, 6.34, 0.193, 4.42, 0.21, c="7b5342")
                    box("Steel", j * 2.644, 3.26, 5.096, 2.602, 0.08, 0.053)
                sticker(label("休 憩 所", navy, white, 76), 0, 5.472, 6.423, 3.46, 0.518)
        for x, z, a in [(15, -18, pi / 2), (-16, 13, pi), (-22, -19, 0)]:
            with pose((x, 0, z), ry(a)):
                for s in [-1, 1]:
                    cyl("Zinc", s * 0.993, 1.768, 0, 0.063, 3.546)
                box("Metal", 0, 3.439, 0, 3.538, 1.221, 0.124, 0.036)
                sticker(label("本 線   →", "007349", white, 117), 0, 3.44, 0.064, 3.441, 1.124)


if __name__ == "__main__":
    init()
    shadow_material()
    grades()
    ground()
    canopy()
    with node("Pump"):
        island()
    place("Pump", 0, 0, 0)
    place("Pump", 7, 0, 0)
    service()
    surroundings()
    save_asset("station", int(os.getenv("SAMPLES", "24")))
