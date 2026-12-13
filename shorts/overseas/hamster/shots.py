from props import *
from functools import lru_cache

DEPTH = 0.61


def view(target, width, elevation=0.2, angle=0, cy=806):
    cam = Camera(
        target,
        (sin(angle) * cos(elevation), -cos(angle) * cos(elevation), sin(elevation)),
        width,
    )
    cam.o = cam.o + cam.B[1] * (960 - cy) * width / 1080
    return cam


def photograph(s, cam, w, ss=None):
    im = s.render(
        cam, w, round(w * 16 / 9), ss=ss or (2 if w >= 1080 else 1), line=w * 0.00355
    )
    keep = []
    for j, f in enumerate(getattr(s, "faces3d", [])):
        xy = cam.project(f)
        keep.append(("face" + str(j), tuple(np.r_[xy.min(0), xy.max(0)])))
    return Captions(im, keep)


def overview(stage, t, u, w):
    s = Scene("day" if stage == 0 else "lamp")
    cage(
        s,
        stage,
        0.038 if stage == 0 else DEPTH,
        front=False,
        roof=stage > 0 or u > 0.68,
    )
    x = -0.048
    if stage == 0:
        for j in (-5, -4, -3, 3, 4, 5):
            s.cylinder(
                (j * 0.116, -0.395, 0.01),
                (j * 0.116, -0.395, 0.62),
                0.007,
                "bfd4ed",
                10,
            )
        z = 0.84 * (1 - ease(u, 0, 0.65))
        hamster(s, "stand", (x, -0.142, z), pi + 0.24, t, nod=0.11)
        if u < 0.64:
            hand(s, (x, -0.112, z + 0.02), 1 - ease(u, 0.4, 0.65), True)
        cam = view(
            (0, 0, 0.29 + 0.22 * (1 - ease(u, 0, 0.6))),
            1.86 - 0.33 * u,
            0.27 + 0.11 * (1 - u),
            -0.18 + 0.16 * u,
            843,
        )
    elif stage < 8:
        hamster(s, "stand", (-0.174, -0.119, 0), pi + 0.16, t, scale=0.61)
        cam = view((0, 0, 0.145), 1.97 - 0.13 * u, 0.293, 0.17 - 0.15 * u)
    else:
        hamster(s, "stand", (-0.464, -0.321, 0), pi + 0.41, t, scale=0.85, full=0.3)
        cam = view((0, 0, 0.13), 3.12 - 0.19 * u, 0.444 - 0.06 * u, -0.22 + 0.17 * u)
    return photograph(s, cam, w)


def hand(s, p, k, vertical=False):
    if k <= 0:
        return
    with at(s, p):
        skin = s.mat("ffbc93", "e7886b", 0.95, 30)
        if vertical:
            s.box(
                (0, 0.318, 1.017),
                (0.202, 0.169, 1.87),
                s.mat("4774c6", "345595", 0.99, 39),
                rx(-0.093),
            )
            s.box((0, 0.229, 0.134), (0.218, 0.166, 0.094), "5da2ee")
        else:
            s.box(
                (0, 0.674, 0.085),
                (0.241, 0.943, 0.121),
                s.mat("4774c6", "345595", 0.99, 39),
            )
        s.oval((0, 0.116, 0.077), (0.158, 0.166, 0.084), skin)
        for i in range(4):
            s.oval(
                ((i - 1.5) * 0.061, -0.016, -0.019),
                (0.036, 0.141, 0.027),
                skin,
                rx(-0.17),
            )
        s.oval(
            (0.133 + 0.09 * (1 - k), -0.013, 0.093),
            (0.046, 0.126, 0.049),
            skin,
            rz(0.17),
        )


def cut(t, u, w, dim=False):
    s = Scene("lamp")
    room(s, DEPTH)
    s.box((0, 0, -DEPTH - 0.023), (1.31, 0.8, 0.046), TEALBLUE)
    wheel(s, (0.317, 0.199, 0.015), SMALL, True)
    bars(s, 0.395, h=0.62)
    bottle(s, -0.532, 0.299)
    for i in (-1, 1):
        s.box((i * 0.622, 0, -0.295), (0.028, 0.83, 0.645), TEALBLUE)
    s.box((0, 0.215, -0.306), (1.24, 0.385, 0.61), s.mat("fff0d4", width=0.5, group=9))
    chips(s, 1.18, 0.24)

    # Distance to an S-shaped tunnel with a pantry and a sleeping chamber.
    def field(x, z):
        shaft = (
            np.hypot(x + 0.353 + 0.065 * np.sin(12 * z), z - np.clip(z, -0.35, 0.06))
            - 0.104
        )
        tunnel = (
            np.hypot(
                x - np.clip(x, -0.31, -0.202 + 0.61 * ease(u, 0, 0.79)),
                z + 0.359 - 0.038 * np.sin(11 * x),
            )
            - 0.147
        )
        room1 = np.hypot(x + 0.311, (z + 0.394) * 1.27) - 0.217
        room2 = np.hypot(x - 0.319, (z + 0.353) * 1.19) - 0.218 * ease(u, 0.55, 0.88)
        return (
            np.minimum.reduce([shaft, tunnel, room1, room2])
            + 0.004 * np.sin(69 * x + 13 * z)
            + 0.004 * np.cos(77 * z - 29 * x)
        )

    z, x = np.mgrid[-DEPTH:0:91j, -0.614:0.614:171j]
    f = field(x, z)
    sheet = np.stack([x, -0.27 + 0.269 * (1 - np.clip(f / 0.027 + 1, 0, 1)), z], -1)
    s.surface(
        sheet,
        s.mat("ffe8c5", "ebc093", 0, 9, 0.49, alt="8d503c", altshadow="653543"),
        False,
        mask=(-f).ravel(),
    )
    rng = np.random.default_rng(94)
    x, z = rng.uniform(-0.586, 0.586, 314), rng.uniform(-0.599, -0.008, 314)
    for j, (a, b, l) in enumerate(zip(x, z, field(x, z))):
        if l > 0.014:
            s.box(
                (a, -0.276, b),
                (0.038 + 0.014 * sin(j), 0.006, 0.014),
                s.mat(
                    ["fff9ea", "efc89e", "fff0d9"][j % 3],
                    width=0.13,
                    group=9,
                    cast=False,
                ),
                ry(j * 5.74),
            )
    for j in range(8):
        seed(s, (-0.343 + j * 0.014, -0.179, -0.527 + 0.017 * sin(j)), j)
    a = ease(u, 0.08, 0.85)
    p = (
        -0.30 + 0.61 * a,
        -0.137,
        -0.449 + 0.028 * sin(11 * (-0.3 + 0.61 * a)) - 0.051 * ease(u, 0.80, 1),
    )
    hamster(
        s,
        "dig" if u < 0.79 else "stand",
        p,
        -pi / 2 - (pi / 2 - 0.18) * ease(u, 0.69, 0.95),
        t,
        scale=0.68,
        nod=0.18,
    )
    for j in range(9):
        k = (j / 9 + t * 2) % 1
        if u < 0.79:
            s.box(
                (p[0] - 0.11 - 0.12 * k, -0.225, p[2] + 0.038 + 0.07 * sin(pi * k)),
                (0.024, 0.004, 0.015),
                "fff3d6",
                ry(17 * k),
            )
    cam = view((0, 0, -0.239), 1.475 - 0.121 * u, 0.012, 0, 782)
    c = photograph(s, cam, w)
    if dim:
        c.dimension((86, 614), (86, 1070), "6 in+", "15 cm+", (247, 707))
    return c


def track(
    t,
    u,
    w,
    mode="bend",
    r=SMALL,
    wire=False,
    slip=0,
    draw=True,
    empty=False,
    span=None,
    oblique=False,
    glass=False,
):
    s = Scene("cool" if mode in ("bend", "slip") else "lamp")
    room(s, DEPTH)
    if not glass:
        bars(s, 0.35, h=0.94)
    if oblique:
        s.box((0, 0.35, -0.061), (1.3, 0.045, 0.123), TEALBLUE)
    with at(s, (0, 0, -0.083 if oblique else 0)):
        paper(s, 1.4, 0.59, DEPTH)
    if oblique:
        s.box((0, 0.16, 0.001), (0.043, 0.038, 0.171), "526789")
    phase = -t * 2.53
    if mode == "slip":
        phase = 0.212
    wheel(s, (0, 0, 0.018), r, wire, phase, front=oblique and mode != "slip")
    if mode == "slip":
        # Cut away only the front segment nearest the slipping foot.
        arc = np.linspace(0.91, 2 * pi - 0.08, 104)
        s.line(
            np.stack(
                [
                    (r + 0.012) * np.sin(arc),
                    arc * 0 - 0.14,
                    0.018 + r - (r + 0.012) * np.cos(arc),
                ],
                -1,
            ),
            0.012,
            s.mat(CORAL, "c63454", 0.8, 15),
        )
    if not empty:
        hamster(s, mode, (0, 0, 0.018), -pi / 2, t, radius=r, slip=slip)
    cam = view(
        (0, 0, 0.193),
        span or (0.676 - 0.051 * u if r == SMALL else 0.826 - 0.088 * u),
        (-0.07 if mode == "slip" else 0.19) if oblique else 0.026,
        -0.146 if oblique else 0,
        782 if oblique else 833,
    )
    c = photograph(s, cam, w)
    if draw:
        x = np.linspace(-0.169, 0.086, 42)
        z = 0.255 + (0.069 * ((x + 0.046) / 0.13) ** 2 if mode == "bend" else x * 0)
        points = cam.project(np.stack([x, x * 0 - 0.125, z], -1))
        for size, col in [(19, "#532032"), (12, "#ff4535")]:
            c.stroke(points, size, col)
    return c


def den(t, u, w, lid=1, occupied=True):
    s = Scene("day")
    room(s, DEPTH, True)
    paper(s, 1.38, 0.9, DEPTH)
    hide(s, (0, 0, 0), lid)
    tube(s, (-0.535, 0.01, 0))
    if occupied:
        for i in range(10):
            seed(s, (0.065 + 0.024 * i, 0.15 + 0.058 * sin(i * 4), 0.012), i)
        hamster(s, "sleep", (-0.212, 0.059, 0.003), pi - 0.79, t, scale=0.82, nod=0.62)
    cam = view(
        (-0.04, 0, 0.132), 1.24 - 0.212 * u, 0.46 + 0.80 * lid, -0.33 + 0.33 * lid, 824
    )
    return photograph(s, cam, w)


def plan(t, u, w):
    s = Scene("study")
    s.box((0, 0, -1), (10, 10, 0.05), s.mat("174c76", width=0, lit=1))
    grid = s.mat("2c628b", width=0, lit=1)
    for i in range(-17, 18):
        for j in range(2):
            s.box(
                (i * 0.167 * j, i * 0.167 * (1 - j), -0.965),
                (0.003 if j else 6, 6 if j else 0.003, 0.003),
                grid,
            )
    with at(s, (-0.544, 0, 0), size=1):
        paper(s, 1.24, 0.79, 0.031)
        for i in (-1, 1):
            s.box((0.62 * i, 0, 0.02), (0.039, 0.82, 0.045), TEALBLUE)
            s.box((0, 0.39 * i, 0.02), (1.26, 0.039, 0.045), TEALBLUE)
        wheel(s, (0.215, 0.192, 0.02), BIG)
        dish(s, (0.145, -0.211, 0), 0.154, "sand")
        dish(s, (0.459, -0.214, 0))
        bottle(s, -0.532, 0.299)
        stick(s, (-0.265, -0.308, 0), 0.27, 0.185, 0.023)
        with at(s, (-0.489, -0.283, 0), size=0.56):
            tube(s, (0, 0, 0), 0.61)
        with at(s, (-0.392, 0.14, 0), size=0.51):
            hide(s, (0, 0, 0))
        hamster(s, "stand", (-0.161, -0.126, 0.003), pi + 0.1, t, scale=0.59, nod=0.32)
    cam = view((0, 0, 0), 2.958, pi / 2, 0, 858)
    c = photograph(s, cam, w)
    a = cam.project(
        [
            [-1.25, -0.625, 0],
            [-1.25, 0.625, 0],
            [1.25, 0.625, 0],
            [1.25, -0.625, 0],
            [-1.25, -0.625, 0],
        ]
    )
    k = 4 * ease(u, 0.015, 0.45)
    for i in range(4):
        if k > i:
            c.stroke([a[i], a[i] + (a[i + 1] - a[i]) * min(1, k - i)], 12, "#ffd032")
    if u > 0.34:
        c.label("100 x 50 cm", "inch", (540, 465), (u - 0.34) * 220)
        if u > 0.677:
            c.label("40 x 20 in", "cm", (540, 534), (u - 0.677) * 220)
        if u > 0.483:
            delta = 42 * (1 - ease(u, 0.483, 0.594))
            for x0, x1 in [(480 - delta, 119), (600 + delta, 958)]:
                c.arrow((x0, 1161), (x1, 1161), 11)
            for y0, y1 in [(821, 638), (894, 1072)]:
                c.arrow((1037, y0), (1037, y1), 10)
    return c


def compare(t, u, w):
    a = track(t, u, w, span=0.93)
    b = track(t, u, w, "run", BIG, span=0.93)
    # Matched scale, matched baseline. Keep the curved guide visible above.
    im = b.image.copy()
    divider = round(813 * w / 1080)
    offset = round(266 * w / 1080)
    im.paste(a.image.crop((0, offset, w, divider + offset)), (0, 0))
    shift = round(149 * w / 1080)
    im.paste(b.image.crop((0, divider - shift, w, im.height - shift)), (0, divider))
    keep = []
    for src, dy in [(a, -266), (b, 149)]:
        for name, box in src.keep:
            keep.append((name, tuple(np.array(box) + [0, dy, 0, dy])))
    c = Captions(im, keep)
    c.stroke([(0, 813), (1080, 813)], 10, "#ffffff")
    return c


def ball(c, center, r):
    """Empty acrylic sphere. Show the seam, vent slots and reflected lamp."""
    v = np.asarray(center)
    layer = Image.new("RGBA", c.image.size)
    d = ImageDraw.Draw(layer)
    d.ellipse(tuple(np.r_[v - r, v + r] * c.scale), fill=(115, 215, 253, 92))
    c.image.paste(layer, (0, 0), layer)
    a = np.linspace(0, 2 * pi, 120)
    ring = np.stack([np.cos(a), np.sin(a)], 1)
    for k, line, ink in [
        (1, 18, "#243758"),
        (0.985, 10, "#a6eeff"),
        (0.42, 10, "#316696"),
        (0.386, 7, "#adf6ff"),
    ]:
        c.stroke(v + r * k * ring, line, ink)
    c.stroke(v + ring * [0.63 * r, 0.97 * r], 9, "#2674a7")
    for j in range(8):
        b = j * pi / 4 + 0.2
        c.stroke([v + r * a * vec(cos(b), sin(b)) for a in (0.73, 0.88)], 14, "#215279")
    c.stroke(v + ring[66:79] * 0.9 * r, 23, "#ffffff")
    c.stroke(v + ring[80:83] * 0.9 * r, 20, "#ffffff")


def stop(c, x, y, r):
    for width, col in [(39, "#fff7eb"), (26, "#f43e3b")]:
        for i in (-1, 1):
            c.stroke([(x - r, y - i * r), (x + r, y + i * r)], width, col)
