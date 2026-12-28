"""DM017. Road shoulder edge toward -Z. Flat grass at origin."""

from base import *


def rail():
    rng = np.random.default_rng(17)
    zinc = noise(rng, 768, 256, 9, 4) * 5 + noise(rng, 768, 256, 1) * 7 + noise(rng, 768, 256, 104, 11) * 8
    mat(
        "Galvanized",
        rough=0.43,
        metal=0.47,
        tile=2.1,
        both=True,
        diff=pic("Spangle", zinc[:, :, None] + [186, 187, 183]),
    )
    with node("Guardrail", (0, 0, -1.8)):
        box("Cement", 0, 0.042, 0, 12.05, 0.126, 0.381, 0.011, step=0.61)
        prof = [
            (0.386, 0.017),
            (0.392, 0.049),
            (0.414, 0.031),
            (0.454, -0.061),
            (0.469, -0.073),
            (0.489, -0.068),
            (0.554, 0.008),
            (0.567, 0.012),
            (0.583, 0.008),
            (0.646, -0.067),
            (0.665, -0.073),
            (0.684, -0.065),
            (0.72, 0.035),
            (0.742, 0.061),
            (0.751, 0.019),
        ]
        for x in [-6, -2, 2]:
            surface(
                "Galvanized", [[(t, y, z) for y, z in prof] for t in np.linspace(x, x + 3.998, 21)], c=0.96
            )
            for dx in [0.041, 0.143]:
                for h, z in [(0.436, -0.034), (0.511, -0.045), (0.623, -0.042), (0.698, -0.033)]:
                    disk("Steel", x + dx, h, z, 0.017, 0.018, 12)
                    disk("Zinc", x + dx, h, z - 0.012, 0.012, 0.015, 6)
        for j, x in enumerate(np.arange(-5.75, 6, 2)):
            cyl("Zinc", x, 0.451, 0.139, 0.069, 0.784, 20, b=0.006)
            cyl("Galvanized", x, 0.844, 0.139, 0.071, 0.018, 20, b=0.004)
            box("Zinc", x, 0.583, 0.046, 0.129, 0.263, 0.092, 0.009)
            disk("Grate", x, 0.569, 0.089, 0.018, 0.297, 6)
            disk("Steel", x, 0.569, 0.002, 0.027, 0.019, 12)
            if j % 2 == 0:
                cyl("Steel", x, 0.922, 0.14, 0.021, 0.174)
                with pose((x, 0.997, 0.139), ry(-pi / 2)):
                    disk("Rail", 0, 0, 0, 0.102, 0.061, 28, b=0.008)
                    for s in [-1, 1]:
                        disk("Enamel", 0, 0, s * 0.032, 0.082, 0.009, 24, c=gold if s > 0 else white)


def phone():
    with node("EmergencyPhone", (-3.935, 0, -0.769), ry(pi - 0.27)):
        box("Cement", 0, 0.072, 0, 0.878, 0.164, 0.86, 0.029)
        box("Steel", 0, 0.172, 0, 0.41, 0.062, 0.423, 0.008)
        for s in [-1, 1]:
            for a in [-1, 1]:
                cyl("Iron", s * 0.164, 0.217, a * 0.169, 0.022, 0.043, 6)
        cyl("Galvanized", 0, 1.125, -0.058, 0.102, 2.022, 24)
        box("Enamel", 0, 1.476, 0, 0.562, 1.188, 0.412, 0.046, c="eeeee2")
        box("Enamel", 0, 1.47, 0.196, 0.517, 1.073, 0.11, 0.038, c=green)
        box("Rubber", 0, 1.436, 0.251, 0.438, 0.79, 0.021, 0.011)
        box("Enamel", 0, 1.445, 0.267, 0.404, 0.743, 0.027, 0.016, c="f2ebd6")
        sticker(label("非常電話", green, white, 116), 0, 1.921, 0.254, 0.463, 0.129)
        sticker(label("受話器をお取りください", white, green, 62), 0, 1.737, 0.283, 0.365, 0.069)
        for x in [-0.188, 0.188]:
            for y in [1.125, 1.777]:
                screw(x, y, 0.281, 0.0075)
        box("Grate", -0.071, 1.425, 0.297, 0.114, 0.409, 0.052, 0.017)
        curve(
            "Plastic",
            [(-0.071, 1.235, 0.331), (-0.074, 1.298, 0.372), (-0.074, 1.516, 0.372), (-0.071, 1.603, 0.327)],
            0.033,
            14,
            "124832",
        )
        for y in [1.254, 1.587]:
            box("Enamel", -0.071, y, 0.367, 0.107, 0.102, 0.107, 0.042, c=green)
        curve(
            "Rubber",
            [
                (-0.071, 1.224, 0.362),
                (-0.065, 1.062, 0.35),
                (0.026, 1.016, 0.328),
                (0.108, 1.081, 0.328),
                (0.108, 1.219, 0.291),
            ],
            0.01,
        )
        for k in range(10):
            box("Iron", 0.103, 1.482 + k * 0.013, 0.282, 0.107, 0.005, 0.005)
        for col, y in [(green, 1.397), (red, 1.323)]:
            disk("Steel", 0.099, y, 0.287, 0.028, 0.014)
            disk("Plastic", 0.099, y, 0.299, 0.021, 0.014, c=col)
        box("Enamel", 0, 2.087, 0.053, 0.676, 0.103, 0.686, 0.037, c=green)
        for s in [-1, 1]:
            box("Enamel", s * 0.284, 1.535, 0.225, 0.022, 1.046, 0.282, 0.011, c="f5f4ee")
            with pose((s * 0.288, 1.537, 0), ry(pi / 2 * s)):
                for k, t in enumerate("非常電話"):
                    sticker(label(t, white, green, 80), 0, 0.322 - k * 0.212, 0.006, 0.199, 0.215)
        cyl("Iron", 0, 2.171, 0, 0.115, 0.077)
        cyl("Amber", 0, 2.291, 0, 0.092, 0.177, 32, b=0.028)
        box("Steel", 0, 2.197, -0.196, 0.045, 0.199, 0.324, 0.006)
        with pose((0, 2.616, -0.196), ry(pi / 2)):
            box("Rail", 0, 0, 0, 0.692, 0.714, 0.054, 0.025)
            im = Image.new("RGB", (313, 319), "#017442")
            d = ImageDraw.Draw(im)
            d.arc((68, 12, 391, 314), 122, 226, "white", 47)
            for x, y in [(128, 56), (148, 274)]:
                d.ellipse((x - 36, y - 33, x + 36, y + 33), "white")
            for s in [-1, 1]:
                with pose(r=ry(pi if s < 0 else 0)):
                    sticker(im, 0, 0, 0.028, 0.644, 0.661)
    with node("KilometrePost", (3.956, 0, -0.923), ry(pi)):
        for s in [-1, 1]:
            disk("Steel", s * 0.377, 1.168, 0.035, 0.013, 0.009, 6)
        cyl("Zinc", 0, 0.636, -0.086, 0.039, 1.276)
        box("Rail", 0, 1.178, 0, 0.881, 0.484, 0.068, 0.022)
        sticker(label(" 62.4 ", green, white, 128), 0, 1.18, 0.037, 0.846, 0.449)
        for y in [1.046, 1.302]:
            box("Steel", 0, y, -0.059, 0.749, 0.039, 0.055)


def terrain():
    rng = np.random.default_rng(1708)
    n = 1024
    field = noise(rng, n, n, 52) * 10 + noise(rng, n, n, 3) * 18 + noise(rng, n, n, 1) * 21
    mat(
        "Grass",
        diff=pic("Grass", field[:, :, None] * [1, 0.94, 0.71] + [99, 114, 57]),
        rough=0.98,
        tile=3.33,
        ao=0.65,
        cast=False,
    )
    mat("Tall grass", rough=0.85, both=True, ao=0, cast=False)
    with node("GrassBank"):
        x, z = np.meshgrid(np.linspace(-6.15, 6.15, 134), np.linspace(3.34, -1.711, 73))

        def height(x, z):
            return -0.51 * np.maximum(0, z - 1.6) ** 1.6 - 0.66 * np.maximum(0, abs(x) - 5.18) ** 1.85

        y = height(x, z)
        surface("Grass", np.stack([x, y, z], -1), np.stack([x, z], -1) / 3.34)
        # Tufts bend away from the boot-worn central path.
        count = 24400
        x = rng.uniform(-6.05, 6.05, count)
        z = rng.uniform(-1.65, 3.14, count)
        vivid = np.clip((abs(z) - 0.49) * 1.26 + 0.39 * np.cos(x * 3 + z * 5) + 0.18, 0, 1)
        p = np.stack([x, height(x, z) - 0.009, z], 1)
        ang = rng.uniform(0, tau, count)
        h = rng.uniform(0.031, 0.124, count) * (0.41 + vivid)
        u = np.stack([np.sin(ang), 0 * x, np.cos(ang)], 1) * rng.uniform(0.004, 0.017, (count, 1))
        v = np.stack([np.cos(ang), 0 * x, -np.sin(ang)], 1) * h[:, None]
        top = p + Y * h[:, None] + v * 0.47
        middle = p + Y * h[:, None] * 0.55 + v * 0.093
        pts = np.stack([p - u, p + u, middle - 0.58 * u, middle + 0.58 * u, top], 1)
        c = rgb("a7b55b") * rng.uniform(0.47, 1.21, (count, 1))
        cols = c[:, None, :] * V([0.26, 0.29, 0.64, 0.7, 1])[:, None]
        faces = np.arange(count)[:, None, None] * 5 + np.array([[0, 1, 2], [1, 3, 2], [2, 3, 4]])
        add("Tall grass", pts, Y, faces, c=cols.reshape(-1, 3))
    with node("BoundaryFence"):
        for x in [-5.82, -3.88, -1.94, 0, 1.94, 3.88, 5.82]:
            y = height(x, 1.579)
            cyl("Cement", x, y + 0.061, 1.579, 0.121, 0.249, 12)
            cyl("Zinc", x, (1.88 + y) / 2, 1.579, 0.046, 1.88 - y, 14)
            cyl("Steel", x, 1.884, 1.579, 0.05, 0.031, 14)
            for h in [0.226, 1.757]:
                cyl("Steel", x, h, 1.579, 0.055, 0.048, 12)
        for h in [0.226, 1.757]:
            tube("Zinc", [(-5.84, h, 1.577), (5.84, h, 1.577)], 0.03, 12)
        for sign in [-1, 1]:
            for j in range(-61, 62):
                a = max(0.226, sign * j * 0.121 - 5.818 + 0.996)
                b = min(1.757, sign * j * 0.121 + 5.818 + 0.996)
                if b > a + 0.011:
                    tube(
                        "Grate",
                        [(j * 0.121 - sign * (h - 0.996), h, 1.542 + sign * 0.003) for h in [a, b]],
                        0.0031,
                        5,
                    )
        for x in (-5.82, -3.88, -1.94, 0, 1.94, 3.88, 5.82):
            for y in (0.226, 1.757):
                disk("Steel", x, y, 1.531, 0.038, 0.039, 12)
                disk("Grate", x, y, 1.507, 0.022, 0.015, 6)
        with pose((2.452, 1.267, 1.528), ry(pi)):
            box("Metal", 0, 0, 0, 0.752, 0.419, 0.013)
            sticker(label("立入禁止", white, red, 82), 0, 0.071, 0.009, 0.693, 0.201)
            sticker(label("高速道路", red, white, 63), 0, -0.126, 0.009, 0.705, 0.12)


if __name__ == "__main__":
    init()
    rail()
    phone()
    terrain()
    save_asset("roadside", 24)
