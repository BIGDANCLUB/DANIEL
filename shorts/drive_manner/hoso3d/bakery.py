"""A scalloped tear through raised dough and its thin, dripping chocolate shell."""

from common import (
    Image,
    ImageDraw,
    Random,
    V,
    Y,
    box,
    cos,
    cyl,
    ell,
    ink,
    mat,
    node,
    np,
    pi,
    pose,
    rgb,
    rx,
    ry,
    sin,
    surface,
    tau,
    teal,
    unit,
)
from PIL import ImageFilter


def texture_set():
    rng = np.random.default_rng(786)
    for m, c in [("Fried dough", [255, 226, 183]), ("Torn crumb", [255, 218, 157])]:
        a = rng.normal(0, 13, (512, 512))
        im = Image.fromarray((a[..., None] + V(c)).clip(0, 255).astype("uint8"))
        d = ImageDraw.Draw(im, "RGBA")
        for x, y, r in rng.uniform(0, 1, (6100, 3)):
            x *= 512
            y *= 512
            r = 0.5 + r**6 * (5 if m == "Torn crumb" else 2.5)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 190, 120))
            d.ellipse((x - r, y - r, x + r, y + 0.5 * r), fill=(121, 57, 15, round(80 + 10 * r)))
        ink(m, im, rough=0.86)
    mat("Ganache", "50221b", rough=0.265, coat=0.25, cr=0.18)
    mat("Jimmies", rough=0.37, coat=0.12)
    mat("Icing sugar", "fffbec", 0.83)
    mat("Folding board", "ffedcd", 0.79)
    im = Image.new("RGB", (960, 960), "#fff5db")
    d = ImageDraw.Draw(im)
    for i in range(6):
        for j in range(6):
            x, y = i * 160 + 80, j * 160 + 80
            d.ellipse(
                (x - 54, y - 54, x + 54, y + 54),
                outline=["#55aea2", "#ea7351", "#ffc655"][(i + j * 2) % 3],
                width=28,
            )
            for a in range(5):
                t = a * tau / 5 + i
                p = x + 40 * sin(t), y + 40 * cos(t)
                d.line((p, (p[0] + 10 * cos(t), p[1] - 10 * sin(t))), fill="#fff3ce", width=6)
    ink("Ring print", im, rough=0.76, tile=0.153)
    im = Image.new("RGB", (1500, 1000), "#fffaf0")
    d = ImageDraw.Draw(im, "RGBA")
    for x in [250, 750, 1250]:
        for y in [250, 750]:
            d.ellipse((x - 160, y - 159, x + 160, y + 161), outline=(175, 105, 29, 53), width=77)
    im = im.filter(ImageFilter.GaussianBlur(19))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, 1500, 50):
        d.line((x, 0, x, 1000), fill=(188, 100, 38, 37), width=8)
    for y in range(0, 1000, 50):
        d.line((0, y, 1500, y), fill=(188, 100, 38, 37), width=8)
    ink("Baking paper", im, rough=0.77, both=True)


def pastry(bitten):
    R = Random(288 if bitten else 928)

    def edge(u, v):
        # Tooth marks are continuous from the underside to the glaze.
        return (
            pi
            - (
                0.43
                + 0.071 * (1 - u * u - v * v)
                + 0.032 * np.cos(11 * u + v)
                + 0.043 * np.sin(5 * u)
                + 0.095 * u
            )
            if bitten
            else pi
        )

    def point(a, u, v, coat=0):
        r = 0.02662 + 0.01535 * u + 0.00029 * np.cos(5 * a + v) + 0.00019 * np.sin(8 * a - 2 * u)
        y = 0.0149 * v * (1 + 0.026 * np.cos(6 * a - 0.3)) + 0.00021 * np.sin(7 * a + u)
        return np.stack(
            [(r + coat * u) * np.sin(a), np.maximum(-0.01435, y + coat * v), (r + coat * u) * np.cos(a)], -1
        )

    def icing(a):
        drips = 0.43 + 0.069 * np.cos(a * 13) + 0.05 * np.sin(a * 23)
        for pos, w, depth in [
            (-2.13, 0.08, 0.44),
            (-1.48, 0.14, 0.55),
            (-0.87, 0.1, 0.24),
            (-0.35, 0.087, 0.66),
            (0.28, 0.11, 0.42),
            (0.81, 0.079, 0.25),
            (1.12, 0.14, 0.51),
            (2.18, 0.136, 0.54),
            (2.88, 0.08, 0.5),
        ]:
            drips -= depth * np.exp(-(((a - pos) / w) ** 2))
        return drips

    def coat(a, q):
        return 0.00118 + 0.00013 * np.sin(11 * a + 4 * q) + 0.00013 * np.cos(17 * a - 5 * q)

    # Dark toast at the shoulders with a lighter proof line around the belly.
    i, q = np.meshgrid(np.linspace(-1, 1, 193), np.linspace(-pi, pi, 65))
    u, v = np.cos(q), np.sin(q)
    a = i * edge(u, v)
    ts = 0.23 + 0.69 * np.exp(-(((v + 0.04 + 0.05 * np.sin(9 * a)) / 0.22) ** 2))
    tint = rgb("cd671d") + (rgb("ffcd75") - rgb("cd671d")) * ts[..., None]
    surface("Fried dough", point(a, u, v), np.stack([i * 2, q / tau], -1), c=tint, loop=not bitten)
    if bitten:
        for side in [-1, 1]:
            t, r = np.meshgrid(np.linspace(-pi, pi, 65), np.linspace(1, 0, 19))
            u, v = r * np.cos(t), r * np.sin(t)
            a = side * edge(u, v)
            a += np.random.default_rng(33 + side).uniform(-0.017, 0.017, a.shape) * np.sin(pi * r)
            surface("Torn crumb", point(a, u, v), np.stack([u, v], -1) * 0.5 + 0.5, rev=side > 0, loop=True)
    i, t = np.meshgrid(
        np.linspace(-1, 1, 193), np.r_[0, 0.004, 0.013, np.linspace(0.033, 0.967, 34), 0.987, 0.996, 1]
    )
    a = i * (pi - 0.44 if bitten else pi)
    q = (1 - t) * icing(a) + t * (2.74 + 0.137 * np.cos(8 * a))
    u, v = np.cos(q), np.sin(q)
    a = i * edge(u, v)
    thickness = coat(a, q) * np.interp(
        t, [0, 0.004, 0.013, 0.033, 0.967, 0.987, 0.996, 1], [-0.12, 0.45, 0.84, 1, 1, 0.84, 0.45, -0.12]
    )
    glaze = point(a, u, v, thickness)
    surface("Ganache", glaze, loop=not bitten)
    if bitten:
        for j in [0, -1]:
            surface("Ganache", [glaze[:, j], point(a[:, j], u[:, j], v[:, j], -0.00018)], rev=j != 0)
    # Sugar rods follow the local tangents and bed slightly into the coating.
    centers = []
    for _ in range(350):
        a = R.uniform(-2.51, 2.51) if bitten else R.uniform(-pi, pi)
        q = R.uniform(max(0.44, icing(a) + 0.17), 2.49)
        u, v = cos(q), sin(q)
        if bitten:
            a = a / (pi - 0.44) * edge(u, v)
            if (edge(u, v) - abs(a)) * (0.02625 + 0.01535 * u) < 0.0026:
                continue
        p = point(a, u, v, coat(a, q) + 0.00041)
        if any(np.linalg.norm(p - c) < 0.00445 for c in centers):
            continue
        centers.append(p)
        ang = R.random() * pi
        along = V([cos(a), 0, -sin(a)]) * cos(ang) + V([-v * sin(a), u, -v * cos(a)]) * sin(ang)
        color = R.choice(["fff4bf", "ea5460", "ff9ec4", "63dbda", "ffd447", "fffbde", "87c862"])
        with pose(
            p, np.stack([unit(np.cross(along, Y)), along, unit(np.cross(np.cross(along, Y), along))], axis=1)
        ):
            cyl("Jimmies", 0, 0, 0, 0.00067, R.uniform(0.0028, 0.0041), 8, color, b=0.00045)
        if len(centers) >= 103:
            break


def carton():
    box("Folding board", 0, 0.0008, 0, 0.296, 0.0016, 0.196, 0.00056)
    for s in [-1, 1]:
        box("Ring print", s * 0.147, 0.0265, 0, 0.002, 0.052, 0.195, 0.00045, step=0.024)
        box("Ring print", 0, 0.0265, s * 0.097, 0.292, 0.052, 0.002, 0.00045, step=0.024)
        box("Folding board", s * 0.1455, 0.0265, 0, 0.001, 0.052, 0.192, 0.00036, step=0.021)
        box("Folding board", 0, 0.026, s * 0.0955, 0.29, 0.051, 0.001, 0.00035, step=0.021)
        box("Enamel", 0, 0.008, s * 0.0981, 0.293, 0.008, 0.0005, 0.0002, teal)
        box("Folding board", s * 0.147, 0.0525, 0, 0.0022, 0.001, 0.195, 0.00033)
    # Folded lid, dust flaps and tuck-in lip.
    with pose((0, 0.052, -0.097), rx(-0.51)):
        box("Folding board", 0, 0.099, 0, 0.296, 0.199, 0.0018, 0.00064, step=0.014)
        box("Ring print", 0, 0.099, -0.001, 0.296, 0.199, 0.0007, 0.00024)
        for s in [-1, 1]:
            with pose((s * 0.147, 0.103, 0), ry(s * 0.18)):
                box("Folding board", 0, 0, 0.014, 0.0017, 0.17, 0.029, 0.0006, step=0.014)
        with pose((0, 0.198, 0), rx(0.91)):
            box("Ring print", 0, 0.013, 0, 0.27, 0.026, 0.0017, 0.0006, step=0.016)
        box("Enamel", 0, 0.194, 0.001, 0.294, 0.005, 0.0004, 0.00016, teal)
    # Fluted edges stop inside the walls.
    x, z = np.meshgrid(np.linspace(-1, 1, 105), np.linspace(1, -1, 77))
    y = (
        0.00197
        + 0.00026 * np.sin(x * 28 + z * 2) * np.cos(z * 19)
        + (0.013 + 0.003 * np.sin(24 * x + 29 * z)) * (x**28 + z**26)
    )
    surface(
        "Baking paper", np.stack([x * 0.144, y, z * 0.094], -1), np.stack([x * 0.5 + 0.5, z * 0.5 + 0.5], -1)
    )
    with pose((0.094, 0.01661, -0.046)):
        pastry(False)
    R = Random(6)
    for i in range(364):
        x, z = R.choice([(-0.094, -0.046), (-0.094, 0.046), (0, 0.046), (0, -0.046), (0.094, 0.046)])
        a = R.random() * tau
        rad = R.gauss(0.028, 0.0064)
        x += sin(a) * rad
        z += cos(a) * rad
        y = (
            0.00197
            + 0.00026 * sin(x / 0.144 * 28 + z / 0.094 * 2) * cos(z / 0.094 * 19)
            + (0.013 + 0.003 * sin(24 * x / 0.144 + 29 * z / 0.094)) * ((x / 0.144) ** 28 + (z / 0.094) ** 26)
        )
        r = R.uniform(0.0004, 0.00138)
        with pose((x, y + r * 0.34, z), ry(a) @ rx(0.26)):
            if i % 6:
                box("Icing sugar", 0, 0, 0, r * 1.27, r, r * 1.1, 0.00017)
            else:
                ell("Clay", 0, 0, 0, r * 1.48, r, r, 7, 4, R.choice(["c27236", "9f5233", "e49b49"]))


def donuts():
    texture_set()
    with node("Box"):
        carton()
    with node("Bitten", (-0.218, 0.01435, 0)):
        pastry(True)
    with node("Dropped", (0.218, 0.01435, 0)):
        pass
