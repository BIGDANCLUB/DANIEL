"""Golden Syrian. Local +Y is forward. Feet, ear rims and pouches are articulated."""

from common import *
from functools import lru_cache


@lru_cache(24)
def head(full):
    s = Skin()
    s.oval((0, 0, 0.006), (0.107, 0.092, 0.093))
    for i in (-1, 1):
        s.oval(
            (i * (0.061 + full * 0.021), 0.018, -0.032),
            (0.058 + full * 0.023, 0.078 + full * 0.015, 0.058 + full * 0.012),
            0.03,
        )
    s.oval((0, 0.074, -0.022), (0.049, 0.046, 0.041), 0.022)
    return s, s.build(0.004)


@lru_cache(96)
def points(full, side, worried):
    s = head(full)[0]
    a, t = np.mgrid[0:1:6j, 0 : 2 * pi : 32j]

    def spot(x, z, w, h, tilt):
        dx = w * a * np.cos(t)
        return surface(s, side * (x + dx), z + h * a * np.sin(t) + tilt * dx) + [
            0,
            0.0014,
            0,
        ]

    return (
        spot(0.072 + full * 0.018, -0.026, 0.018, 0.008, -0.08),
        spot(0.055, 0.046, 0.013, 0.005, -0.4 if worried else -0.08),
        surface(s, 0.054 * side, 0.008) + [0, 0.002, 0],
        surface(s, 0.045 * side, -0.036),
    )


def face(sc, full, closed, worried, t, chew, coat, ink, ears, teeth):
    full = round(full * 16) / 16
    _, (p, n, f) = head(full)
    x, y, z = p.T
    mark = np.minimum(
        -z
        - 0.033
        + 0.02 * (x / 0.11) ** 2
        + 0.042 * np.exp(-((x / 0.037) ** 2)) * np.clip((y - 0.038) * 23, 0, 1),
        y + 0.042,
    )
    sc.mesh(p, n, f, coat, mark)
    gloss = sc.mat("ffffff", width=0, lit=1, cast=False)
    pink = sc.mat("ffa389", "ec7567", 0, 71, lit=0.4)
    q = np.linspace(-1, 1, 17)
    for i in (-1, 1):
        R = rz(-i * 0.42) @ rx(-0.08 - 0.46 * ears + 0.08 * sin(6 * t + i))
        e = vec(i * 0.078, -0.021, 0.075 - 0.019 * ears)
        sc.oval(e, (0.039, 0.019, 0.04), coat, R, 32)
        sc.oval(e + R @ [0, 0.009, 0], (0.031, 0.012, 0.031), pink, R, 32)
        blush, brow, eye, dot = points(full, i, worried)
        sc.surface(blush, pink)
        sc.surface(brow, sc.mat("ffdb94", "f09a5d", 0, 71))
        R = rz(-0.47 * i)
        if closed:
            sc.line(
                eye
                + np.stack([0.021 * q, 0.005 - 0.004 * q * q, 0.005 * (1 - q * q)], -1)
                @ R.T,
                0.00065 + 0.0021 * (1 - q * q) ** 0.6,
                ink,
            )
        else:
            with at(sc, eye, R):
                sc.oval(
                    (0, 0, 0),
                    (0.024, 0.011, 0.025),
                    sc.mat(
                        "1d1422",
                        "261625",
                        0,
                        71,
                        0.96,
                        alt="81412e",
                        altshadow="743929",
                    ),
                    n=32,
                    mask=-globe(32)[:, 2] - 0.46,
                )
                sc.oval((0, 0.003, 0.002), (0.019, 0.009, 0.021), ink, n=32)
                sc.oval((0.007, 0.011, 0.009), (0.007, 0.002, 0.0074), gloss)
                sc.oval((-0.008, 0.010, -0.008), (0.003, 0.002, 0.003), gloss)
        for j in (-1, 1):
            a = (q + 1) / 2
            path = dot + np.stack(
                [
                    i * (0.005 + 0.093 * a),
                    0.006 - 0.008 * a,
                    0.005 * j
                    + (j * 0.015 + 0.004 * sin(17 * t)) * a
                    + 0.006 * np.sin(a * pi),
                ],
                -1,
            )
            sc.line(path, 0.00115 - 0.00072 * a, ink)
        if teeth:
            sc.box(
                (i * 0.008, 0.123, -0.049),
                (0.015, 0.008, 0.021 + 0.006 * chew),
                sc.mat("fff5db", "f3bb7d", 0.45, 10),
            )
        a = (q + 1) / 2
        sc.line(
            np.stack(
                [
                    i * 0.018 * a,
                    0.122 - 0.006 * a * a,
                    -0.037
                    - 0.005 * np.sin(pi * a)
                    + 0.003 * a
                    - 0.004 * chew * (1 - a),
                ],
                -1,
            ),
            0.0016 - 0.00065 * a,
            ink,
        )
    sc.line([(0, 0.122, -0.026), (0, 0.122, -0.038 - 0.004 * chew)], 0.00135, ink)
    sc.oval(
        (0, 0.122, -0.021),
        (0.014, 0.009, 0.009),
        sc.mat("ff8488", "c54058", 0.45, 4, 0.16),
        n=28,
    )
    sc.oval((0.003, 0.130, -0.018), (0.004, 0.001, 0.0017), gloss)
    if not worried and not closed and not teeth:
        sc.oval((0, 0.12, -0.043), (0.01, 0.002, 0.008), ink)
        sc.oval((0, 0.122, -0.047), (0.006, 0.001, 0.0037), pink)


def hamster(
    sc,
    mode="stand",
    p=(0, 0, 0),
    yaw=pi,
    t=0,
    full=0,
    roll=0,
    grey=False,
    scale=1,
    turn=0,
    nod=0,
    radius=None,
    slip=0,
):
    """Return world-space surface points for the contact and framing checks."""
    start = len(sc.verts)
    up = mode in ("stand", "bite", "groom", "eat", "stuck", "teeth", "wood")
    run = mode in ("run", "bend", "slip")
    sleep = mode == "sleep"
    scared = mode in ("freeze", "slip", "stuck", "bend")
    dig = mode in ("dig", "burrow")
    bite = mode in ("bite", "wood", "eat", "teeth")
    step = mode == "walk" or run
    phase = t * 2 * pi * (3.25 if run else 2.2)
    blink = (
        sleep
        or mode == "roll"
        or (t + 0.27) % 3.7 < 0.099
        or (mode == "groom" and sin(phase) > 0)
    )
    breathe = 0.002 * sin(t * 5)
    chew = 0.5 + 0.5 * sin(phase * 2) if bite else 0
    gold, dark = ("baafaf", "80758a") if grey else ("f5a342", "d16a2f")
    coat = sc.mat(gold, dark, 1.15, 71, alt="fff6df", altshadow="eac4ac")
    body = sc.mat(gold, dark, 1.12, 1, alt="fff6df", altshadow="eac4ac")
    paw = sc.mat("ffbfaa", "e88e7d", 0.84, 11)
    ink = sc.mat("201523", width=0, group=71, lit=1, cast=False)
    with at(sc, p, rz(yaw) @ ry(roll), scale):
        if up:
            c = vec(0, -0.014, 0.118)
            size = (0.107, 0.092, 0.118)
            hc = vec(0, 0.03, 0.224 + breathe - 0.004 * chew)
        elif sleep:
            c = vec(0.018, -0.024, 0.1)
            size = (0.12, 0.124, 0.101)
            hc = vec(-0.041, 0.066, 0.093 + breathe)
            turn += 0.86
            nod -= 0.22
        else:
            c = vec(0, -0.045, 0.12 if run else 0.108)
            size = (
                (0.092, 0.148, 0.078)
                if run
                else (0.107, 0.143, 0.092 if not scared else 0.081)
            )
            hc = vec(0, 0.093, 0.124 + breathe)
            if dig:
                hc[2] = 0.103 + 0.006 * sin(phase)
                nod -= 0.44 + 0.07 * cos(phase)
            if scared and not run:
                hc[2] = 0.095
            if step:
                hc[2] += 0.003 * sin(phase * 2)
            if run:
                bend = 0.047 if mode == "bend" else 0.024 if mode == "slip" else 0
                hc[2] += 0.011 + bend
                nod += bend * 9
        if mode == "groom":
            nod -= 0.12 + 0.12 * sin(phase)
        if mode == "wood":
            nod -= 0.24
        if mode == "bite":
            hc[1] -= 0.002 * chew
        g = globe(48)
        b = g * size
        if run:
            curve = bend * 1.5 * ((b[:, 1] + 0.045) / 0.155) ** 2
            b[:, 2] += curve
        sc.oval(
            c + b.mean(0) + [0, -size[1], -(0.001 if run else 0.022)],
            (0.026, 0.027, 0.024),
            sc.mat("ffe2bd", "dd966d", 0.88, 1),
        )
        from look import lattice

        sc.mesh(
            b + c,
            unit(g / size),
            lattice(25, 48),
            body,
            g[:, 1] - 0.14 if up else -0.2 - g[:, 2],
        )
        for i in (-1, 1):
            for front in (False, True):
                if sleep:
                    continue
                a = phase + pi * (front + (i < 0))
                y = (0.089 if front else -0.113) + (0.038 * cos(a) if step else 0)
                z = 0.016 + (0.033 * max(0, sin(a)) if step else 0)
                x = 0.059 * i
                if up:
                    if front:
                        x = 0.026 * i if mode == "bite" else 0.04 * i
                        y, z = 0.095, 0.119
                        if bite:
                            y, z = 0.138, 0.161 - 0.004 * chew
                        if mode == "groom":
                            z = 0.168 + 0.03 * cos(a)
                            y = 0.146
                        if mode == "stuck" and i == 1:
                            y, z = 0.114, 0.092 + 0.022 * sin(a)
                    else:
                        y = 0.024
                if dig and front:
                    y = 0.15 + 0.049 * cos(a)
                    z += 0.032 * (0.5 + 0.5 * sin(a))
                if radius:
                    z += radius - sqrt((radius - 0.016) ** 2 - y * y) - 0.0158
                    if i == 1 and front and slip:
                        z -= slip * 0.066
                foot = vec(x, y, z)
                joint = vec(i * 0.061, (0.048 if front else -0.093), 0.096)
                if up:
                    joint = vec(i * 0.07, 0.028, 0.123 if front else 0.05)
                v = foot - joint
                from look import axes

                sc.oval(
                    (joint + foot) / 2,
                    (0.025, 0.025, np.linalg.norm(v) * 0.55),
                    sc.mat("fff4dc", "e4bba8", 0.87, 1),
                    axes(v),
                )
                sc.oval(
                    foot,
                    (0.021, 0.026 if front else 0.034, 0.016),
                    paw,
                    rx(np.arcsin(y / radius) if radius else 0),
                )
                for j in (-1, 1):
                    sc.oval(
                        foot
                        + rx(np.arcsin(y / radius) if radius else 0)
                        @ [j * 0.009, 0.018 if front else 0.025, 0.001],
                        (0.008, 0.01, 0.009),
                        paw,
                    )
        headstart = len(sc.verts)
        with at(sc, hc, rz(turn) @ rx(nod) @ ry(0.025 * sin(4 * t))):
            face(
                sc,
                full,
                blink,
                scared,
                t,
                chew,
                coat,
                ink,
                0.85 if scared else 0.2 if sleep else 0,
                mode in ("teeth", "bite", "wood"),
            )
    verts = sc.verts[start:]
    mesh = np.concatenate([v[:, :3] for v in verts])
    if radius and not slip:
        # Lift each paw to the actual tangent plane at the point of support.
        for v in verts:
            dx = v[:, 0] - p[0]
            v[:, 2] = np.maximum(
                v[:, 2], p[2] + radius - np.sqrt(np.maximum(0, radius**2 - dx**2))
            )
        mesh = np.concatenate([v[:, :3] for v in verts])
    if mode in (
        "roll",
        "sleep",
        "freeze",
        "dig",
        "burrow",
        "walk",
        "stand",
        "bite",
        "stuck",
        "groom",
        "eat",
        "teeth",
        "wood",
    ):
        dz = sc.origin[2] + sc.transform[2] @ p - mesh[:, 2].min()
        for v in verts:
            v[:, 2] += dz
        mesh[:, 2] += dz
    sc.faces3d = getattr(sc, "faces3d", []) + [
        np.concatenate([v[:, :3] for v in sc.verts[headstart:]])
    ]
    return mesh
