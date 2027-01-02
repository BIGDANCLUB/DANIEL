"""Small props, local origins at the base or the phone centre. +Y up."""

from build import *


def coffee():
    with node("Coffee"):
        lathe(
            "Paper",
            0,
            0,
            0,
            [
                (0, 0),
                (0.032, 0),
                (0.033, 0.002),
                (0.044, 0.112),
                (0.042, 0.113),
                (0.031, 0.009),
                (0, 0.009),
            ],
            60,
            "fff9ed",
        )
        torus("Paper", 0, 0.112, 0, 0.044, 0.0023, 60, 10, "fff8ec")
        lathe(
            "Paper",
            0,
            0,
            0,
            [(0.0345, 0.025), (0.0364, 0.026), (0.042, 0.084), (0.041, 0.085)],
            64,
            "ae7846",
        )
        for y, r in [(0.031, 0.0368), (0.079, 0.0416)]:
            torus("Paper", 0, y, 0, r, 0.00064, 64, 5, "724126")
        for j in range(4):
            with pose(r=ry(j * pi / 2)):
                with pose((0, 0.055, 0.0396), rz(-0.56) @ rx(-0.09)):
                    ell("Enamel", 0, 0, 0, 0.0078, 0.0126, 0.0016, 24, 12, "512d19")
                    tube(
                        "Paper",
                        [(0.00113 * sin(305 * y), y, 0.00155) for y in np.linspace(-0.011, 0.011, 20)],
                        0.00055,
                        6,
                        "ebc190",
                    )
        mat("Brew", "331809", 0.16)
        cyl("Brew", 0, 0.103, 0, 0.0419, 0.005, 64)
        torus("Enamel", 0, 0.1054, 0, 0.041, 0.001, 64, 8, "a3602e")
        r = Random(90)
        for i in range(146):
            a = r.uniform(0, tau)
            rad = r.uniform(0.036, 0.0413) if i < 120 else r.uniform(0.016, 0.039)
            size = r.uniform(0.0003, 0.0014)
            ell(
                "Enamel",
                rad * sin(a),
                0.10542,
                rad * cos(a),
                size,
                size * 0.54,
                size,
                8,
                4,
                r.choice(["a7713d", "c58a4b", "80481e"]),
            )


def cones():
    # Five independent wire supports and flared paper holders left after dessert.
    with node("EmptyCones"):
        for i in range(5):
            with pose(((i - 2) * 0.098, 0, 0.005 * cos(i * 4)), ry(0.16 * sin(i * 6.6))):
                torus("Nickel", 0, 0.003, 0, 0.039, 0.003, 40, 8)
                torus("Nickel", 0, 0.083, 0, 0.032, 0.0027, 40, 8)
                for a in [-0.026, 0.026]:
                    tube(
                        "Nickel",
                        [(a, 0.003, -0.03), (a, 0.012, -0.031), (a, 0.078, -0.022), (a, 0.083, -0.019)],
                        0.0026,
                    )
                lathe(
                    "Paper",
                    0,
                    0,
                    0,
                    [
                        (0, 0.016),
                        (0.01, 0.016),
                        (0.037, 0.109),
                        (0.038, 0.113),
                        (0.037, 0.114),
                        (0.036, 0.11),
                        (0.009, 0.019),
                        (0, 0.019),
                    ],
                    44,
                    "fff5e5",
                )
                torus("Paper", 0, 0.113, 0, 0.0376, 0.0013, 44, 8, "fff8eb")
                hue = ["e76c42", "ed9537", "dd6349", "208e87", "ee8e31"][i]
                lathe("Paper", 0, 0, 0, [(0.031, 0.086), (0.0362, 0.104)], 44, hue)
                for j in range(12):
                    with pose(r=ry(j * tau / 12)):
                        disc("Paper", 0, 0.095, 0.03361, 0.003, 0.00058, "fff8df", 10)
                for a in [2.2, i * 0.8]:
                    with pose(r=ry(a)):
                        ell("Enamel", 0, 0.112, 0.037, 0.0031, 0.002, 0.0023, c="fffbe5")


def blanket():
    # Along X, head towards -X. Loft over shoulders, knees, ankles and feet.
    with node("Blanket"):
        x, v = np.meshgrid(np.linspace(-0.85, 0.85, 143), np.linspace(-1, 1, 85))

        def bell(x, a, r):
            return np.exp(-(((x - a) / r) ** 2))

        r = abs(v)
        y = np.interp(
            x,
            [-0.85, -0.74, -0.49, -0.18, 0.11, 0.38, 0.62, 0.73, 0.85],
            [0.28, 0.36, 0.338, 0.31, 0.29, 0.26, 0.156, 0.234, 0.006],
        )
        y += 0.035 * bell(x, 0.175, 0.37) * np.cos(7 * v + pi)
        folds = (
            0.013 * np.sin(29 * x + 6 * v + np.sin(v * 11))
            + 0.009 * np.cos(68 * x - 5 * v + np.sin(9 * x))
            + 0.016 * np.sin(31 * v + 4 * x)
        )
        y = np.maximum(0.004, y * (1 - r**3.53) + folds * (1 - r**8))
        u = x + 0.012 * np.sin(7 * v + 3 * x)
        z = v * (0.376 + 0.008 * np.cos(26 * x) + 0.009 * np.sin(5 * x))
        p = np.stack([u, y, z], 2)
        weave = Image.new("RGB", (256, 256), "#bf6643")
        d = ImageDraw.Draw(weave)
        for i in [5, 53]:
            d.rectangle((0, i, 255, i + 14), "#a35139")
            d.rectangle((i, 0, i + 14, 255), "#98422f")
        for i in [27, 34, 39, 221]:
            d.line((0, i, 255, i), "#efba7b", 3)
            d.line((i, 0, i, 255), "#ffd79d", 3)
        ink("Wool", weave, rough=0.95, both=True)
        surface("Wool", p, np.stack([x * 4.1, v * 2], 2), rev=True)
        for edge in [p[:, 0], p[:, -1], p[0], p[-1]]:
            tube("Cotton", edge, 0.005, 6, "ffd9a6")
        surface("Cotton", p[:, :10] + Y * 0.006, c="ffd795", rev=True)
        tube("Cotton", p[:, 9] + Y * 0.007, 0.009, 8, "f7be88")
        edge = p[:, -1]
        surface("Cotton", np.stack([edge, edge * [1, 0, 1]]), c="a44b2d")


def phone():
    with node("Phone"):
        box("Graphite", 0, 0, 0, 0.076, 0.154, 0.0098, 0.0048)
        box("Nickel", 0, 0, 0, 0.0762, 0.153, 0.005, 0.002)
        box("Rubber", 0, 0, 0.003, 0.0758, 0.153, 0.005, 0.002)
        im = Image.new("RGB", (384, 792), "#122f46")
        d = ImageDraw.Draw(im)
        for j, c in enumerate(["#18506b", "#328892", "#dea550", "#ffe6a3"]):
            d.ellipse((-350 + j * 120, 347 + j * 45, 770, 1490), c)
        d.text((192, 181), "12:00", "white", font(118, "Light"), anchor="mm")
        d.text((192, 314), "土 曜 日", "white", font(38), anchor="mm")
        d.rounded_rectangle((130, 758, 254, 766), 4, "white")
        ink("Display", im, rough=0.19, em="ffffff", glow=0.56)
        panel("Display", 0, 0, 0.00565, 0.07, 0.146)
        box("Graphite", 0, 0.068, 0.006, 0.019, 0.004, 0.001, 0.0004)
        for y in [0.042, 0.017]:
            box("Graphite", 0.038, y, 0, 0.002, 0.016, 0.003, 0.001)
        for y in [0.057, 0.032]:
            disc("Graphite", 0.021, y, -0.005, 0.011, 0.004)
            disc("Enamel", 0.021, y, -0.007, 0.008, 0.001, "14233d")
            ring("Nickel", 0.021, y, -0.007, 0.009, 0.001)


if __name__ == "__main__":
    start()
    coffee()
    cones()
    blanket()
    phone()
    scene("props")
