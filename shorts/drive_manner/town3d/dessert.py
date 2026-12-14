"""The last serving. This node moves from the chilled cabinet to the window table."""

from finish import *

CASE_AT = (-2.09, 1.121, -2.671)
SERVED = (2.692, 0.932, -1.378)


def edible():
    # Micropores and pinpricks on the custard skin.
    rng = np.random.default_rng(568)
    w, h = 1024, 256
    pits = np.zeros((h, w), "f")
    for i in range(1130):
        x, y = rng.integers(0, [w, h])
        r = min(5.0, rng.exponential(0.71) + 0.35)
        if r > 1.5 and rng.random() > 0.32:
            continue
        cv2.circle(pits, (int(x), int(y)), int(r), float(rng.uniform(0.3, 1)), -1)
    pits = cv2.GaussianBlur(pits, (5, 5), 0.76)
    skin = fb(rng, w, h, 1) * 0.009 + fb(rng, w, h, 6) * 0.012 + fb(rng, w, h, 26) * 0.031
    albedo = clip((1 + skin - 0.15 * pits)[..., None] * [255, 200, 111])
    base = image("Baked egg custard", albedo, 94)

    def normals(id, channel, amount):
        y, x = np.gradient(channel)
        return image(
            id, clip((unit(np.stack([x * amount, -y * amount, np.ones_like(x)], -1)) + 1) * 127.5), 96
        )

    n = normals("Tiny air bubbles", pits + skin, 0.88)
    mat("Custard", diff=base, nor=n, strength=0.83, rough=0.28, coat=0.36, cr=0.145, em="381905", ao=0.63)
    n = normals("Fruit skin", fb(rng, 256, 256, 1) * 0.12 + fb(rng, 256, 256, 8), 0.19)
    mat("Cherry", nor=n, strength=0.49, tile=0.024, rough=0.203, coat=0.71, cr=0.124, ao=0.56, em="320004")
    mat("Stalk", "663a16", 0.49)
    mat("Syrup", "ffffff", 0.138, coat=0.72, cr=0.103, ao=0.61)
    mat("Whipped", "fff1d8", rough=0.42, coat=0.062, em="291f12", ao=0.57)
    mat("Porcelain", "fbf8ed", 0.19, coat=0.68, cr=0.147)
    mat("Spoon silver", "e4eef9", 0.144, 1, coat=0.18, cr=0.095)


def ringcolors(rows, n):
    return np.repeat([rgb(a) for a in rows], n + 1, axis=0)


def plate(fine=True):
    n = 96 if fine else 24
    prof = [
        (0, 0.0042),
        (0.031, 0.0036),
        (0.033, 0.0013),
        (0.034, 0.0001),
        (0.037, 0.0001),
        (0.0386, 0.0028),
        (0.041, 0.004),
        (0.056, 0.0046),
        (0.063, 0.0056),
        (0.071, 0.0078),
        (0.078, 0.0106),
        (0.085, 0.014),
        (0.091, 0.0162),
        (0.094, 0.0173),
        (0.095, 0.0183),
        (0.095, 0.0197),
        (0.0942, 0.0205),
        (0.092, 0.0209),
        (0.088, 0.0198),
        (0.083, 0.0179),
        (0.075, 0.0144),
        (0.068, 0.0116),
        (0.062, 0.0098),
        (0.057, 0.009),
        (0.04, 0.0083),
        (0.022, 0.0082),
        (0, 0.0082),
    ]
    lathe("Porcelain", 0, 0, 0, prof if fine else prof[::2], n)
    for radius, h, t, m in [
        (0.0942, 0.02038, 0.00052, "Gold"),
        (0.089, 0.0202, 0.00061, "Enamel"),
        (0.0872, 0.01963, 0.00029, "Gold"),
        (0.0671, 0.01137, 0.00034, "Jade"),
    ][: 4 if fine else 1]:
        torus(m, 0, h, 0, radius, t, n, 6 if fine else 4)
    if fine:
        for j in range(16):
            with pose(r=ry(j * tau / 16)):
                for s in (-1, 1):
                    with pose((0.002 * s, 0.0188, 0.0852), rx(-0.357) @ ry(s * 1.06)):
                        ell("Gold", 0, 0, 0, 0.00067, 0.00018, 0.00225, 8, 4)


def syrup(fine):
    n = 108 if fine else 28
    colors = ["b46422", "df8931", "d3711d", "be4f0c", "912703", "6f1e03", "652104"]
    prof = [
        (0.063, 0.01018),
        (0.0626, 0.01048),
        (0.061, 0.01026),
        (0.0585, 0.01016),
        (0.054, 0.01013),
        (0.045, 0.01024),
        (0.0417, 0.01065),
    ]

    def bend(p):
        t = np.linspace(0, tau, n + 1)
        var = 0.052 * np.sin(2 * t) + 0.019 * np.cos(5 * t + 0.71) + 0.008 * np.cos(9 * t)
        p[:, :, :] *= 1 + var[None, :, None] * [1, 0.57, 1] * np.linspace(1, 0, len(prof))[:, None, None]
        return p

    lathe("Syrup", 0, 0, 0, prof, n, ringcolors(colors, n), warp=bend)
    if fine:
        for x, z, y, r in [
            (-0.046, 0.048, 0.01107, 0.002),
            (-0.05, 0.045, 0.01139, 0.001),
            (-0.047, 0.05, 0.01192, 0.00062),
            (0.055, -0.044, 0.01246, 0.0034),
            (0.059, -0.042, 0.0134, 0.0007),
        ]:
            with pose((x, y, z), ry(atan2(x, z)) @ rx(-0.319)):
                ell("Syrup", 0, 0, 0, r, 0.00042, r * 1.25, 16, 6, "bc4f0c")


def flan(fine=True):
    n = 108 if fine else 28
    prof = [
        (0.0399, 0.0095),
        (0.042, 0.0102),
        (0.0429, 0.0113),
        (0.0432, 0.0129),
        (0.0431, 0.0145),
        (0.0428, 0.016),
        (0.0421, 0.02),
        (0.041, 0.027),
        (0.0396, 0.036),
        (0.0381, 0.045),
        (0.0364, 0.055),
        (0.0358, 0.0584),
        (0.0353, 0.0601),
        (0.0345, 0.0615),
        (0.0334, 0.0622),
        (0.03, 0.0624),
        (0, 0.06231),
    ]
    t = np.linspace(0, tau, n + 1)

    def bend(p):
        skew = (
            0.0052 * np.sin(3 * t + 0.43)
            + 0.0034 * np.cos(7 * t)
            + 0.0022 * np.cos(13 * t)
            + 0.0011 * np.sin(31 * t)
        )
        p *= 1 + skew[None, :, None] * [1, 0.392, 1]
        p[..., 0] += 0.00041 * np.sin(p[..., 1] * 32)
        return p

    colors = [
        "884511",
        "9f541a",
        "be833a",
        "e9bb70",
        "f6d991",
        "ffeecc",
        "fff5e9",
        "fff9ee",
        "fffdf8",
        "fffffa",
        "ffeed0",
        "f3be8a",
        "d68744",
        "b85c14",
        "a43d00",
        "b75d15",
        "9e3811",
    ]
    v = np.array([h for r, h in prof])
    uv = np.stack(np.meshgrid(t / tau + 0.48, 1 - v / 0.066), -1)
    lathe("Custard", 0, 0, 0, prof, n, ringcolors(colors, n), warp=bend, uv=uv)
    # Variable depth at the caramel edge, with a meniscus and several longer runnels.
    if fine:
        n = 288
        t = np.linspace(0, tau, n + 1)
    amount = 0.0015 + 0.00054 * np.sin(8 * t + 0.8) + 0.00046 * np.cos(16 * t) + 0.00021 * np.sin(29 * t)
    for a, width, run in [
        (0.51, 0.062, 0.009),
        (0.69, 0.108, 0.003),
        (2.1, 0.14, 0.006),
        (3.49, 0.19, 0.004),
        (4.35, 0.16, 0.003),
        (5.59, 0.092, 0.0054),
        (6.08, 0.04, 0.0032),
    ]:
        amount += run * np.exp(-(np.abs((t - a) / width) ** 2.34))

    def glaze(p):
        for row, f in enumerate([1.0, 0.956, 0.87, 0.58, 0.3]):
            p[row, :, 1] = 0.06054 - f * amount
            p[row, :, 0] = np.sin(t) * (0.03532 + amount * f * 0.172 + (0.00022 if row else 0.00005))
            p[row, :, 2] = np.cos(t) * (0.03532 + amount * f * 0.172 + (0.00022 if row else 0.00005))
        p = bend(p)
        p[-1] = [0, 0.06281, 0]
        p[-2, :, 1] = 0.06281
        p[-3, :, 1] = 0.06281
        p[-4, :, 1] = 0.06280
        return p

    prof = [(0.035, 0.058)] * 5 + [
        (0.03546, 0.06021),
        (0.03494, 0.0616),
        (0.03387, 0.06254),
        (0.0327, 0.06283),
        (0.031, 0.06291),
        (0.028, 0.06278),
        (0.021, 0.06275),
        (0.01, 0.06281),
        (0, 0.06281),
    ]
    c = [
        "c76921",
        "af530e",
        "a6450a",
        "ae4505",
        "9f3604",
        "992e03",
        "872303",
        "7f2002",
        "852703",
        "8b2904",
        "942d06",
        "802404",
        "711f01",
        "511000",
    ]
    lathe("Syrup", 0, 0, 0, prof, n, ringcolors(c, n), warp=glaze)


def swirl(fine):
    n = 159 if fine else 36
    u = np.linspace(0, 1, n)
    t = 2.29 * tau * u + 2.54
    r = 0.0158 * (1 - u) ** 0.85
    y = 0.0652 + u * 0.0312 + 0.0081 * u**10
    p = np.stack([r * np.sin(t) + 0.003 * u**16, y, r * np.cos(t)], 1)
    rad = (0.0094 - 0.0028 * u) * np.minimum(1, (1 - u) ** 0.63 * 4.1) * np.minimum(1, (u + 0.02) * 19)
    tube("Whipped", p, np.maximum(0.00011, rad), 42 if fine else 12, flute=0.239, teeth=7, twist=1.62)
    ell("Whipped", 0, 0.0643, 0, 0.0181, 0.006, 0.0181, 36 if fine else 12, 9)
    ell("Whipped", 0, 0.073, 0, 0.014, 0.011, 0.014, 20 if fine else 10, 9)


def fruit(fine=True):
    n = 64 if fine else 18
    t = np.linspace(0, tau, n + 1)

    def deform(p):
        s = 0.027 * np.cos(t * 2) + 0.009 * np.sin(t * 5 + 0.5)
        p += s[None, :, None] * p * [1, 0.35, 1]
        return p

    p = [
        (0, -0.0097),
        (0.004, -0.0105),
        (0.0067, -0.0096),
        (0.009, -0.0077),
        (0.0109, -0.0045),
        (0.0116, -0.0013),
        (0.01149, 0.00217),
        (0.0104, 0.00536),
        (0.008, 0.00809),
        (0.0057, 0.00921),
        (0.0041, 0.00926),
        (0.0021, 0.00839),
        (0.0012, 0.00691),
        (0, 0.00632),
    ]
    c = [
        "520308",
        "790308",
        "990409",
        "b4070c",
        "cf0b11",
        "dc1018",
        "dd0715",
        "cb0714",
        "c4080e",
        "a1070a",
        "910508",
        "7d0408",
        "510608",
        "280401",
    ]
    if fine:
        cc = clip(smooth_profile([rgb(col) * 255 for col in c], 3)) / 255
        lathe("Cherry", 0, 0, 0, smooth_profile(p, 3), n, ringcolors(cc, n), warp=deform)
    else:
        lathe("Cherry", 0, 0, 0, p, n, ringcolors(c, n), warp=deform)
    curve = bez(
        (0, 0.0058, 0),
        (0.002, 0.026, 0.001),
        (0.027, 0.032, 0.002),
        (0.024, 0.046, 0.003),
        k=27 if fine else 10,
    )
    tube("Stalk", curve, np.linspace(0.00071, 0.00044, len(curve)), 10 if fine else 6)
    ell("Stalk", 0.024, 0.0459, 0.003, 0.00082, 0.00161, 0.00074, 10, 6)


def spoon():
    # Pressed silver with a hollow bowl, rolled lip, raised neck and teardrop handle.
    with node("Spoon", (0.066, 0.02018, -0.045), ry(-0.185) @ rx(0.057)):
        a = np.linspace(0, tau, 65)
        radius, height = V(
            [
                (0, -0.0005),
                (0.22, -0.00018),
                (0.55, 0.00121),
                (0.83, 0.00432),
                (0.98, 0.0065),
                (1, 0.0071),
                (1, 0.00751),
                (0.986, 0.00772),
                (0.971, 0.0074),
                (0.82, 0.00522),
                (0.6, 0.00281),
                (0.4, 0.00145),
                (0.2, 0.00086),
                (0, 0.00063),
            ]
        ).T
        x = radius[:, None] * np.sin(a) * 0.0146 * (1 - 0.18 * np.cos(a))
        z = radius[:, None] * np.cos(a) * 0.023
        y = height[:, None] + z * 0.105
        surface("Spoon silver", np.stack([x, y, z], 2), loop=True)
        t = np.linspace(0, 1, 40)
        s = np.linspace(0, tau, 17)
        z = 0.021 + t * 0.108
        w = 0.0024 + 0.0019 * np.exp(-t * 18) + 0.0039 * np.exp(-(((t - 0.875) * 6.2) ** 2))
        w *= np.minimum(1, np.sqrt(1 - t) * 4.6)
        h = 0.00925 + 0.006 * np.sin(t * 2.77) - 0.0035 * t + 0.0011 * np.sin(t * 7.5)
        q = np.stack([w[:, None] * np.sin(s), h[:, None] - 0.0009 * np.cos(s), z[:, None] + s * 0], -1)
        surface("Spoon silver", q, loop=True, rev=False)
        for side in (-1, 1):
            tube(
                "Spoon silver",
                np.stack([side * w[3:-2] * 0.72, h[3:-2] + 0.00063, z[3:-2]], -1),
                0.000175,
                6,
            )


def dessert():
    edible()
    with node("Dessert", CASE_AT):
        contact(0.006, 0, -0.005, 0.315, 0.313)
        plate()
        syrup(True)
        with node("Dessert_custard"):
            flan()
            swirl(True)
            with pose((-0.0078, 0.0957, 0.004), rz(0.179) @ ry(-0.22)):
                fruit()
        spoon()
