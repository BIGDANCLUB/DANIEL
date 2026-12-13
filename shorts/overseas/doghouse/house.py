"""Parametric kennel. Local origin at centre of front foundation."""

import random
from dataclasses import dataclass
from math import pi

import numpy as np
from look import BOX, NORMAL, QUADS, SIDES, rx, rz, vec

RAMP_RUN = 0.40
RAMP_RISE = 0.141
CAP_HALF = 0.057


def walkway(y, bed):
    # Rigid deck. Paws step up the last lip onto the straw.
    return RAMP_RISE * np.clip(1 + y / RAMP_RUN, 0, 1) + (bed - RAMP_RISE) * np.clip(
        1 + y / 0.065, 0, 1
    )


@dataclass
class House:
    width: float = 1.42
    depth: float = 1.22
    height: float = 0.805
    lift: float = 0.079
    base: float = 0.062
    pitch: float = 0.112
    eave: float = 0.163
    side_eave: float = 0.082
    entry: float = 0.403
    opening: float = 0.427
    doorway: float = 0.62
    sill: float = 0.065
    divider: float = 0.564
    split: float = 0.136
    flap: tuple | None = (0.0, 0.0)
    lining: float = 0.023
    vent: bool = True
    hood: float = 1
    roof: float | None = 0.0
    straw: float = 0.045
    cut: float = 1.0
    ramp: bool = False
    # Assembly controls. Pull the roof away for a section, independent of its hinges.
    reveal: float = 0
    slide: float = 0
    finish: float = 1
    section: bool = False
    flap_length: float = 1
    straw_age: float = 0
    stay: bool = False
    saw: float | None = None

    @property
    def floor(self):
        return self.base + self.lift

    @property
    def bed(self):
        return self.floor + self.straw

    @property
    def top(self):
        return self.floor + self.height

    def ground(self, y):
        if not self.ramp:
            return 0.0
        return float(walkway(y, self.bed))


def build(sc, c, at=(0, 0, 0), yaw=0):
    old = sc.origin, sc.transform
    sc.origin = sc.origin + sc.transform @ at
    sc.transform = sc.transform @ rz(yaw)
    box = sc.box
    X = c.width / 2
    Y = c.depth
    F = c.floor
    H = c.top
    E = c.entry
    W = c.opening / 2
    L = c.lining
    J = c.finish
    rim = sc.mat("fff2ca", "d5b796", 0.81, 21, warm=0.32)
    oak = sc.mat("e6a46a", "ac654a", 0.69, 24, warm=0.5)
    pine = sc.mat("ffce8b", "cc8765", 0.65, 26, warm=0.55)
    red = sc.mat("cd5043", "8e3341", 0.87, 20, warm=0.36)
    boards = [
        sc.mat(k, "973646", 0.23, 20, warm=0.36)
        for k in ("e95d4e", "ee6853", "e75b48", "ef6651")
    ]
    if c.saw is not None:
        boards = [
            sc.mat(col, "b96441", 0.26, 20, warm=0.36)
            for col in ("f4af61", "ffc277", "f4ab5d", "fbb56c")
        ]
        red = sc.mat("e28849", "974333", 0.87, 20, warm=0.36)
        shadow = sc.mat("bb6b38", "843f34", 0.14, 20)
    else:
        shadow = sc.mat("813243", "672b3c", 0.14, 20)
    roof = sc.mat("307274", "203e52", 0.93, 23)
    zinc = sc.mat("509b98", "284d59", 0.46, 23)
    foot = sc.mat("553d42", "362639", 0.9, 22)
    metal = sc.mat("425569", "293041", 0.69, 25)
    bolt = sc.mat("afc3cc", "7b8696", 0.38, 25)
    foam = sc.mat("f693aa", "c85079", 0.33, 27)
    lining = sc.mat("f9d695", "d3946d", 0.41, 28, warm=0.6)
    snow = sc.mat("fffefa", "c6daf9", 0.56, 35)
    t = 0.042

    def slab(a, b, y0, y1, z0, z1, m, slope=0):
        if min(b - a, y1 - y0, z1 - z0) <= 0.0001:
            return
        box(
            ((a + b) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - slope * (y0 + y1) / 2),
            (b - a, y1 - y0, z1 - z0),
            m,
            tilt=-slope,
        )

    # Piers, sill plate, rim joists and insulated deck
    if c.lift:
        for x in (-X + 0.116, 0, X - 0.116):
            for y in (0.099, Y - 0.099):
                box(
                    (x, y, c.lift / 2),
                    (0.199, 0.182, c.lift),
                    sc.mat("b7b5ae", "80829a", 0.82, 29),
                )
                box((x, y, c.lift - 0.004), (0.205, 0.186, 0.009), foot)
    slab(-X, X, 0, Y, c.lift, c.lift + 0.006, foot)
    for a, b, u, v in [
        (-X, X, 0, 0.021),
        (-X, X, Y - 0.021, Y),
        (-X, -X + 0.025, 0.021, Y - 0.021),
        (X - 0.025, X, 0.021, Y - 0.021),
    ]:
        slab(a, b, u, v, c.lift + 0.006, F - 0.014, foot)
    if L:
        slab(-X + 0.025, X - 0.025, 0.021, Y - 0.021, c.lift + 0.006, F - 0.014, foam)
    for j in range(12):
        slab(
            -X, -X + 2 * X * J, Y * j / 12, Y * (j + 1) / 12 - 0.001, F - 0.014, F, oak
        )
    if c.ramp:
        slope = RAMP_RISE / RAMP_RUN
        for i in range(6):
            y = RAMP_RUN * ((i + 0.5) / 6 - 1)
            box(
                (E, y, RAMP_RISE + slope * y - 0.013),
                (2 * W, RAMP_RUN / 6 - 0.001, 0.026),
                sc.mat(("f8c287", "edb27a")[i % 2], "b17353", 0.54, 26),
                tilt=slope,
            )
        for side in (-1, 1):
            box(
                (E + side * (W - 0.012), -RAMP_RUN / 2, RAMP_RISE / 2 - 0.017),
                (0.024, RAMP_RUN, 0.036),
                foot,
                tilt=slope,
            )
    # Front wall is split at the reveal. All layers have a real opening.
    D = F + c.sill
    U = D + c.doorway
    front = F + c.cut * c.height
    parts = [
        (-X, E - W, F, front),
        (E + W, X, F, front),
        (E - W, E + W, F, min(D, front)),
        (E - W, E + W, U, front),
    ]
    # Leave the seven boards intact until the travelling kerf reaches the base.
    closed = c.saw is not None and c.saw < 1
    if closed:
        parts.append((E - W, E + W, F, U))
    rng = random.Random(11)
    for a, b, z0, z1 in parts:
        slab(a, b, 0, t, z0, z1, red)
        if L:
            slab(a, b, t, t + L, z0, z1, foam)
            slab(a, b, t + L, t + L + 0.008, z0, min(z1, F + c.height * J), lining)
        for j in range(9):
            low = max(z0, F + c.height * j / 9)
            high = min(z1, F + c.height * (j + 1) / 9 - 0.002)
            if high <= low:
                continue
            slab(a, b, -0.013, 0, low, high, boards[j % 4])
            slab(a, b, -0.014, -0.012, low, low + 0.002, shadow)
            if b - a > 0.35:
                for k in range(2):
                    x = rng.uniform(a + 0.08, b - 0.08)
                    z = rng.uniform(low, high)
                    sc.oval(
                        (x, -0.0145, z),
                        (rng.uniform(0.023, 0.078), 0.001, 0.0016),
                        shadow,
                        n=8,
                    )
    for side in [-1, 1]:
        xx = side * (X - t / 2)

        def side_board(x, w, bottom, top, m):
            end = Y if not c.pitch else min(Y, (H - bottom) / c.pitch)
            if end <= 0:
                return
            v = BOX * (w, end, top - bottom) + [x, end / 2, (bottom + top) / 2]
            v[:, 2] = np.minimum(v[:, 2], H - c.pitch * v[:, 1])
            sc.mesh(v[SIDES.ravel()], NORMAL, QUADS, m)

        side_board(xx, t, F, H, red)
        for k in range(9):
            z = F + c.height * k / 9
            side_board(
                side * (X + 0.005), 0.012, z, z + c.height / 9 - 0.002, boards[k % 4]
            )
        if L:
            for m, x, w in [
                (foam, X - t - L / 2, L),
                (lining, X - t - L - 0.004, 0.008),
            ]:
                if m == foam or J:
                    side_board(side * x, w, F, H if m == foam else F + c.height * J, m)
        for y in (0.018, Y - 0.018):
            hi = H - c.pitch * y if y > 0.1 else front
            if hi > F:
                box((side * (X - 0.014), y, (hi + F) / 2), (0.073, 0.080, hi - F), rim)
        slab(side * X - 0.03, side * X + 0.03, 0, Y, H - 0.047, H + 0.002, rim, c.pitch)
    # Rear wall is framed around the vent, including the inner lining.
    vh = H - c.pitch * Y
    vx = -0.27
    vz = vh - 0.156
    rear = [(-X, X, F, vh)]
    if c.vent:
        rear = [
            (-X, vx - 0.127, F, vh),
            (vx + 0.127, X, F, vh),
            (vx - 0.127, vx + 0.127, F, vz - 0.039),
            (vx - 0.127, vx + 0.127, vz + 0.039, vh),
        ]
        for j in range(3):
            box(
                (vx, Y + 0.006, vz + (j - 1) * 0.025),
                (0.252, 0.029, 0.010),
                metal,
                rx(0.36),
            )
        if c.hood:
            box(
                (vx, Y + 0.084 * c.hood, vz + 0.047),
                (0.324, 0.19 * c.hood, 0.026),
                zinc,
                rx(-0.32),
            )
        for side in [-1, 1]:
            if c.hood:
                box(
                    (vx + side * 0.143, Y + 0.066 * c.hood, vz),
                    (0.013, 0.138 * c.hood, 0.098),
                    metal,
                )
    for a, b, z0, z1 in rear:
        slab(a, b, Y - t, Y, z0, z1, red)
        if L:
            slab(a, b, Y - t - L, Y - t, z0, z1, foam)
            slab(
                a,
                b,
                Y - t - L - 0.008,
                Y - t - L,
                z0,
                min(z1, F + c.height * J),
                lining,
            )
    if c.section:
        edge = sc.mat("ffba54", "e58446", 0.68, 32, lit=0.5)
        for x in (-X, X):
            slab(x - 0.031, x + 0.031, 0, Y, H + 0.002, H + 0.009, edge, c.pitch)
        slab(-X, X, Y - 0.074, Y, vh, vh + 0.009, edge)
        for a, b, z0, z1 in parts:
            if z1 > z0:
                slab(a, b, -0.014, t + L, z1, z1 + 0.006, oak if z1 == D else edge)
    if closed and c.saw > 0:
        slot = sc.mat("59282a", width=0, lit=1)
        core = sc.mat("fff9ce", width=0, lit=1)
        path = [
            vec(E - W, -0.021, F),
            vec(E - W, -0.021, U),
            vec(E + W, -0.021, U),
            vec(E + W, -0.021, F),
        ]
        left = c.saw * (2 * c.doorway + 2 * W)
        for a, b in zip(path, path[1:]):
            length = np.linalg.norm(b - a)
            tip = a + (b - a) * min(left / length, 1)
            sc.cylinder(a, tip, 0.013, slot)
            sc.cylinder(a - [0, 0.011, 0], tip - [0, 0.011, 0], 0.005, core)
            left -= length
            if left <= 0:
                break
        for j in range(13):
            u = (c.saw * 5 + j * 0.27) % 1
            chips = tip + vec(
                0.15 * np.cos(23 * j) * u,
                -0.018 - u * 0.08,
                0.145 * np.sin(17 * j) * u - 0.08 * u * u,
            )
            box(
                chips,
                (0.013, 0.008, 0.039 * (1 - u)),
                core if j % 2 else oak,
                rx(j) @ rz(j * 3),
            )
    # Casing, sill nosing and independent leaves on a head rail
    for side in ([] if closed else [-1, 1]):
        slab(
            E + side * (W + 0.023) - 0.023,
            E + side * (W + 0.023) + 0.023,
            -0.032,
            t + 0.003,
            F,
            min(front, U + 0.045),
            rim,
        )
    if front > U and not closed:
        slab(E - W - 0.057, E + W + 0.057, -0.038, 0.016, U, min(U + 0.054, front), rim)
        for side in [-1, 1]:
            sc.cylinder(
                (E + side * (W + 0.021), -0.039, U + 0.024),
                (E + side * (W + 0.021), -0.043, U + 0.024),
                0.007,
                metal,
            )
    if c.sill and front > F:
        slab(E - W, E + W, 0 if c.ramp else -0.04, t + L, D - 0.023, D, oak)
    if c.flap is not None and front > U:
        box((E, 0.009, U - 0.004), (W * 2, 0.02, 0.029), metal)
        length = c.doorway * c.flap_length
        for side, angle in zip([-1, 1], c.flap):
            R = rx(angle)
            p = vec(E + side * W / 2, 0.01, U) + R @ vec(0, 0, -length / 2)
            box(
                p,
                (W - 0.005, 0.008, length - 0.012),
                sc.mat("445368", "2d293e", 0.57, 31),
                R,
            )
            box(
                p + R @ vec(0, -0.006, -length / 2 + 0.024),
                (W - 0.014, 0.005, 0.009),
                metal,
                R,
            )
    if c.divider:
        P = c.split
        z = F + 0.553
        slab(P - 0.019, P + 0.019, t + L, c.divider, F, z - 0.023, oak)
        walnut = sc.mat("713427", "462331", 0.95, 37, lit=0.23)
        slab(P - CAP_HALF, P + CAP_HALF, t + L, c.divider + 0.020, z - 0.023, z, walnut)
        for side in (-1, 1):
            x = P + side * (CAP_HALF - 0.012)
            slab(x - 0.003, x + 0.003, t + L, c.divider + 0.02, z, z + 0.001, oak)
        box((P, c.divider, (F + z - 0.023) / 2), (0.052, 0.037, z - F - 0.023), pine)
        for y in np.arange(t + L + 0.108, c.divider, 0.113):
            box((P, y, (F + z - 0.023) / 2), (0.039, 0.003, z - F - 0.023), foot)
    if c.straw:
        straw = sc.mat(
            "fff2c5" if c.straw_age < 0.5 else "d9bb80",
            "e2c597" if c.straw_age < 0.5 else "b28863",
            0.13,
            34,
            warm=0.58,
        )
        straw2 = [
            sc.mat(k, width=0, group=34, cast=False, warm=0.49)
            for k in ["fff9da", "edd093", "ffffe6", "dbad6b"]
        ]
        inside = X - t - L
        # Keep the traffic lane bare once the two rooms are separated.
        edge = inside - (inside - c.split) * min(1, c.divider / 0.564)
        slab(-inside, edge, t + L, Y - t - L, F, c.bed, straw)
        if edge < inside:
            slab(edge, inside, t + L, Y - t - L, F, c.bed, oak)
        rng = random.Random(84)
        for i in range(540):
            x = rng.uniform(-X + 0.102, X - 0.102)
            y = rng.uniform(0.106, Y - 0.106)
            if x > edge - 0.04:
                continue
            box(
                (x, y, c.bed + 0.001 + rng.uniform(0, 0.003)),
                (rng.uniform(0.026, 0.083), 0.006, 0.001),
                rng.choice(straw2),
                rz(rng.uniform(-pi, pi)),
            )
    # Lid geometry rotates around the hinge pin, including insulation and snow.
    if c.roof is not None:
        pivot = vec(0, Y + 0.022, vh + 0.008)
        for x in (-X * 0.61, X * 0.61):
            box((x, Y + 0.006, vh - 0.041), (0.12, 0.01, 0.091), metal)
            sc.cylinder((x - 0.072, *pivot[1:]), (x + 0.072, *pivot[1:]), 0.012, bolt)
            for dx in (-0.036, 0.036):
                sc.cylinder(
                    (x + dx, Y + 0.01, vh - 0.056),
                    (x + dx, Y + 0.015, vh - 0.056),
                    0.006,
                    bolt,
                )
        saved = sc.origin, sc.transform
        sc.transform = sc.transform @ rx(-c.roof)
        sc.origin = (
            sc.origin
            + saved[1] @ (pivot + [c.slide, 0, c.reveal])
            - sc.transform @ pivot
        )
        a = X + c.side_eave
        slab(-a, a, -c.eave, Y + 0.035, H, H + 0.051, rim, c.pitch)
        slab(
            -a - 0.009,
            a + 0.009,
            -c.eave - 0.013,
            Y + 0.046,
            H + 0.051,
            H + 0.078,
            roof,
            c.pitch,
        )
        for x in np.linspace(-a, a, 10):
            slab(
                x - 0.007,
                x + 0.007,
                -c.eave - 0.013,
                Y + 0.046,
                H + 0.078,
                H + 0.09,
                zinc,
                c.pitch,
            )
        for x in (-X * 0.61, X * 0.61):
            slab(
                x - 0.06,
                x + 0.06,
                Y - 0.07,
                Y + 0.022,
                H - 0.009,
                H + 0.002,
                metal,
                c.pitch,
            )
        if L:
            slab(-X + 0.075, X - 0.075, 0.076, Y - 0.076, H - L, H, foam, c.pitch)
            slab(
                -X + 0.075,
                X - 0.075,
                0.076,
                Y - 0.076,
                H - L - 0.009,
                H - L,
                lining,
                c.pitch,
            )
        if sc.weather in ("winter", "snow"):
            slab(
                -a - 0.016,
                a + 0.016,
                -c.eave - 0.024,
                Y + 0.049,
                H + 0.079,
                H + 0.14,
                snow,
                c.pitch,
            )
            for x in np.linspace(-a + 0.026, a - 0.026, 18):
                sc.oval(
                    (x, -c.eave - 0.021, H + 0.107 + c.eave * c.pitch),
                    (0.086, 0.025, rng.uniform(0.027, 0.048)),
                    snow,
                    n=16,
                )
        sc.origin, sc.transform = saved
        if c.stay or c.roof > 0.35:
            # Pivoting telescopic stay on the hinge side.
            base, tip = rod(c)
            sc.cylinder((-X + t + L, base[1], base[2]), base, 0.022, metal)
            sc.cylinder(base, tip, 0.011, bolt)
            sc.cylinder(base, base * 0.44 + tip * 0.56, 0.016, metal)
            for p in (base, tip):
                sc.oval(p, (0.023, 0.022, 0.022), metal)
    sc.origin, sc.transform = old


def rod(c):
    """Sliding prop attached to left lining and lid underside, in house space."""
    x, y = -c.width / 2 + 0.109, c.depth
    vh = c.top - c.pitch * y
    pivot = vec(0, y + 0.022, vh + 0.008)
    base = vec(x, y - 0.18, vh - 0.163)
    tip = pivot + rx(-c.roof) @ (
        vec(x, y - 0.577, vh + c.pitch * 0.577 - c.lining - 0.019) - pivot
    )
    return base, tip
