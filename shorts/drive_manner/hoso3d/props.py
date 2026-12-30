"""Close-up props, printed faces drawn specifically for DM-020."""

from common import (
    Image,
    ImageDraw,
    Random,
    V,
    Z,
    beam,
    bez,
    box,
    cyl,
    disc,
    ell,
    font,
    ink,
    lathe,
    mat,
    node,
    np,
    pi,
    pose,
    ring,
    rx,
    ry,
    rz,
    smooth_profile,
    surface,
    tau,
    torus,
    tube,
    unit,
)


def tag():
    im = Image.new("RGB", (750, 1200), "#fffcf6")
    d = ImageDraw.Draw(im)
    red = "#d42628"
    d.rounded_rectangle((50, 241, 700, 531), radius=25, fill=red)
    d.text((375, 376), "SALE", font=font(224, "Black"), anchor="mm", fill="#fffdf7")
    d.text((374, 720), "¥980", font=font(255, "Black"), anchor="mm", fill="#191a21")
    for i in range(17):
        d.line((56 + i * 39, 916, 76 + i * 39, 916), fill="#a89684", width=4)
    R = Random(12)
    x = 147
    # Decorative strokes only, no encoded identifier.
    while x < 592:
        w = R.choice([3, 5, 9, 13])
        d.rectangle((x, 978, x + w, 1117), fill="#4a413a")
        x += w + R.choice([4, 6, 10])
    ink("Sale print", im, True, rough=0.78, ao=0.48)
    mat("Twine", "a9764b", 0.93)
    with node("Tag"):
        # Radial strips between a real punched hole and the clipped edge of the card.
        with pose((0, -0.074, 0)):
            corners = V(
                [
                    (-0.025, -0.04),
                    (0.025, -0.04),
                    (0.025, 0.033),
                    (0.018, 0.04),
                    (-0.018, 0.04),
                    (-0.025, 0.033),
                ]
            )
            outer = []
            for a, b in zip(corners, np.roll(corners, -1, 0)):
                outer.extend(np.linspace(a, b, 16, endpoint=False))
            outer = V(outer + [outer[0]])
            center = V([0, 0.031])
            inner = center + unit(outer - center) * 0.0028
            front = 0.00044

            def loop(q, z):
                return np.column_stack([q, np.full(len(q), z)])

            for s in [-1, 1]:
                q = np.linspace(loop(outer * 0.998, s * front), loop(inner, s * front), 18)
                surface("Sale print" if s == 1 else "Paper", q, q[:, :, :2] / [0.05, -0.08] + 0.5, rev=s < 0)
            for edge, back in [(outer, False), (inner, True)]:
                q = V(
                    [
                        loop(edge * 0.998, -front),
                        loop(edge, -0.00031),
                        loop(edge, 0.00031),
                        loop(edge * 0.998, front),
                    ]
                )
                surface("Paper", q, c="f3e5d7", loop=True, rev=back)
            for s in [-1, 1]:
                ring("Clay", 0, 0.031, 0.00044 * s, 0.00337, 0.00067, "d0ac78")
        path = bez((0, -0.0008, 0), (-0.008, -0.015, 0.001), (-0.001, -0.025, 0.003), (0, -0.041, 0.002), k=24)
        tube(
            "Twine",
            np.vstack(
                [
                    path,
                    bez(path[-1], (0, -0.045, 0.0018), (0, -0.045, -0.0018), (0, -0.041, -0.002))[1:],
                    bez(
                        (0, -0.041, -0.002),
                        (0.002, -0.026, -0.003),
                        (0.008, -0.012, -0.001),
                        (0, -0.0008, 0),
                        k=24,
                    )[1:],
                ]
            ),
            0.00064,
            10,
            flute=0.095,
            teeth=3,
            twist=15,
        )
        ell("Twine", 0, -0.0014, 0, 0.00165, 0.0014, 0.00135)
        for j in range(3):
            torus("Twine", 0, -0.004 - j * 0.0008, 0, 0.00188, 0.00051, 18, 6)


def ticket():
    R = Random(38)
    inkBlue = "#296592"
    im = Image.new("RGB", (1184, 1680), "#8bccf2")
    d = ImageDraw.Draw(im)

    def stripes(x, y, w, n=1, h=5):
        for i in range(n):
            t = x
            while t < x + w - 10:
                ln = R.randrange(14, 55)
                d.rectangle((t, y, min(t + ln, x + w), y + h), fill=inkBlue)
                t += ln + R.randint(6, 20)
            y += h + 12

    def frame(x, y, w, h):
        d.rectangle((x, y, x + w, y + h), outline=inkBlue, width=3)

    stripes(64, 72, 202, 2)
    stripes(876, 73, 238, 2)
    stripes(311, 154, 562, 1, 11)
    d.line((304, 190, 880, 190), fill=inkBlue, width=3)
    for i in range(6):
        y = 254 + i * 100
        frame(64, y, 1056, 100)
        for x in [234, 678, 813]:
            d.line((x, y, x, y + 100), fill=inkBlue, width=3)
        stripes(92, y + 45, 116)
        stripes(697, y + 45, 91)
        stripes(263, y + 48, R.randint(174, 340), 1, 7)
        if i % 2:
            stripes(848, y + 49, 192)
    stripes(70, 889, 938, 2)
    frame(64, 967, 1056, 209)
    for i in range(3):
        for j in range(4):
            x, y = 88 + 260 * j, 993 + 65 * i
            frame(x, y, 21, 21)
            stripes(x + 34, y + 9, 181)
    frame(64, 1221, 1056, 187)
    d.line((701, 1221, 701, 1408), fill=inkBlue, width=3)
    stripes(93, 1257, 552, 3)
    stripes(732, 1253, 190)
    for i in range(4):
        stripes(70, 1467 + i * 29, R.randint(708, 1030), 1, 4)
    ink("Blue ruling", im, True, rough=0.89)
    with node("Ticket"):
        u, v = np.meshgrid(np.linspace(-0.5, 0.5, 47), np.linspace(-0.5, 0.5, 71))
        z = 0.013 * u * u - 0.009 * v * v + 0.014 * u * v + 0.0008 * np.sin(v * 8 + u * 1.5)
        p = np.stack([u * 0.14792, v * 0.20992, z], 2)
        surface("Blue ruling", p + 0.00013 * Z, np.stack([u + 0.5, 0.5 - v], 2))
        surface("Paper", p - 0.00013 * Z, c="8bccf2", rev=True)
        for edge in [p[0], p[:, -1], p[-1, ::-1], p[::-1, 0]]:
            surface(
                "Paper",
                [
                    edge - 0.00013 * Z,
                    edge - 0.00007 * Z + unit(np.mean(edge, 0)) * 0.00004,
                    edge + 0.00007 * Z + unit(np.mean(edge, 0)) * 0.00004,
                    edge + 0.00013 * Z,
                ],
                c="8dbddb",
            )


def speaker():
    mat("Porcelain horn", "f5f4eb", 0.33, 0.09, coat=0.14)
    mat("Reflector", "efeee5", 0.43)
    mat("Marine alloy", "929d9f", 0.46, 0.66)
    mat("Sealing strip", "435257", 0.62)
    with node("Bracket"):
        box("Sealing strip", 0, -0.052, 0.002, 0.143, 0.167, 0.004, 0.0017)
        box("Marine alloy", 0, -0.052, 0.008, 0.149, 0.172, 0.012, 0.004)
        for s in [-1, 1]:
            for y in [0.009, -0.114]:
                disc("Nickel", 0.055 * s, y, 0.015, 0.012, 0.003)
                disc("Powder coat", 0.055 * s, y, 0.02, 0.008, 0.008, "889295", 6)
            # Two folded cheek pieces straddle the compression driver.
            x = s * 0.074
            beam("Marine alloy", (x, -0.096, 0.013), (x, 0, 0.129), 0.009, 0.041, 0.003)
            beam("Marine alloy", (x, -0.029, 0.009), (x, 0, 0.129), 0.009, 0.035, 0.003)
            with pose((s * 0.073, 0, 0.129), rz(-s * pi / 2)):
                cyl("Marine alloy", 0, 0, 0, 0.022, 0.017, 32, b=0.002)
                cyl("Sealing strip", 0, 0.01, 0, 0.016, 0.004, 32, b=0.001)
                cyl("Nickel", 0, 0.015, 0, 0.012, 0.009, 6, b=0.0012)
        tube(
            "Rubber",
            bez(
                (0, -0.031, 0.062),
                (0.003, -0.158, 0.064),
                (-0.023, -0.165, 0.023),
                (-0.021, -0.144, 0.003),
                k=26,
            ),
            0.0038,
            10,
        )
        disc("Sealing strip", -0.021, -0.144, 0.003, 0.009, 0.006)
        with pose((0, 0, 0.127), rx(pi / 2)):
            lathe(
                "Porcelain horn",
                0,
                0,
                0,
                [
                    (0, -0.075),
                    (0.046, -0.075),
                    (0.057, -0.071),
                    (0.063, -0.061),
                    (0.067, -0.013),
                    (0.067, 0.028),
                    (0.061, 0.038),
                    (0.047, 0.043),
                ],
                64,
            )
            for y in [-0.012, 0.022]:
                torus("Porcelain horn", 0, y, 0, 0.066, 0.0026, 56, 8)
            torus("Sealing strip", 0, 0.005, 0, 0.066, 0.0014, 56, 8)
            cyl("Sealing strip", 0, 0.052, 0, 0.047, 0.033, 48, b=0.003)
    with node("Horn", (0, 0, 0.18)):
        with pose(r=rx(pi / 2)):
            # Separate outer flare and concave return, rolled weather lip and phase plug.
            prof = [
                (0.045, -0.008),
                (0.049, -0.004),
                (0.049, 0.014),
                (0.054, 0.034),
                (0.064, 0.056),
                (0.081, 0.08),
                (0.108, 0.109),
                (0.151, 0.138),
                (0.156, 0.14),
            ]
            lathe("Porcelain horn", 0, 0, 0, smooth_profile(prof), 88)
            torus("Porcelain horn", 0, 0.142, 0, 0.154, 0.006, 88, 14)
            lathe(
                "Reflector",
                0,
                0,
                0,
                smooth_profile(
                    [
                        (0.151, 0.145),
                        (0.111, 0.121),
                        (0.078, 0.091),
                        (0.059, 0.065),
                        (0.043, 0.029),
                        (0.041, 0.007),
                    ]
                ),
                88,
            )
            lathe("Graphite", 0, 0, 0, [(0.042, 0.008), (0.041, 0), (0.027, 0), (0.026, 0.01)], 64)
            lathe(
                "Porcelain horn",
                0,
                0,
                0,
                [
                    (0.027, 0),
                    (0.028, 0.062),
                    (0.027, 0.082),
                    (0.026, 0.092),
                    (0.022, 0.1),
                    (0.015, 0.104),
                    (0, 0.105),
                ],
                56,
            )
            torus("Porcelain horn", 0, 0.073, 0, 0.027, 0.002, 56, 7)
            torus("Nickel", 0, 0.008, 0, 0.049, 0.0018, 56, 7)
            for i in range(8):
                with pose(r=ry(i * tau / 8)):
                    tube(
                        "Porcelain horn",
                        [
                            (0, 0.019, 0.049),
                            (0, 0.035, 0.054),
                            (0, 0.056, 0.064),
                            (0, 0.08, 0.081),
                            (0, 0.099, 0.098),
                        ],
                        [0.003, 0.0035, 0.004, 0.003, 0.0005],
                        8,
                    )
