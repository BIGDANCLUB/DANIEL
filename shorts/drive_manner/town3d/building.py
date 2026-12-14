from mesh import *


def hip_roof(w, d, h, rise, material="Roof", pitch=1, shade=1, detail=False):
    a = w / 2
    b = d / 2
    top = min(a, b) * 0.988
    for i in range(4):
        x, z = (a, b) if not i % 2 else (b, a)
        with pose((0, h, 0), ry(i * pi / 2)):
            s = math.hypot(rise, top)
            quad(
                material,
                (-x, 0, z),
                (x, 0, z),
                (x - top, rise, z - top),
                (-x + top, rise, z - top),
                shade,
                uv=V([[-x, 0], [x, 0], [x - top, -s], [-x + top, -s]]) / (S.tiles[material] * pitch),
            )
            box("Paint", 0, -0.045, z - 0.053, x * 2, 0.127, 0.117, c="332d29")
            box("Metal", 0, -0.013, z + 0.009, x * 2 + 0.025, 0.047, 0.04, c="565450")
            beam("Metal", (-x, 0, z), (-x + top, rise, z - top), 0.111, 0.095, c="524e46")
            if detail:
                tube("Trim", [[-x, -0.042, z + 0.066], [x, -0.042, z + 0.066]], 0.056, 10)
                for j in np.arange(-x + 0.32, x, 0.85):
                    box("Zinc", j, -0.067, z + 0.034, 0.024, 0.057, 0.161)
    box("Metal", 0, h + rise, 0, w - 2 * top + 0.047, 0.064, d - 2 * top + 0.05, c="453f37")
    if detail:
        # Overlapping ceramic caps, with a rolled tile on each hip.
        length = w - 2 * top
        for k in range(21):
            u = -length / 2 + k * length / 21
            tube(
                "Metal",
                [(u, h + rise + 0.061, 0), (u + length / 21 + 0.016, h + rise + 0.061, 0)],
                [0.124, 0.107],
                10,
                c="676864",
            )
        for s in [-1, 1]:
            for k in [-1, 1]:
                p0 = V([a * s, h, b * k])
                p1 = V([(a - top) * s, h + rise, (b - top) * k])
                for j in range(21):
                    p = mix(p0, p1, j / 21) + 0.028 * Y
                    q = mix(p0, p1, (j + 1.041) / 21) + 0.028 * Y
                    tube("Metal", [p, q], [0.101, 0.084], 9, c="545653")
    box(
        "OakDark" if detail else "Paint",
        0,
        h - 0.098,
        0,
        w - 0.1,
        0.068,
        d - 0.1,
        c=0.75 if detail else "726758",
    )


def frame(x, y, z, w, h, s, d, m="Timber", bev=0.004):
    for i in [-1, 1]:
        box(m, x + i * (w - s) * 0.5, y, z, s, h, d, bev, vertical=True)
        box(m, x, y + i * (h - s) * 0.5, z, w - s * 2, s, d, bev)


def casement(w, bottom, top, bays):
    h = top - bottom
    cy = (top + bottom) / 2
    frame(0, cy, -0.025, w, h, 0.089, 0.203)
    frame(0, cy, 0.071, w - 0.064, h - 0.064, 0.026, 0.046, "OakDark")
    box("Timber", 0, bottom - 0.021, 0, w + 0.22, 0.083, 0.391, 0.009)
    box("Trim", 0, bottom - 0.066, 0.131, w + 0.18, 0.026, 0.062, 0.003)
    box("Brass", 0, bottom + 0.048, 0.082, w - 0.091, 0.012, 0.015)
    span = (w - 0.18) / bays
    with node("Glass_" + str(len(S.pivots))):
        panel("Glass", 0, cy, -0.016, w - 0.11, h - 0.12)
    for j in range(bays + 1):
        xx = (j - bays / 2) * span
        box("Timber", xx, cy, -0.022, 0.062, h - 0.156, 0.167, 0.005, vertical=True)
        box("OakDark", xx, cy, 0.054, 0.032, h - 0.19, 0.026, 0.003, vertical=True)
    for j in range(bays):
        xx = (j + 0.5 - bays * 0.5) * span
        frame(xx, cy, -0.017, span - 0.062, h - 0.169, 0.018, 0.083, "Trim", 0.002)
        for dz in [0.026, -0.062]:
            box("Timber", xx, top - 0.5, dz, span - 0.06, 0.054, 0.077, 0.004)
            box("Brass", xx, top - 0.527, dz + 0.039, span - 0.062, 0.007, 0.009)
        for i in range(4):
            x = xx + span * (i - 1.5) / 4
            if i < 3:
                box("Trim", x + span / 8, top - 0.291, -0.013, 0.015, 0.377, 0.057)
            panel("Amber" if i in [1, 2] else "Glass", x, top - 0.29, 0.005, span * 0.25 - 0.019, 0.348)
            if i in [1, 2]:
                for k in (-1, 1):
                    for l in (-1, 1):
                        beam(
                            "Brass",
                            (x + k * 0.078, top - 0.288, 0.031),
                            (x, top - 0.288 + l * 0.118, 0.031),
                            0.008,
                        )
        # A sliver of gathered café curtain, revealing the seating and the view.
        if j == 0 or j == bays - 1:
            u, v = np.meshgrid(np.linspace(0, 1, 31), np.linspace(0, 1, 10))
            wave = np.cos(u * tau * 5.25)
            width = 0.28 + 0.075 * np.cos(tau * v) + 0.085 * v
            sign = 1 if j == 0 else -1
            p = np.stack(
                [
                    xx + sign * (0.09 - span / 2 + u * width),
                    bottom + 0.103 + v * (h - 0.643) + 0.012 * wave,
                    -0.167 + 0.026 * wave,
                ],
                -1,
            )
            surface("Linen", p, c="ecdaba", rev=sign < 0)
            box("Brass", xx + sign * (0.19 - span / 2), bottom + 0.71, -0.168, 0.247, 0.022, 0.066, 0.004)


def awning(x, w, bays, front=1.13):
    with pose((x, 3.13, 0.075)):
        drop = 0.557
        for k in [-1, 1]:
            dx = k * (w * 0.5 - 0.048)
            tube("Trim", [(dx, 0, 0), (dx, -drop, front), (dx, -drop, 0.024)], 0.024, 10)
            tube("Zinc", [(dx, -0.89, 0.016), (dx, -drop, front * 0.77)], 0.013, 8)
            box("Bronze", dx, -0.426, 0.023, 0.059, 0.945, 0.051, 0.005)
            add(
                "Canvas",
                [(dx, -drop, 0.01), (dx, 0, 0.01), (dx, -drop, front)],
                (k, 0, 0),
                [(0, 1, 2)] if k == 1 else [(2, 1, 0)],
                [(0, 0), (0, 1), (1, 0)],
                c="1a5442",
            )
        tube("Green", [(-w / 2, -drop, front), (w / 2, -drop, front)], 0.025, 12)
        box("Trim", 0, 0.022, 0, w + 0.09, 0.066, 0.16, 0.006)
        for j in range(bays):
            span = w / bays
            xx = -w / 2 + j * span
            u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 6))
            c = rgb("24634c" if j % 2 else "23614b")
            sag = 0.023 * np.sin(v * pi) + 0.005 * np.sin(u * pi)
            p = np.stack([xx + span * u, -v * drop - sag, v * front], -1)
            surface("Canvas", p, c=c, rev=True)
            edge = 0.104 + 0.066 * np.sin(pi * u) ** 0.81
            q = np.stack(
                [
                    xx + span * u,
                    -drop - edge * v - 0.005 * np.sin(u * pi),
                    front + 0.017 + np.sin(u * tau) * 0.006 * v,
                ],
                -1,
            )
            surface("Canvas", q, c=c, rev=True)
            for shift, thick in [(0, 0.008), (0.012, 0.006)]:
                hem = q[-1].copy() + [0, shift, 0.002]
                tube("Canvas", hem, thick, 5, c="e3ce8e", caps=False)
            for off in (0.024, 0.049):
                cut = 0 if off < 0.03 else 0.011
                a = np.array(
                    [
                        [[xx + off, 0, 0.001], [xx + off + 0.008 + cut, 0, 0.001]],
                        [[xx + off, -drop, front], [xx + off + 0.008 + cut, -drop, front]],
                    ]
                )
                a = mix(a[:1], a[1:], v[:, :2, None])
                a[:, :, 1] += 0.003 - 0.023 * np.sin(v[:, :2] * pi)
                surface("Canvas", a, c="afbe99", rev=True)
                panel(
                    "Canvas", xx + off + 0.005, -drop - 0.052, front + 0.024, 0.007 + cut, 0.104, "c3cda8"
                )
        for i in range(4):
            xx = w * (i / 3 - 0.5) * 0.97
            beam("Iron", (xx, -0.024, 0.01), (xx, -drop - 0.041, front), 0.014)


def bell():
    with node("Door_bell", (0.83, 2.08, 0.205)):
        box("Bronze", 0, 0.128, -0.102, 0.038, 0.063, 0.011, 0.004)
        tube("Bronze", [(0, 0.128, -0.123), (0, 0.128, -0.035), (0, 0.097, 0), (0, 0.054, 0)], 0.008)
        cyl("Brass", 0, 0.043, 0, 0.012, 0.039, 22)
        torus("Gold", 0, 0.054, 0, 0.019, 0.004, 20, 6)
        ell("Gold", 0, 0.038, 0, 0.022, 0.012, 0.021, 24, 10)
        torus("Gold", 0, 0.019, 0, 0.029, 0.0016, 36, 6)
        lathe(
            "Brass",
            0,
            0,
            0,
            [
                (0.014, 0.04),
                (0.021, 0.039),
                (0.03, 0.025),
                (0.033, -0.005),
                (0.043, -0.032),
                (0.054, -0.038),
                (0.055, -0.046),
                (0.049, -0.047),
                (0.036, -0.039),
                (0.028, -0.011),
                (0.02, 0.017),
                (0, 0.021),
            ],
            36,
            rev=True,
        )
        torus("Gold", 0, -0.04, 0, 0.055, 0.003, 32, 6)
        cyl("Bronze", 0, -0.032, 0, 0.004, 0.08)
        ell("Brass", 0, -0.071, 0, 0.013, 0.016, 0.013)
        tube("Bronze", [(0, -0.073, 0), (-0.009, -0.154, 0.003), (-0.028, -0.218, 0.001)], 0.0019, 6)
        ell("Oak", -0.028, -0.22, 0.001, 0.009, 0.018, 0.009)


def door():
    frame(0, 1.622, -0.046, 1.87, 2.996, 0.112, 0.265)
    frame(0, 1.62, 0.08, 1.871, 2.997, 0.041, 0.067, "OakDark")
    box("Timber", 0, 2.394, -0.033, 1.69, 0.132, 0.2, 0.007)
    for j in range(5):
        xx = (j - 2) * 0.317
        panel("Amber", xx, 2.73, -0.004, 0.31, 0.537)
        frame(xx, 2.731, 0, 0.318, 0.55, 0.022, 0.111, "Trim")
    for s in [-1, 1]:
        frame(s * 0.678, 1.255, -0.03, 0.296, 2.16, 0.045, 0.125)
        panel("Glass", s * 0.678, 1.255, -0.04, 0.221, 2.07)
        for h in [0.75, 1.91]:
            box("Timber", s * 0.678, h, -0.026, 0.219, 0.037, 0.103, 0.003)
        box("Timber", s * 0.678, 0.465, -0.03, 0.215, 0.54, 0.077)
        box("Brass", s * 0.678, 0.444, 0.011, 0.164, 0.028, 0.008)
        for h in [0.41, 1.28, 2.092]:
            cyl("Brass", s * 0.515, h, 0.058, 0.016, 0.13, 12)
    with node("Entrance_door", (-0.515, 0.155, 0)):
        with pose((0.516, 1.079, 0)):
            frame(0, 0, 0, 1.025, 2.151, 0.118, 0.096, "Timber", 0.008)
            box("Timber", 0, -0.279, 0, 0.803, 0.149, 0.098, 0.006)
            box("Timber", 0, -0.649, 0, 0.802, 0.619, 0.051)
            for side in [-1, 1]:
                for j in (-1, 1):
                    x = j * 0.18
                    frame(x, -0.646, side * 0.038, 0.337, 0.494, 0.033, 0.029, "OakDark")
                    box("OakDark", x, -0.647, side * 0.032, 0.251, 0.415, 0.034, 0.008, vertical=True)
                frame(0, 0.377, side * 0.04, 0.787, 1.16, 0.026, 0.023, "OakDark")
                box("Brass", 0, -0.988, side * 0.052, 0.979, 0.122, 0.011, 0.004)
                box("Bronze", 0.421, -0.049, side * 0.053, 0.078, 0.487, 0.021, 0.008)
                tube(
                    "Gold",
                    [
                        (0.423, -0.223, side * 0.058),
                        (0.423, -0.216, side * 0.129),
                        (0.423, -0.185, side * 0.143),
                        (0.423, 0.086, side * 0.143),
                        (0.423, 0.122, side * 0.128),
                        (0.423, 0.133, side * 0.059),
                    ],
                    0.016,
                    14,
                )
                tube("Brass", [(0.428, 0.245, side * 0.042), (0.428, 0.245, side * 0.06)], 0.023, 18)
            panel("Glass", 0, 0.37, 0, 0.79, 1.155)
            for x in [-0.226, 0.226]:
                box("Timber", x, 0.783, 0.011, 0.025, 0.341, 0.053, 0.004)
            box("Timber", 0, 0.609, 0.011, 0.762, 0.029, 0.053, 0.003)
            for j in [-1, 1]:
                tube("Gold", [(0, 0.612, 0.052), (0.12 * j, 0.382, 0.069)], 0.0023, 5)
            box("Oak", 0, 0.321, 0.068, 0.336, 0.168, 0.016, 0.004)
            panel("Door tag", 0, 0.321, 0.077, 0.323, 0.158)
    panel("Hours", -0.681, 1.441, 0.055, 0.19, 0.125)
    bell()


def chalk():
    with node("A_board", (-1.165, 0.114, 0.98), ry(0.15)):
        for s in [-1, 1]:
            with pose((0, 0.565, s * 0.113), rx(-s * 0.16)):
                for dx in [-0.313, 0.313]:
                    box("Oak", dx, 0, 0, 0.046, 1.14, 0.052, 0.005, vertical=True)
                    box("Rubber", dx, -0.561, 0, 0.052, 0.024, 0.059, 0.003)
                for dy in [-0.327, 0.512]:
                    box("Oak", 0, dy, 0, 0.59, 0.059, 0.054, 0.005)
                box("Timber", 0, 0.089, 0, 0.601, 0.802, 0.026, 0.004)
                if s == 1:
                    panel("Chalkboard", 0, 0.09, 0.014, 0.578, 0.789)
                    box("Oak", 0, -0.311, 0.044, 0.65, 0.022, 0.094, 0.004)
                    tube("White", [(0.146, -0.292, 0.048), (0.217, -0.292, 0.06)], 0.006)
                    for x in [-0.312, 0.312]:
                        for y in [-0.334, 0.518]:
                            ell("Brass", x, y, 0.026, 0.007, 0.007, 0.004, 10, 5)
        for dx in [-0.322, 0.322]:
            box("Brass", dx, 0.484, 0, 0.018, 0.019, 0.245)
            tube("Brass", [(dx - 0.026, 1.112, 0), (dx + 0.027, 1.112, 0)], 0.021, 12)


def sconce(x, y, z):
    with pose((x, y, z)):
        box("Bronze", 0, 0, 0.045, 0.128, 0.29, 0.066, 0.014)
        tube(
            "Bronze",
            [(0, 0.065, 0.054), (0, 0.133, 0.158), (0, 0.133, 0.224), (0, 0.098, 0.284)],
            0.017,
            10,
        )
        lathe(
            "Bronze",
            0,
            0,
            0.284,
            [(0.142, 0.014), (0.142, 0.031), (0.118, 0.043), (0.076, 0.086), (0.029, 0.11), (0, 0.112)],
            12,
        )
        lathe("Warm", 0, 0, 0.284, [(0.035, -0.256), (0.073, -0.228), (0.102, -0.016), (0.094, 0.014)], 12)
        for j in range(6):
            with pose((0, 0, 0.284), ry(tau * j / 6)):
                beam("Bronze", (0, 0.02, 0.109), (0, -0.226, 0.075), 0.012)
        lathe("Bronze", 0, 0, 0.284, [(0, -0.308), (0.026, -0.283), (0.08, -0.244), (0.081, -0.221)], 12)
        torus("Brass", 0, -0.223, 0.284, 0.08, 0.005, 18, 6)


def exterior():
    with node("Cafe_structure"):
        box("Cement", 0, 0.023, -3.578, 12.56, 0.218, 7.28, step=1)
        sheet("Floor", (0, 0.145, -3.53), (12.28, 0, 0), (0, 0, -7.1), (82, 51))
        box("Brick", 0, 1.884, -7.126, 12.48, 3.743, 0.235, step=0.52)
        box("Lime", 0, 1.886, -6.985, 12.1, 3.47, 0.05, step=0.38)
        for i in [-1, 1]:
            box("Brick", 6.114 * i, 1.884, -3.57, 0.261, 3.743, 7.14, step=0.52)
            box("Lime", 5.968 * i, 1.93, -3.536, 0.044, 3.47, 6.841, step=0.41)
            for x, w in [(1.177, 0.482), (5.907, 0.681)]:
                box("Brick", x * i, 1.891, -0.114, w, 3.767, 0.274, step=0.28)
            x = i * 3.486
            box("Brick", x, 0.349, -0.115, 4.152, 0.689, 0.265, step=0.263)
            box("Brick", x, 3.397, -0.115, 4.152, 0.752, 0.265, step=0.29)
            with pose((x, 0, 0)):
                casement(4.166, 0.681, 3.035, 3)
            awning(x, 4.369, 12)
            for xx in [5.963, 1.156]:
                sconce(i * xx, 2.017, 0.016)
            panel("Window foil", i * 3.486, 1.749, 0.012, 0.683, 0.342)
            box("Cement", i * 3.586, 0.193, 0.031, 5.219, 0.153, 0.078, 0.006, step=0.48)
            tube(
                "Trim",
                [
                    (i * 6.276, 0.045, 0.035),
                    (i * 6.276, 3.27, 0.035),
                    (i * 6.435, 3.51, 0.38),
                    (i * 6.435, 3.81, 0.38),
                ],
                0.046,
                12,
            )
            for h in [0.351, 1.93, 3.18]:
                cyl("Zinc", i * 6.276, h, 0.035, 0.054, 0.038)
        box("Brick", 0, 3.442, -0.11, 1.878, 0.659, 0.257, step=0.35)
        box("Timber", 0, 3.516, 0.049, 12.609, 0.533, 0.109, step=0.37)
        for h in [3.245, 3.69]:
            box("Trim", 0, h, 0.12, 12.69, 0.103, 0.133, 0.009)
            box("Brass", 0, h - 0.047, 0.186, 12.629, 0.008, 0.016)
        sheet("Lime", (0, 3.472, -3.463), (12.23, 0, 0), (0, 0, 7.12), (57, 34))
        with pose((0, 3.794, -3.545)):
            hip_roof(13.37, 8.181, 0, 1.692, detail=True)
        for step in range(35):
            for i in [-1, 1]:
                z = 0.332 - step * 0.223
                box("Trim", 6.39 * i, 3.614, z, 0.512, 0.086, 0.087)
        for j in range(8):
            box("Timber", -5.71 + j * 1.626, 3.402, -3.555, 0.159, 0.176, 6.98, 0.008, vertical=True)
    with node("Portal"):
        door()
        awning(0, 2.186, 6, 1.272)
        with pose((0, 0, 0.244)):
            box("Timber", 0, 3.758, 0.524, 4.996, 1.035, 0.127, 0.026)
            box("Brass", 0, 3.758, 0.586, 4.919, 0.958, 0.027, 0.009)
            panel("Fascia", 0, 3.758, 0.601, 4.865, 0.918)
            for dx in [-2.03, 0, 2.03]:
                tube(
                    "Iron",
                    [
                        (dx, 4.19, 0.57),
                        (dx, 4.38, 0.688),
                        (dx, 4.416, 0.913),
                        (dx, 4.345, 1.023),
                        (dx, 4.293, 1.023),
                    ],
                    0.022,
                    10,
                )
                with pose((dx, 4.253, 1.023), rx(0.531)):
                    lathe(
                        "Enamel",
                        0,
                        0,
                        0,
                        [
                            (0.149, -0.068),
                            (0.151, -0.052),
                            (0.081, -0.013),
                            (0.062, 0.037),
                            (0.032, 0.078),
                            (0, 0.078),
                        ],
                        20,
                    )
                    cyl("Warm", 0, -0.065, 0, 0.127, 0.009, 20)
                beam("Trim", (dx, 3.567, 0.486), (dx, 3.567, -0.11), 0.093)
    chalk()
