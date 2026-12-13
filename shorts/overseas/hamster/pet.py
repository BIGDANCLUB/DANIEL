"""Syrian hamster, local +Y forward. All three coats use the same motion rig."""

from common import *
from functools import lru_cache

PET_STYLE = "A"
# skull width, crown, cheek centre and radius, eyes, ear radius, colours
STYLES = {
    "A": (0.123, 0.114, 0.068, 0.067, 0.029, 0.044, "ffb355", "e57b47"),
    "B": (0.119, 0.120, 0.065, 0.062, 0.036, 0.040, "f89a55", "cf613c"),
    "C": (0.124, 0.109, 0.073, 0.068, 0.028, 0.038, "ffc779", "dc884e"),
}


@lru_cache(60)
def head(style, full):
    w, h, x, r, *_ = STYLES[style]
    s = Skin()
    s.oval((0, 0, 0.006), (w, 0.102, h))
    for i in (-1, 1):
        s.oval(
            (i * (x + 0.029 * full), 0.009, -0.032),
            (r + 0.022 * full, 0.081 + 0.013 * full, 0.061 + 0.009 * full),
            0.035,
        )
    s.oval((0, 0.077, -0.031), (0.055, 0.042 if style == "B" else 0.045, 0.043), 0.022)
    p, n, f = s.build(0.0034)
    # Sculpt the tufts in the cheek surface, including its underside in profile.
    x, y, z = p.T
    outer = np.clip((np.abs(x) - 0.102 - full * 0.046) / 0.031, 0, 1) ** 2
    for j in range(4 if style == "C" else 2):
        peak = -0.015 - j * 0.017
        k = np.maximum(0, 1 - abs(z - peak) / 0.014) ** 1.4 * outer
        p[:, 0] += np.sign(x) * k * (0.017 if style == "C" else 0.008)
        p[:, 2] += k * (0.007 - 0.003 * j)
    return s, (p, n, f)


@lru_cache(160)
def details(style, full, i):
    s = head(style, full)[0]
    a, t = np.mgrid[0:1:5j, 0 : 2 * pi : 30j]

    def spot(x, z, w, h):
        return surface(s, i * (x + w * a * np.cos(t)), z + h * a * np.sin(t)) + [
            0,
            0.0016,
            0,
        ]

    q = np.linspace(0, 1, 18)
    mouth = surface(s, i * 0.017 * q, -0.046 - 0.006 * np.sin(q * pi) + 0.003 * q)
    return (
        spot(0.085 + full * 0.025, -0.047, 0.018, 0.008),
        surface(s, 0.062 * i, -0.008),
        surface(s, 0.054 * i, -0.054),
        surface(s, 0.061 * i, 0.042),
        mouth,
    )


def lock(sc, p, v, r, m):
    # Curved, tapering clumps, embedded at their roots.
    a = np.linspace(0, 1, 9)
    sc.line(
        p + a[:, None] * v + np.outer(np.sin(pi * a), [0, 0.002, -0.003]),
        r * (1 - a**1.6) ** 0.82 + 0.00025,
        m,
        12,
    )


def face(sc, style, full, mood, t, chew, coat, ink, ears, teeth, profile, compact):
    full = round(full * 16) / 16
    w, h, x0, r, eye_r, ear_r, *_ = STYLES[style]
    _, (p, n, f) = head(style, full)
    x, y, z = p.T
    mark = np.minimum(
        -z
        - 0.051
        + 0.042 * (x / w) ** 2
        + (0.05 if style == "B" else 0.036)
        * np.exp(-((x / 0.043) ** 2))
        * np.clip((y - 0.03) * 23, 0, 1),
        y + 0.043 - 0.022 * (x / 0.125) ** 2,
    )
    sc.mesh(p, n, f, coat, mark)
    white = sc.mat("ffffff", width=0, lit=1, cast=False)
    pink = sc.mat("ff9b92", "e87970", 0, 71, lit=0.52)
    cream = sc.mat("fff8e4", "f3c5aa", 1, 71)
    q = np.linspace(-1, 1, 17)
    a = (q + 1) / 2
    for i in (-1, 1):
        twitch = max(0, cos(5.6 * t + i)) ** 22 * sin(36 * t + i)
        R = rz(-i * 0.50) @ rx(-0.11 - 0.65 * ears + 0.36 * twitch)
        e = vec(i * (w - 0.038), -0.022, h - 0.026 - 0.021 * ears + 0.006 * twitch)
        sc.oval(e, (ear_r, 0.019, ear_r), coat, R, 32)
        sc.oval(e + R @ [0, 0.01, 0], (ear_r * 0.76, 0.012, ear_r * 0.78), pink, R, 32)
        if style == "C":
            for j in (0, 1):
                lock(
                    sc,
                    vec(i * (0.012 + 0.021 * j), 0, 0.097),
                    vec(i * 0.019, -0.018, 0.029 - 0.009 * j),
                    0.015,
                    coat,
                )
        blush, eye, dot, brow, mouth = details(style, full, i)
        # Recess the far eye and brow behind the cheek in profile. During
        # reversals, blend back into the unmodified front-facing expression.
        occlusion = ease(-i * profile, 0.54, 0.765)
        eye = eye - [0, 0.034 * occlusion, 0]
        brow = brow - [0, 0.028 * occlusion, 0]
        sc.surface(blush, pink)
        if mood in ("worried", "surprise"):
            slope = -0.008 if mood == "worried" else 0.001
            sc.line(
                brow
                + np.stack(
                    [
                        i * 0.016 * q,
                        0.005 - 0.007 * q,
                        0.004 * (1 - q * q)
                        + slope * q
                        + (0.012 if mood == "surprise" else 0),
                    ],
                    -1,
                ),
                0.001 + 0.002 * (1 - q * q),
                sc.mat("733430", width=0, lit=1),
            )
        else:
            sc.oval(
                brow + [0, 0.001, 0],
                (0.013, 0.003, 0.005),
                sc.mat("ffe2a8", width=0, lit=1, group=71),
                rz(-i * 0.46) @ rx(0.32),
            )
        with at(sc, eye + [0, 0.003, 0], rz(-i * 0.44) @ rx(-0.12), eye_r / 0.03):
            if mood in ("happy", "sleep", "blink"):
                curve = 0.012 if mood == "happy" else -0.005
                sc.line(
                    np.stack(
                        [0.026 * q, 0.007 - 0.003 * q * q, curve * (1 - q * q)], -1
                    ),
                    0.001 + 0.0026 * (1 - q * q) ** 0.55,
                    ink,
                )
            else:
                sc.oval(
                    (0, 0, 0),
                    (0.030, 0.017, 0.032),
                    sc.mat(
                        "29182a", "29182a", 0, 71, 1, alt="a15237", altshadow="a15237"
                    ),
                    n=36,
                    mask=-globe(36)[:, 2] - 0.42,
                )
                sc.oval((0, 0.004, 0.002), (0.025, 0.014, 0.026), ink, n=32)
                for X, Y, Z, R in [
                    (0.009, 0.017, 0.012, 0.009),
                    (-0.010, 0.017, -0.008, 0.004),
                    (0.002, 0.014, -0.021, 0.002),
                ]:
                    sc.oval((X, Y, Z), (R, 0.002, R), white)
        # Tuck the far whiskers inside the small wheel before tread contact.
        reach = (0.102 + 0.036 * full) * (1 - 0.77 * occlusion if compact else 1)
        for j in (-1, 1):
            sc.line(
                dot
                + np.stack(
                    [
                        i * (0.005 + reach * a),
                        0.010 + 0.016 * full - 0.014 * a,
                        0.005 * j
                        + (0.014 * j + 0.004 * sin(17 * t)) * a
                        + 0.006 * np.sin(a * pi),
                    ],
                    -1,
                ),
                0.0011 - 0.00072 * a,
                ink,
            )
        if teeth:
            sc.box(
                (i * 0.008, 0.123, -0.055),
                (0.015, 0.008, 0.021 + 0.006 * chew),
                sc.mat("fff5db", "f3bb7d", 0.45, 10),
            )
        if mood != "surprise":
            path = mouth.copy()
            path[:, 1] += 0.002
            path[:, 2] -= 0.003 * chew
            sc.line(path, np.linspace(0.0019, 0.001, len(path)), ink)
    nose = 0.119 if style == "B" else 0.122
    z = -0.032 + 0.0018 * sin(t * 28) * max(0, cos(5 * t))
    sc.line(
        [(0, nose + 0.002, z), (0, nose + 0.002, -0.048 - 0.003 * chew)], 0.0015, ink
    )
    sc.oval(
        (0, nose, z),
        (0.013, 0.008, 0.008),
        sc.mat("ff8181", "ca4857", 0.4, 4, 0.18),
        n=28,
    )
    sc.oval((0.003, nose + 0.007, z + 0.003), (0.004, 0.0015, 0.0017), white)
    if mood in ("surprise", "happy") and not teeth:
        sc.oval((0, nose, -0.055), (0.012, 0.004, 0.011), ink)
        sc.oval((0, nose + 0.004, -0.060), (0.007, 0.001, 0.004), pink)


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
    mood=None,
    style=PET_STYLE,
    profile_camera=None,
):
    """Return world-space surface points for the contact and framing checks."""
    start = len(sc.verts)
    up = mode in ("stand", "reach", "bite", "groom", "eat", "stuck", "teeth", "wood")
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
    gold, dark = ("baafaf", "80758a") if grey else STYLES[style][-2:]
    coat = sc.mat(gold, dark, 1.15, 71, alt="fff6df", altshadow="eac4ac")
    body = sc.mat(gold, dark, 1.12, 1, alt="fff6df", altshadow="eac4ac")
    paw = sc.mat("ffbfaa", "e88e7d", 0.84, 11)
    ink = sc.mat("201523", width=0, group=71, lit=1, cast=False)
    with at(sc, p, rz(yaw) @ ry(roll), scale):
        if up:
            c = vec(0, -0.014, 0.108)
            size = (0.104, 0.091, 0.108)
            hc = vec(0, 0.03, 0.219 + breathe - 0.004 * chew)
        elif sleep:
            c = vec(0.018, -0.024, 0.1)
            size = (0.114, 0.116, 0.101)
            hc = vec(-0.041, 0.066, 0.093 + breathe)
            turn += 0.86
            nod -= 0.22
        else:
            c = vec(0, -0.045, 0.12 if run else 0.108)
            size = (
                (0.092, 0.139, 0.086)
                if run
                else (0.107, 0.123, 0.104 if not scared else 0.081)
            )
            hc = vec(0, 0.082, 0.126 + breathe)
            if dig:
                hc[2] = (0.119 if profile_camera is not None else 0.103) + 0.006 * sin(
                    phase
                )
                nod -= 0.44 + 0.07 * cos(phase)
            if scared and not run:
                hc[2] = 0.095
            if step:
                hc[2] += 0.003 * sin(phase * 2)
            if run:
                bend = 0.047 if mode == "bend" else 0.024 if mode == "slip" else 0
                hc[2] += 0.011 + bend
                if mode == "slip" and profile_camera is not None:
                    # Pull back from the next rung as the paw slips through.
                    hc[1] -= 0.014
                nod += bend * 9
        if mode == "groom":
            nod -= 0.12 + 0.12 * sin(phase)
        if mode == "wood":
            nod -= 0.24
        if mode == "bite":
            hc[1] -= 0.002 * chew
        if mood is None:
            mood = (
                "sleep"
                if sleep
                else (
                    "blink"
                    if blink
                    else (
                        "surprise"
                        if mode in ("freeze", "slip")
                        else (
                            "worried"
                            if scared
                            else (
                                "happy"
                                if mode in ("eat", "groom", "run") and sin(5 * t) > 0.5
                                else "normal"
                            )
                        )
                    )
                )
            )
        stretch = (0.075 if mood == "surprise" else 0) + (
            0.034 * sin(phase * 2) if step else 0.015 * sin(5 * t)
        )
        size = (
            np.asarray(size)
            * [1.045 if style == "A" else 0.965, 1, 1]
            * [1 - stretch * 0.45, 1 - stretch * 0.36, 1 + stretch]
        )
        if up:
            hc[2] += stretch * 0.105
        elif not run and mood == "surprise":
            hc[2] += 0.038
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
                        if mode == "wood":
                            x, y, z = i * 0.064, 0.168, 0.135 - 0.006 * chew
                        if mode == "groom":
                            z = 0.168 + 0.03 * cos(a)
                            y = 0.146
                        if mode == "reach":
                            x, y, z = 0.0515 * i, 0.139, 0.125 + 0.007 * sin(a)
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
                    (0.019, 0.022 if front else 0.029, 0.016),
                    paw,
                    rx(np.arcsin(y / radius) if radius else 0),
                )
                for j in (-1, 1):
                    sc.oval(
                        foot
                        + rx(np.arcsin(y / radius) if radius else 0)
                        @ [j * 0.009, 0.015 if front else 0.022, 0.001],
                        (0.008, 0.01, 0.009),
                        paw,
                    )
            for j in range(3 if style == "C" else 1):
                lock(
                    sc,
                    c + vec(i * 0.057, -size[1] * 0.48, 0.008 - j * 0.014),
                    vec(i * 0.021, -0.033, 0.016 - j * 0.009),
                    0.016,
                    body,
                )
                if up:
                    lock(
                        sc,
                        vec(i * (0.023 + 0.014 * j), 0.065 - 0.005 * j, 0.117),
                        vec(i * 0.012, 0.011, -0.030),
                        0.013,
                        sc.mat("fff6df", "eac4ac", 1, 1),
                    )
        headstart = len(sc.verts)
        with at(
            sc,
            hc,
            rz(turn)
            @ rx(nod)
            @ ry((0.12 if up and not bite else 0.035) * sin(4 * t))
            @ np.diag([1 - stretch * 0.38, 1, 1 + stretch * 0.55]),
        ):
            face(
                sc,
                style,
                full,
                mood,
                t,
                chew,
                coat,
                ink,
                0.85 if scared else 0.2 if sleep else 0,
                mode in ("teeth", "bite", "wood"),
                (
                    sin(yaw + turn - pi - profile_camera)
                    if profile_camera is not None
                    else 0
                ),
                0 < (radius or 0) < 0.30,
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
        "reach",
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
