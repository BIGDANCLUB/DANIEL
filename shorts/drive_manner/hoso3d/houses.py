"""Two neighbouring façades. Each upper sash opens into a real recessed room."""

from common import (
    TOWN,
    Image,
    ImageDraw,
    beam,
    box,
    colors,
    coral,
    cyl,
    disc,
    ell,
    ink,
    ivory,
    mat,
    node,
    np,
    panel,
    photo,
    pi,
    pose,
    pot,
    rgb,
    ring,
    rx,
    ry,
    rz,
    smooth_profile,
    sqrt,
    sun,
    surface,
    tau,
    teal,
    tube,
)


def materials():
    im = Image.open(TOWN / ".cache/polyhaven/white_plaster_02_diff_1k.jpg").convert("L")
    im = im.point(lambda t: min(255, t * 0.51 + 166)).convert("RGB")
    ink("Stucco", im, rough=0.86, tile=2.17)
    photo("Footing", "concrete_floor_01", 512, 2.5)
    photo("Cedar", "oak_wood_planks", 512, 2.36, 0.52)
    photo("Tile roof", "grey_roof_tiles", 768, 2.52)
    mat("Sash", "b7b5ab", 0.36, 0.56)
    mat("Gutter", "4e5557", 0.45, 0.47)
    mat("Roller", "ede7dc", 0.49, 0.26)
    mat("Soffit", "ddd2bd", 0.73)
    mat("Shade", "313337", 0.93)
    mat("Frosted glass", "819699", 0.27, 0.17)
    mat("Porch light", "ffe8c5", 0.37, em="ffdea7", glow=0.39)
    mat("Pavement", "c6b39d", 0.75)
    # Pale sky and a distant roof reflected in the outer pane.
    im = Image.new("RGB", (512, 512))
    d = ImageDraw.Draw(im)
    for j in range(512):
        d.line(
            (0, j, 512, j),
            fill=tuple(round(a + (b - a) * j / 512) for a, b in zip([137, 182, 211], [190, 211, 213])),
        )
    d.polygon([(0, 432), (62, 403), (314, 449), (512, 372), (512, 512), (0, 512)], fill="#657277")
    for i in [258, 294]:
        d.polygon([(0, i), (0, i + 23), (512, i - 202), (512, i - 225)], fill="#b7d6e4")
    ink("Sliding glass", im, rough=0.145, metal=0.09, alpha=0.38, both=True, ao=0, cast=False)


def railframe(m, w, h, b, d, z, c=1):
    for s in [-1, 1]:
        box(m, (w - b) * s / 2, 0, z, b, h, d, 0.004, c, step=0.19)
        box(m, 0, (h - b) * s / 2, z, w - b * 2, b, d, 0.004, c, step=0.19)


def sash(slide):
    railframe("Sash", 0.84, 1.365, 0.038, 0.033, 0)
    railframe("Rubber", 0.769, 1.295, 0.009, 0.017, 0.003)
    panel("Sliding glass", 0, 0, 0, 0.755, 1.283)
    if slide:
        box("Graphite", -0.39, 0, 0.02, 0.017, 0.141, 0.009, 0.003)
        box("Nickel", 0.394, -0.06, 0.022, 0.031, 0.087, 0.022, 0.004)
        box("Sash", 0.38, -0.023, 0.042, 0.061, 0.024, 0.016, 0.006)
    else:
        box("Sash", 0.391, 0, 0.018, 0.018, 0.119, 0.006, 0.002)


def upper_window(j):
    # Opening width 1.69. Two offset tracks keep both panes clear at full travel.
    railframe("Sash", 1.79, 1.5, 0.055, 0.134, 0.01)
    for s in [-1, 1]:
        for z in [0.014, 0.086]:
            box("Gutter", 0, 0.684 * s, z, 1.67, 0.023, 0.021, 0.003)
    box("Roller", 0, 0.845, 0.102, 1.929, 0.174, 0.221, 0.017, step=0.14)
    box("Gutter", 0, 0.767, 0.196, 1.933, 0.028, 0.058, 0.006)
    box("Sash", 0, -0.754, 0.069, 1.861, 0.056, 0.197, 0.007)
    for s in [-1, 1]:
        box("Gutter", s * 0.914, 0.848, 0.106, 0.014, 0.143, 0.213, 0.004)
    with pose((0.405, 0, 0.014)):
        sash(False)
    with node("Win" + str(j), (-0.405, 0, 0.086)):
        sash(True)
    with node("Sit" + str(j), (-0.405, -0.735, -0.268)):
        pass
    # Dark return, drawn fabric and a strip of books toward the closed side.
    for s in [-1, 1]:
        box("Shade", s * 0.886, 0, -0.822, 0.08, 1.86, 1.28, 0.009)
        box("Shade", 0, 0.797 * s, -0.8, 1.76, 0.068, 1.34, 0.004)
    box("Shade", 0, 0, -1.399, 1.76, 1.75, 0.056, 0.005)
    box("Cedar", 0.516, -0.256, -1.25, 0.656, 0.038, 0.291, 0.003)
    for x in [0.23, 0.775]:
        box("Cedar", x, -0.538, -1.25, 0.035, 0.565, 0.291, 0.003)
    for k in range(5):
        box(
            "Cotton",
            0.318 + 0.067 * k,
            -0.112,
            -1.222,
            0.062,
            0.261,
            0.181,
            0.005,
            rgb(colors[(k + j) % 6]) * 0.27,
        )
    a, t = np.meshgrid(np.linspace(-1, 1, 55), np.linspace(-0.81, 0.78, 30))
    for s in [-1, 1]:
        w = (0.136 if s < 0 else [0.265, 0.351, 0.239, 0.375][j - 1]) * (0.89 + 0.16 * np.cos(4 * t + 2.7))
        x = s * (0.839 - w * (a + 1) / 2)
        z = -0.246 + 0.038 * np.cos(a * 10 + t * 0.22)
        surface(
            "Cotton",
            np.stack([x, t, z], 2),
            c=rgb(["b89c81", "abb8a5", "baa9aa", "a0b1ba"][j - 1]) * 0.47,
            rev=s > 0,
        )


def porch(x, c, sign):
    with pose((x, 0, 0)):
        for i in range(2):
            box(
                "Footing",
                0,
                0.073 + 0.147 * i,
                0.428 - i * 0.118,
                1.412,
                0.146,
                0.876 - 0.237 * i,
                0.009,
                step=0.147,
            )
            for j in range(5):
                box(
                    "Pavement",
                    0.28 * (j - 2),
                    0.143 + 0.147 * i,
                    0.43 - i * 0.118,
                    0.274,
                    0.019,
                    0.856 - 0.237 * i,
                    0.004,
                )
        box("Gutter", 0, 1.352, 0.054, 1.146, 2.145, 0.148, 0.006)
        box("Cedar", 0, 1.354, 0.139, 1.036, 2.067, 0.056, 0.006, c, step=0.161, vertical=True)
        for j in range(7):
            box("Clay", (j - 3) * 0.131, 1.354, 0.167, 0.005, 2.055, 0.003, 0.001, "4f382a")
        for j in [-1, 0, 1]:
            box("Gutter", -0.21 * sign, 1.487 + 0.434 * j, 0.173, 0.153, 0.376, 0.024, 0.006)
            box("Frosted glass", -0.21 * sign, 1.487 + 0.434 * j, 0.188, 0.112, 0.33, 0.009, 0.003)
        for y in [0.975, 1.524]:
            tube("Nickel", [(sign * 0.347, y, 0.164), (sign * 0.347, y, 0.24)], 0.021, 10)
        tube("Nickel", [(sign * 0.347, 0.935, 0.235), (sign * 0.347, 1.571, 0.235)], 0.024, 16)
        for y in [1.38, 1.679]:
            disc("Nickel", sign * 0.348, y, 0.178, 0.038, 0.028)
        box("Soffit", 0, 2.533, 0.35, 1.627, 0.111, 0.827, 0.012, step=0.157)
        box("Gutter", 0, 2.6, 0.35, 1.704, 0.064, 0.862, 0.009)
        for s in [-1, 1]:
            beam(
                "Powder coat",
                (s * 0.681, 2.197, 0.03),
                (s * 0.681, 2.492, 0.543),
                0.039,
                0.037,
                0.004,
                "646460",
            )
        u = 0.748 * sign
        box("Gutter", u, 1.932, 0.08, 0.168, 0.331, 0.196, 0.022)
        box("Porch light", u, 1.93, 0.132, 0.151, 0.253, 0.142, 0.015)
        box("Graphite", u, 1.358, 0.074, 0.134, 0.216, 0.069, 0.009)
        disc("Nickel", u, 1.411, 0.114, 0.032, 0.018)
        disc("Rubber", u, 1.411, 0.124, 0.026, 0.006)
        disc("Enamel", u, 1.312, 0.114, 0.02, 0.015, ivory)
        box("Enamel", u, 0.866, 0.107, 0.36, 0.33, 0.217, 0.016, "963d30" if sign == 1 else "44645e")
        box("Rubber", u, 0.922, 0.219, 0.271, 0.026, 0.011, 0.003)
        box("Gutter", u, 1.017, 0.119, 0.375, 0.05, 0.253, 0.009)
        disc("Nickel", u + 0.129, 0.798, 0.218, 0.019, 0.009)


def aircon(x):
    with pose((x, 0.382, 0.252)):
        for s in [-1, 1]:
            box("Footing", s * 0.308, -0.316, 0, 0.118, 0.132, 0.41, 0.006)
        box("Roller", 0, 0, 0, 0.857, 0.559, 0.353, 0.026, step=0.094)
        disc("Graphite", -0.124, 0, 0.18, 0.241, 0.019, n=56)
        for a in np.linspace(0, tau, 5, endpoint=False):
            with pose((-0.124, 0, 0.192), rz(a)):
                ell("Gutter", 0, 0.128, 0, 0.059, 0.095, 0.009, 12, 5)
        for r in np.linspace(0.046, 0.237, 9):
            ring("Roller", -0.124, 0, 0.203, r, 0.004, n=34)
        for a in np.linspace(0, pi, 7, endpoint=False):
            with pose((-0.124, 0, 0.203), rz(a)):
                box("Roller", 0, 0, 0, 0.008, 0.487, 0.011, 0.003)
        disc("Roller", -0.124, 0, 0.21, 0.06, 0.019)
        box("Sash", 0.278, 0.117, 0.182, 0.173, 0.064, 0.012, 0.002)
        for i in range(9):
            box("Sash", 0.269, -0.202 + i * 0.024, 0.178, 0.201, 0.01, 0.005, 0.002)
        tube(
            "Roller",
            smooth_profile(
                [(0.416, 0, -0.05), (0.497, 0.065, -0.077), (0.506, 0.391, -0.16), (0.504, 0.534, -0.278)]
            ),
            0.033,
            10,
        )


def downstairs(x, kind):
    with pose((x, 1.636, 0)):
        box("Gutter", 0, 0, 0.026, 1.924, 1.4, 0.122, 0.009)
        for s in [-1, 1]:
            with pose((s * 0.456, 0, 0.094)):
                railframe("Sash", 0.917, 1.332, 0.051, 0.06, 0)
                box("Shade", 0, 0, -0.004, 0.827, 1.241, 0.018, 0.003)
                panel("Sliding glass", 0, 0, 0.013, 0.821, 1.234)
                box("Sash", 0, -0.255, 0.032, 0.821, 0.031, 0.036, 0.003)
        box("Sash", 0, -0.714, 0.104, 2.005, 0.061, 0.24, 0.007)
        box("Roller", 0, 0.788, 0.116, 2.051, 0.189, 0.288, 0.012)
        for s in [-1, 1]:
            box("Nickel", s * 0.92, 0.715, 0.345, 0.043, 0.083, 0.69, 0.003)
            beam("Nickel", (s * 0.92, 0.323, 0.084), (s * 0.92, 0.715, 0.634), 0.03, 0.046, 0.003)
        tube("Nickel", [(-1.067, 0.783, 0.618), (1.067, 0.783, 0.618)], 0.023, 14)
        for i in range(3 if kind else 2):
            with pose((-0.59 + 0.591 * i, 0.783, 0.618)):
                # Towels folded over the rail, with simple woven hems and pegs.
                h = [0.767, 0.672, 0.871][i]
                a, t = np.meshgrid(np.linspace(-1, 1, 40), np.linspace(0, 1, 29))
                for s in [-1, 1]:
                    z = 0.029 + t * (0.033 + 0.024 * np.sin(a * 10.5 + t * 1.28))
                    y = 0.027 - h * t + 0.012 * np.cos(a * 8) * t
                    c = rgb(["f0e4cb", "8dbfca", "f3c48c"][(i + kind) % 3])
                    c = c * np.where(((t > 0.84) & (t < 0.91))[..., None], 0.57, 1)
                    surface("Cotton", np.stack([0.24 * a, y, s * z], 2), c=c, rev=s > 0)
                box("Cotton", 0, 0.027, 0, 0.478, 0.004, 0.059, 0.001, c[0, 0])
                for s in [-1, 1]:
                    box("Enamel", s * 0.18, 0.021, 0, 0.026, 0.12, 0.073, 0.007, [coral, teal, sun][i])


def roof(h, kind):
    color = ["405061", "855446"][kind]
    # Front gable on the blue house. Tiled slope and broad gutter on the second.
    if not kind:
        a = np.arctan(0.383)
        for s in [-1, 1]:
            with pose((s * 1.236, h + 0.468, -0.922), rz(-a * s)):
                box("Gutter", 0, 0, 0, 2.642, 0.136, 2.677, 0.009, color, step=0.205)
                box("Powder coat", 0, 0.012, 1.361, 2.639, 0.167, 0.068, 0.007, color)
                box("Soffit", 0, -0.045, 1.279, 2.62, 0.078, 0.086, 0.005)
                for i in range(11):
                    box("Powder coat", 0, 0.069, -1.277 + i * 0.253, 2.635, 0.032, 0.026, 0.005, color)
        for z in [0.002, -2.13]:
            surface(
                "Stucco",
                [[(-2.28, h - 0.09, z), (2.28, h - 0.09, z)], [(-0.001, h + 0.815, z), (0.001, h + 0.815, z)]],
                c="f7e6c7",
                rev=z < 0,
            )
        box("Powder coat", 0, h + 0.957, -0.89, 0.158, 0.124, 2.69, 0.017, color)
        disc("Gutter", 0, h + 0.284, 0.029, 0.183, 0.073)
        disc("Shade", 0, h + 0.284, 0.067, 0.149, 0.025)
        for i in range(-3, 4):
            box(
                "Sash",
                0,
                h + 0.284 + i * 0.036,
                0.087,
                2 * sqrt(0.152**2 - (i * 0.036) ** 2),
                0.017,
                0.036,
                0.003,
            )
    else:
        with pose((0, h + 0.358, -0.917), rx(0.345)):
            box("Tile roof", 0, 0, 0, 4.985, 0.103, 2.85, 0.008, "ffdbce", step=0.194)
            for s in [-1, 1]:
                box("Powder coat", s * 2.46, 0, 0, 0.076, 0.151, 2.883, 0.009, color)
            for i in range(12):
                box("Powder coat", 0, 0.051, -1.36 + i * 0.249, 4.91, 0.037, 0.042, 0.005, color)
        box("Powder coat", 0, h - 0.172, 0.425, 5, 0.144, 0.097, 0.006, color)
        tube("Gutter", [(-2.49, h - 0.18, 0.502), (2.49, h - 0.18, 0.502)], 0.066, 14)
        for s in [-1, 1]:
            with pose((2.241 * s, 0, -0.945), ry(pi * s / 2)):
                surface(
                    "Stucco",
                    [
                        [(-1.20, h - 0.22, 0), (1.20, h - 0.22, 0)],
                        [(-1.20, h + 0.306 - 0.430 * s, 0), (1.20, h + 0.306 + 0.430 * s, 0)],
                    ],
                    c="eadfc1",
                )
        box("Stucco", 0, h + 0.257, -2.119, 4.49, 0.952, 0.059, 0.008, "eee3d7")
    box("Soffit", 0, h - 0.18, -0.905, 4.834, 0.111, 2.608, 0.006, step=0.214)
    for s in [-1, 1]:
        x = s * 2.179
        tube(
            "Gutter",
            [(x, 0.068, 0.056), (x, h - 0.391, 0.056), (x, h - 0.231, 0.312), (x, h - 0.15, 0.441)],
            0.038,
            12,
        )
        for y in [0.39, 1.863, 3.239, 4.892]:
            cyl("Sash", x, y, 0.056, 0.047, 0.034, 16, b=0.004)
            box("Sash", x, y, 0.023, 0.104, 0.024, 0.056, 0.003)
        for j in range(4):
            box("Cedar", s * (0.35 + 0.542 * j), h - 0.284, 0.151, 0.091, 0.117, 0.431, 0.003)


def balcony():
    box("Footing", 0, 2.944, 0.423, 4.127, 0.143, 0.865, 0.009, step=0.22)
    box("Powder coat", 0, 3.221, 0.807, 4.131, 0.511, 0.087, 0.007, "3e5258", step=0.154)
    for j in range(-14, 15):
        box("Cedar", j * 0.141, 3.227, 0.864, 0.13, 0.422, 0.037, 0.005, "ddc2ae", vertical=True)
    for y in [3.49, 3.647]:
        box("Gutter", 0, y, 0.805, 4.181, 0.056, 0.123, 0.006)
        for s in [-1, 1]:
            box("Gutter", s * 2.021, y, 0.393, 0.081, 0.056, 0.815, 0.006)
    for x in np.arange(-2.017, 2.031, 0.336):
        box("Gutter", x, 3.532, 0.806, 0.027, 0.24, 0.037, 0.004)
    for s in [-1, 1]:
        box("Powder coat", s * 2.022, 3.216, 0.404, 0.082, 0.518, 0.828, 0.007, "455d63")
        box("Gutter", s * 2.02, 3.518, 0.37, 0.048, 0.227, 0.043, 0.005)
        beam("Gutter", (s * 1.925, 2.428, 0), (s * 1.925, 2.9, 0.722), 0.065, 0.061, 0.007)


def house(kind):
    s = 1 if kind == 0 else -1
    y = 4.428 + 0.126 * kind
    h = 5.943 + 0.116 * kind
    wall = ["fff0d6", "f6e1ce"][kind]
    lower = ["bdd3cf", "ffead2"][kind]
    box("Footing", 0, 0.19, -1.015, 4.62, 0.38, 2.13, 0.018, step=0.182)
    box("Stucco", 0, 1.703, -1.077, 4.572, 2.714, 2.154, 0.008, lower, step=0.155)
    box("Powder coat", 0, 3.049, -0.971, 4.646, 0.093, 2.172, 0.006, ["576c72", "987964"][kind])
    # Continuous interior behind the four separate openings, no opaque glass backer.
    for x in [-2.227, 2.227]:
        box("Stucco", x, (h + 3) / 2, -1.103, 0.118, h - 3, 2.095, 0.006, wall, step=0.178)
    box("Stucco", 0, (h + 3) / 2, -2.13, 4.51, h - 3, 0.078, 0.003, wall)
    for l, r in [(3.09, y - 0.735), (y + 0.735, h - 0.156)]:
        box("Stucco", 0, (l + r) / 2, -0.094, 4.571, r - l, 0.188, 0.004, wall, step=0.168)
    for x, w in [(0, 0.47), (-2.105, 0.36), (2.105, 0.36)]:
        box("Stucco", x, y, -0.094, w, 1.47, 0.188, 0.004, wall, step=0.143)
    if not kind:
        for k in range(14):
            box("Enamel", 0, 0.491 + 0.189 * k, 0.006, 4.558, 0.008, 0.009, 0.002, "91b3b0", step=0.31)
        balcony()
    else:
        for k in range(23):
            box("Enamel", 0, 0.452 + 0.113 * k, 0.004, 4.548, 0.006, 0.006, 0.001, "c4b396", step=0.35)
        for x in [-2.094, 0, 2.094]:
            box("Cedar", x, 4.421, 0.011, 0.131, 2.721, 0.029, 0.004, "c5af95", vertical=True)
    for i, x in enumerate([-1.08, 1.08]):
        with pose((x, y, 0)):
            upper_window(1 + 2 * kind + i)
    roof(h, kind)
    porch(-1.183 * s, ["ffedca", "bcada4"][kind], s)
    downstairs(1.008 * s, kind)
    aircon(0.913 * s if kind else 1.286)
    with pose((-1.958 * s, 0, 0)):
        box("Sash", 0, 1.56, 0.095, 0.218, 0.282, 0.165, 0.016)
        box("Frosted glass", 0, 1.584, 0.184, 0.151, 0.118, 0.024, 0.009)
        for y in [1.463, 1.674]:
            disc("Nickel", 0, y, 0.183, 0.014, 0.012, n=10)
        tube(
            "Gutter",
            [(0, 1.429, 0.076), (0, 0.896, 0.076), (-0.079 * s, 0.735, 0.076), (-0.079 * s, 0.544, -0.01)],
            0.019,
            10,
        )
        tube("Gutter", [(0, 1.692, 0.056), (0, 2.114, 0.056), (0, 2.161, 0)], 0.019, 10)
    for j, (x, z, scale) in enumerate(
        [(-2.068, 0.408, 0.826), (-0.226, 0.636, 0.734), (0.137, 0.74, 0.591), (1.97, 0.388, 0.944)]
    ):
        pot(x * s, 0, z, scale, 21 + j + kind, ["bd674a", "e5dbb4", "9e593a", "a3503f"][j], j in (1, 2))


def houses():
    materials()
    for kind in range(2):
        with node(["West", "East"][kind], (kind * 5 - 2.5, 0, 0)):
            house(kind)
