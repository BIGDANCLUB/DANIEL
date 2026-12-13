"""DH-001. Shape variants share the Pembroke skeleton and contact points."""

from functools import lru_cache
from math import pi, sin, cos, atan2
import numpy as np
from dog import Skin, surface, ear, dog as draw, face as original
from look import vec, rz, rx, ry, globe

DOG_STYLE = "A"
# skull, cheek offset, cheek radius, muzzle projection, iris, ear flare
STYLES = {
    "A": (0.150, 0.137, 0.081, 0.081, 0.155, 0.036, 0.02, "ffae49", "e67939"),
    "B": (0.144, 0.135, 0.077, 0.076, 0.142, 0.045, -0.07, "fa9842", "d96036"),
    "C": (0.148, 0.128, 0.088, 0.083, 0.158, 0.034, 0.08, "ffbf69", "e18040"),
}


@lru_cache(12)
def skull(style, h):
    w, height, x, r, snout, *_ = STYLES[style]
    s = Skin()
    s.oval((0, 0, 0.013), (w, 0.127, height))
    for i in [-1, 1]:
        s.oval((i * x, 0.021, -0.032), (r, 0.100, 0.078), 0.034)
    s.oval((0, 0.058, -0.07), (0.079, 0.077, 0.046), 0.035)
    for i in [-1, 1]:
        s.oval((i * 0.024, snout - 0.054, -0.044), (0.052, 0.054, 0.046), 0.023)
    p, n, f = s.build(h)
    X, Y, Z = p.copy().T
    side = np.clip((abs(X) - x - 0.043) / (r - 0.043), 0, 1) ** 1.45
    fluffy = style == "C"
    for j in range(5 if fluffy else 2):
        tuft = np.maximum(0, 1 - abs(Z + 0.008 + j * 0.019) / 0.017) ** 1.55 * side
        p[:, 0] += np.sign(X) * tuft * (0.024 if fluffy else 0.011)
        p[:, 2] += tuft * (0.012 - 0.006 * j)
    blaze = 0.052 if style == "B" else 0.043
    white = np.minimum(
        Y + 0.069,
        -Z
        - 0.058
        + 0.052 * (X / 0.16) ** 2
        + (0.088 + 0.035 * np.cos(Z * 37))
        * np.exp(-((X / blaze) ** 2))
        * np.clip((Y - 0.022) * 18, 0, 1),
    )
    return s, p, n, f, white


@lru_cache(32)
def features(style, i):
    s = skull(style, 0.0036)[0]

    def point(x, z):
        return surface(s, i * x, z) + [0, 0.0015, 0]

    def patch(x, z, w, h):
        a, b = np.mgrid[0:1:5j, 0 : 2 * pi : 35j]
        return point(x + w * a * np.cos(b), z + h * a * np.sin(b))

    eye = point(0.075 if style == "B" else 0.073, 0.001)
    q = np.linspace(0, 1, 29)
    return (
        eye,
        patch(0.105, -0.049, 0.022, 0.009),
        point(0.068, 0.064),
        point(0.061 * q, -0.053 - 0.009 * np.sin(q * pi) + 0.008 * q**3),
        point(0.052 * q, -0.051 - 0.018 * q**1.5),
    )


def locks(sc, r, style, coat):
    """Tufts follow the normal of the rump and the white bib."""
    A, B, _ = r.axes
    a = np.linspace(0, 1, 9)
    cream = sc.mat("fff6e1", "eac3a7", 0.84, 1, warm=0.65)
    for i in (-1, 1):
        for j in range(4 if style == "C" else 2):
            for root, axis, x, y, sign, m in [
                (r.hip, A, 0.104, -0.068, -1, coat),
                (r.shoulder, B, 0.091, 0.058, 1, cream),
            ]:
                p = root + axis @ vec(
                    i * x, y, (0.046 if sign < 0 else -0.012) - j * 0.020
                )
                tip = axis @ vec(
                    i * (0.052 if style == "C" else 0.038),
                    0.029 * sign,
                    -0.027 - j * 0.003,
                )
                sc.line(
                    p + a[:, None] * tip + np.outer(np.sin(a * pi), [0, 0, -0.008]),
                    0.024 * (1 - a**1.42) + 0.0003,
                    m,
                    10,
                )


def face(
    sc,
    blink,
    ears,
    mouth,
    tongue,
    h,
    gaze=(0, 0),
    worried=False,
    style=DOG_STYLE,
    t=0,
    profile=0,
    surprise=0,
    happy=0,
    drink=False,
):
    if style == "NOW":
        return original(sc, blink, ears, mouth, tongue, h, gaze, worried)
    w, height, _, _, snout, r, flare, gold, dark = STYLES[style]
    _, p, n, f, mask = skull(style, max(0.0027, h))
    sc.mesh(
        p,
        n,
        f,
        sc.mat(gold, dark, 1.14, 71, alt="fff6e1", altshadow="eac3a7", warm=0.67),
        mask,
    )
    ink = sc.mat("211524", width=0, group=71, lit=1, cast=False)
    light = sc.mat("ffffff", width=0, group=71, lit=1, cast=False)
    blush = sc.mat("ff9c88", "f27f73", 0, 71, 0.61, False, warm=0.74)
    q = np.linspace(-1, 1, 23)
    radial = 1 - q * q
    for j, i in enumerate((-1, 1)):
        angle, tip = ears[j]
        twitch = max(0, cos(t * 4.4 + i)) ** 26 * sin(34 * t + i)
        ear(
            sc,
            i,
            angle + flare - 0.19 * surprise + 0.11 * twitch,
            tip - 0.15 * twitch,
            None,
            (gold, dark),
        )
        eye, pink, brow, smile, frown = features(style, i)
        sc.surface(pink, blush)
        # When turning away, the bridge of the nose hides the distant eye.
        far = np.clip((-i * profile - 0.49) / 0.245, 0, 1)
        ang = -i * (0.46 + 0.48 * max(0, i * profile))
        raised = brow + [0, -0.045 * far, 0.016 * surprise]
        if worried or surprise > 0.2:
            sc.line(
                raised
                + np.stack(
                    [
                        i * 0.020 * q,
                        0.004 - 0.009 * q,
                        0.006 * radial + (-0.013 if worried else 0.002) * q,
                    ],
                    -1,
                ),
                0.001 + 0.003 * radial,
                sc.mat("854030", width=0, lit=0.91, cast=False),
            )
        else:
            sc.oval(
                raised,
                (0.019, 0.004, 0.008),
                sc.mat("ffe4aa", width=0, group=71, lit=0.95, cast=False),
                rz(-i * 0.48) @ rx(0.43),
            )
        op = 1 - max(blink, happy)
        R = rz(ang)
        center = eye + vec(0.002 * gaze[0], 0.003 - 0.064 * far, 0.001 * gaze[1])
        if op < 0.12:
            sc.line(
                center
                + np.stack(
                    [
                        r * 0.93 * q,
                        0.006 - 0.005 * q * q,
                        (0.016 if happy > 0.5 else -0.008) * radial,
                    ],
                    -1,
                )
                @ R.T,
                0.0015 + 0.0034 * radial,
                ink,
            )
        else:
            size = r * (1 + 0.10 * surprise)

            def oval(x, y, z, a, b, c, m, num=24, mask=-1):
                sc.oval(
                    center + R @ vec(x, y, z * op) * size,
                    np.array([a, b, c * op]) * size,
                    m,
                    R,
                    n=num,
                    mask=mask,
                )

            oval(
                0,
                0,
                0,
                1,
                0.57,
                1.055,
                sc.mat(
                    "311b29",
                    "311b29",
                    0,
                    71,
                    1,
                    False,
                    alt="a55332",
                    altshadow="a55332",
                ),
                36,
                -globe(36)[:, 2] - 0.41,
            )
            oval(0, 0.12, 0.07, 0.861, 0.485, 0.873, ink, 32)
            for x, y, z, a in [
                (0.31, 0.557, 0.37, 0.282),
                (-0.31, 0.569, -0.26, 0.122),
                (0.071, 0.449, -0.707, 0.070),
            ]:
                oval(x, y, z, a, 0.069, a, light)
        if surprise < 0.45:
            line = (frown if worried else smile).copy()
            line[:, 1] += 0.001
            sc.line(line, np.linspace(0.00265, 0.0016, len(line)), ink)
    # Rounded triangular nose and a short philtrum.
    z = -0.026 + 0.0023 * sin(29 * t) * max(0, cos(4 * t))
    g = globe(36)
    from look import lattice

    nose = g * [0.025, 0.016, 0.016]
    nose[:, 0] *= 1 + 0.39 * g[:, 2]
    sc.mesh(
        nose + [0, snout, z],
        g,
        lattice(19, 36),
        sc.mat("382737", "23192b", 0.44, 7, 0.58),
    )
    sc.oval(
        (0.004, snout + 0.014, z + 0.007),
        (0.009, 0.0025, 0.003),
        sc.mat("b6a1a2", width=0, lit=0.95, cast=False),
    )
    sc.line([(0, snout + 0.002, z - 0.011), (0, snout + 0.002, -0.055)], 0.0021, ink)
    if surprise >= 0.45:
        sc.oval((0, snout, -0.071), (0.013, 0.006, 0.015), ink)
    elif mouth > 0.06 and not worried:
        sc.oval(
            (0, snout - 0.007, -0.063),
            (0.038, 0.009, 0.023 * mouth),
            sc.mat("542030", width=0, group=71, lit=0.9),
        )
    if tongue > 0.04 and not worried and surprise < 0.45:
        a, b = np.mgrid[0:1:18j, 0 : 2 * pi : 33j]
        width = 0.022 * (1 + 0.18 * a) * np.sqrt(1 - np.maximum(0, (a - 0.5) * 2) ** 2)
        reach = (0.172 if drink else snout + 0.014) - snout
        tip = np.stack(
            [
                width * np.cos(b),
                snout - 0.005 + (reach + 0.005) * np.sin(a * 1.81) + 0.006 * np.sin(b),
                -0.064 - a * (0.053 if drink else 0.046) * tongue,
            ],
            -1,
        )
        sc.surface(tip, sc.mat("ff97a0", "ff778b", 0.5, 8, 0.83, warm=0.77))
        sc.line(
            tip[3:11, 8] + [0, 0.001, 0],
            0.001,
            sc.mat("cd4961", width=0, group=8, lit=0.92),
        )


def dog(sc, r, at=(0, 0, 0), yaw=0, h=0.004, support=None, style=DOG_STYLE, **acting):
    return draw(sc, r, at, yaw, h, support, style=style, acting=acting)


def perform(r, yaw, t, cam):
    """Aim in camera space without changing a planted pad or the path of the nose."""
    from acting import between, ease, pulse

    if DOG_STYLE == "NOW":
        return {}
    A, B, C = r.axes
    # Room for the ears in the corner, and for the sleeping pup beside the partition.
    if 49 <= t < 57.95:
        r.head[0] -= 0.044 * ease(t, 53.70, 54.16)
    if 94.76 <= t < 98.73:
        r.head[0] += 0.025 * ease(t, 94.76, 95.54)
    if t < 5.17 and t > 3.75:
        r.head[0] -= 0.016 * between(t, 3.75, 4.59, 0.25)
    view = rz(-yaw) @ cam.B[2]
    drink = 138.94 <= t < 148.87
    asleep = ease(t, 94.76, 95.54) if t < 98.73 else 0
    # Unroll the face toward the open side of the bed. Keep the ears still
    # when the narrator points out that they do not twitch.

    v = C.T @ view
    az = atan2(v[0], v[1])
    k = between(abs(az), 0.68, 2.92, 0.82) * (1 - ease(view[2], 0.87, 0.999))
    near = between(t, 140, 142.4, 0.45) + between(t, 145.39, 149, 0.65)
    turn = (
        np.sign(az) * k * (0.61 + 0.43 * ease(abs(az), 1.6, 2.32)) * (1 - 0.77 * near)
    )
    turn *= 1 - asleep
    if 102.05 <= t < 107.23:
        turn *= 1 - between(t, 103.15, 105.8, 0.45)
    if t < 5.17 or 136.77 <= t < 138.94:
        turn *= 0.44
    tilt = 0.135 * (
        pulse(t, 164.2, 0.56) - pulse(t, 28.85, 0.52) + pulse(t, 8.04, 0.57)
    )
    pitch = (
        0.43 * between(t, 36.4, 45.34, 0.67)
        + 0.52 * between(t, 77.78, 86.37, 0.91)
        + 0.30 * between(t, 168, 170, 0.46)
        + 0.32 * between(t, 100.07, 102.05, 0.52)
    )
    # The floor plan is filmed vertically. Lift the muzzle as the puppy
    # follows the pawprints, then relax into the existing sleeping pose.
    pitch += 0.87 * between(t, 88.27, 95.54, 0.80)
    pitch += 0.36 * between(t, 58.0, 59.19, 0.22)
    C = rz(-turn) @ C @ ry(tilt) @ rx(pitch)
    if 3.0 <= t < 4.30:
        # Let us see the eyes before he turns his back and ducks through.
        glance = between(t, 2.99, 4.30, 0.32)
        C = rz(-0.62 * glance) @ C @ rx(0.15 * glance)
    if 5.17 <= t < 5.92:
        r.head[2] -= 0.026
    r.axes = (A, B, C)
    profile = (C.T @ view)[0]
    surprise = max(pulse(t, z, 0.34) for z in (6.98, 27.28, 53.48, 122.63, 142.06))
    happy = max(
        between(t, a, b, 0.18)
        for a, b in [
            (5.59, 5.98),
            (30.05, 30.94),
            (65.14, 65.76),
            (163.06, 163.92),
            (175.83, 176.61),
        ]
    )
    if happy > 0.1:
        r.mouth = max(r.mouth, happy)
        r.tongue = max(r.tongue, 0.95 * happy)
    if r.worried:
        r.blink *= 0.73
    if asleep:
        r.blink = max(r.blink, asleep)
    r.wag += 0.22 * sin(t * 12) * (1 - r.blink)
    stretch = 0.013 * sin(5 * t) + 0.045 * surprise + 0.029 * happy
    if r.feet:
        stretch += 0.022 * sin(19 * t)
    return dict(
        t=min(t, 95.54) if asleep else t,
        drink=drink,
        profile=profile,
        happy=happy,
        surprise=surprise,
        stretch=stretch,
    )
