"""Three independently switchable signal heads and the closed end of the T."""

from geometry import (
    LANE,
    RAIL,
    V,
    Y,
    add,
    bez,
    box,
    circle,
    cv2,
    cyl,
    lathe,
    mat,
    math,
    node,
    noise,
    np,
    pi,
    pic,
    pose,
    rx,
    ry,
    surface,
    torus,
    tube,
    unit,
)


def signal_lenses():
    # Two optical layers in one map. White LED cores and a dim recessed honeycomb.
    disk = np.zeros((384, 384, 3), np.uint8) + 43
    for j in range(-12, 13):
        for i in range(-12, 13):
            x, y = 192 + 16 * i + (j % 2) * 8, 192 + j * 14
            cv2.circle(disk, (x, y), 7, (102,) * 3, -1, cv2.LINE_AA)
            cv2.circle(disk, (x, y), 5, (248,) * 3, -1, cv2.LINE_AA)
            cv2.circle(disk, (x - 1, y - 1), 2, (255,) * 3, -1, cv2.LINE_AA)
    pic("LED cells", disk, 97)
    mat("Head shell", "434b50", 0.49, 0.38)
    mat("Hood", "24282b", 0.43, 0.31, both=True)
    for name, colour in [("green", "04fdba"), ("yellow", "ffb504"), ("red", "fe1003")]:
        mat(
            "Lens " + name,
            "29323b",
            0.34,
            0.16,
            diff="LED cells",
            em=colour,
            glow=4.3 if name == "red" else 0,
            ao=0,
        )


def signal(name, x, z, angle, arm):
    # +Z faces traffic in this local frame. Green is on the viewer's left.
    with node(name, (x, 0, z), ry(angle)):
        cyl("Cement", 0, 0.101, 0, 0.238, 0.219, 20)
        lathe(
            "Zinc", 0, 0, 0, [(0.156, 0.14), (0.138, 0.56), (0.114, 4.35), (0.087, 6.19), (0, 6.2)], 20
        )
        for y in [0.22, 0.49, 1.14, 1.66, 4.58, 5.03, 5.64, 6.15]:
            cyl("Grate", 0, y, 0, 0.17 - 0.009 * y, 0.065, 18)
        for y in [0.78, 0.91, 1.04]:
            cyl("Rail", 0, y, 0, 0.143, 0.071, 20)
        box("Head shell", 0, 1.39, 0.127, 0.225, 0.435, 0.123, 0.019)
        box("Zinc", 0, 1.4, 0.194, 0.2, 0.408, 0.013)
        tube("Zinc", [(0, 5.03, 0), (arm, 5.03, 0)], 0.073, 14)
        tube("Zinc", [(0, 5.64, 0), (arm, 5.64, 0)], 0.043, 12)
        tube("Grate", [(0, 4.58, 0), (arm * 0.51, 5.03, 0)], 0.041, 12)
        s = math.copysign(1, arm)
        mid = arm - s * 0.699
        for i in range(7):
            cyl("Black", (arm - s * 1.24) * i / 6, 5.03, 0, 0.08, 0.014, 10)
        tube(
            "Rubber",
            bez((mid, 5.05, 0.029), (mid - 0.182, 4.59, 0.126), (mid - 0.271, 5.32, 0.15)),
            0.017,
            7,
        )
        with pose((mid, 5.337, 0.186)):
            for a in [-1, 1]:
                box("Zinc", a * 0.433, 0, -0.153, 0.073, 0.728, 0.064, 0.01)
                for h in [-0.196, 0.196]:
                    box("Grate", a * 0.433, h, -0.111, 0.091, 0.066, 0.165)
                    tube("Zinc", [(a * 0.433, h, 0.081), (a * 0.433, h, 0.092)], 0.014, 6)
            box("Head shell", 0, 0, 0, 1.287, 0.486, 0.144, 0.064)
            box("Rubber", 0, 0, 0.069, 1.227, 0.439, 0.029, 0.014)
            for i, color in enumerate(["green", "yellow", "red"]):
                a = (i - 1) * 0.402
                with pose((a, 0, 0.097), rx(pi / 2)):
                    cyl("Black", 0, 0, 0, 0.19, 0.069, 36)
                    torus("Head shell", 0, 0.038, 0, 0.168, 0.016, 40, 7)
                    ring = circle(52)[:52]
                    pts = ring * 0.152 + Y * 0.047
                    f = [[0, k + 1, (k + 1) % 52 + 1] for k in range(52)]
                    add(
                        "Lens " + color,
                        np.vstack([Y * 0.056, pts]),
                        np.vstack([Y, unit(ring * 0.16 + Y)]),
                        f,
                        np.vstack([[0.5, 0.5], ring[:, [0, 2]] * 0.498 + 0.5]),
                    )
                    # Rolled visor with a scalloped edge below the horizontal.
                    theta = np.linspace(-1.803, 1.803, 33)
                    q = np.stack([np.sin(theta), theta * 0, -np.cos(theta)], 1)
                    rim = q * 0.177 + (np.clip(np.cos(theta) * 0.157 + 0.12, 0.068, 0.265))[:, None] * Y
                    surface("Hood", [q * 0.175 + Y * 0.015, rim])
                    tube("Head shell", rim, 0.0048, 5)
                    for t in [-1, 1]:
                        tube("Zinc", [(t * 0.137, 0.029, 0.119), (t * 0.137, 0.044, 0.119)], 0.007, 6)


def barrier():
    # A folded W strip. Extra sampling within 1.5 m of the impact keeps the rolling crease smooth.
    g = np.random.default_rng(226)
    patina = (
        231
        + 6 * noise(g, 1024, 256, 6, 64)
        + 7 * noise(g, 1024, 256, 1)
        + 5 * noise(g, 1024, 256, 67, 6)
    )
    mat(
        "Rail enamel",
        diff=pic("Off white", np.stack([patina, patina, patina - 7], 2)),
        rough=0.375,
        metal=0.23,
        coat=0.18,
        both=True,
        tile=1.94,
    )
    mat("Washer", "babbbc", 0.37, 0.66)
    with node("BarrierFoot"):
        box("Cement", 0, 0.002, 8.238, 148, 0.195, 0.471, step=4)
        box("Cement", 0, -0.04, 7.877, 148, 0.1, 0.28, step=4, c=0.72)
        for i in range(-19, 20):
            x = LANE + 1.5 + 3 * i
            cyl("Rail", x, 0.382, RAIL + 0.217, 0.073, 0.747, 14)
            cyl("Rail", x, 0.753, RAIL + 0.217, 0.077, 0.026, 14)
            cyl("Zinc", x, 0.122, RAIL + 0.217, 0.092, 0.041, 14)
            box("Grate", x, 0.581, RAIL + 0.147, 0.132, 0.16, 0.153)
            if i % 2 == 0:
                cyl("Zinc", x, 0.802, RAIL + 0.209, 0.021, 0.154, 10)
                tube("Rail", [(x, 0.874, RAIL + 0.225), (x, 0.874, RAIL + 0.142)], 0.065, 16)
                tube("Stud", [(x, 0.874, RAIL + 0.143), (x, 0.874, RAIL + 0.126)], 0.052, 20)
    with node("WBeam", (LANE, 0, RAIL)):
        section = V(
            [
                (0.398, 0.103),
                (0.404, 0.094),
                (0.441, 0.019),
                (0.453, 0.004),
                (0.471, 0),
                (0.485, 0.005),
                (0.499, 0.017),
                (0.554, 0.076),
                (0.566, 0.082),
                (0.581, 0.082),
                (0.593, 0.074),
                (0.651, 0.011),
                (0.664, 0.002),
                (0.681, 0),
                (0.692, 0.004),
                (0.707, 0.02),
                (0.742, 0.093),
                (0.75, 0.111),
            ]
        )
        for j in range(-18, 20):
            center = j * 3
            u = np.linspace(center - 1.5, center + 1.5, 161 if j == 0 else 4)
            p = V([[[x, y, z] for x in u] for y, z in section])
            tint = np.interp(
                section[:, 0],
                [0.398, 0.453, 0.551, 0.58, 0.664, 0.75],
                [0.67, 0.92, 0.62, 0.72, 0.98, 0.85],
            )
            col = np.broadcast_to(tint[:, None, None], p.shape)
            surface("Rail enamel", p, rev=True, c=col)
            # Lapped ends and hardware are outside the moving zone.
            x = center + 1.5
            surface(
                "Rail enamel",
                V([[[x + t, y, z - 0.003] for t in [-0.08, 0.08]] for y, z in section]),
                rev=True,
            )
            for y in [0.471, 0.677]:
                for k in [-1, 1]:
                    a = x + 0.049 * k
                    tube("Washer", [(a, y, 0), (a, y, -0.011)], 0.022, 12)
                    tube("Rail", [(a, y, -0.01), (a, y, -0.024)], 0.014, 6)


def junction():
    signal_lenses()
    signal("Downhill", 5.29, 8.934, pi, 4.25)
    signal("FromLeft", -6.11, 8.825, pi * 0.5, 3.79)
    signal("FromRight", 6.31, -0.642, -pi * 0.5, 3.42)
    barrier()
