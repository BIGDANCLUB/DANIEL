"""文字を使わず、罫線・印・透かしで見せる小道具。"""

import random
from math import sin, cos, pi
import kit as K
from stage import box, cyl, ball, ring, Batch, light, loft, grid


def sheet(p, c, yaw=0, pay=False):
    o = K.empty(c, p)
    o.rotation_euler.z = yaw
    box(o, (0, 0, 0), (0.21, 0.297, 0.001), "paper")
    b = Batch()
    rr = random.Random(48 if pay else 34)

    def mark(x, y, w, d, m="slate"):
        b.box((x, y, 0.0006), (w, d, 0.00014), m)

    for i in range(6):
        mark((i - 2.5) * 0.013, 0.121, 0.009, 0.009, "ink")
    mark(0, 0.092, 0.177, 0.012, "teal" if not pay else "wine")
    for j in range(16):
        y = 0.081 - 0.013 * j
        mark(0, y, 0.176, 0.00066)
        if j == 15:
            continue
        for k in range(5):
            for a in range(rr.randint(2, 5)):
                mark(-0.082 + k * 0.035 + a * 0.005, y - 0.006, 0.0036, rr.uniform(0.002, 0.005))
    for k in range(6):
        mark(-0.088 + 0.0352 * k, -0.016, 0.0006, 0.2)
    b.build("register", o)
    if pay:
        seal(o, (0.057, -0.113, 0.001), 0.018)
    else:
        for x in (-0.083, -0.034, 0.015, 0.065):
            box(o, (x, 0.105, 0.00055), (0.028, 0.002, 0.0001), "ink")
    return o


def seal(p, c, r):
    o = K.empty(c, p)
    ring(o, (0, 0, 0), r, r * 0.061, "red")
    ring(o, (0, 0, 0), r * 0.84, r * 0.021, "red")
    for i in range(3):
        box(o, ((i - 1) * r * 0.424, 0, 0), (r * 0.09, r * 1.09, 0.00026), "red")
        box(o, ((i - 1) * r * 0.424, (i - 1) * r * 0.24, 0.00007), (r * 0.358, r * 0.096, 0.00027), "red")
    return o


def stack(c, n, theta, pay=False):
    p = K.empty(c)
    p.rotation_euler.z = theta
    rr = random.Random(n)
    for i in range(n):
        box(
            p,
            (rr.uniform(-0.004, 0.004), rr.uniform(-0.004, 0.004), i * 0.003 + 0.0014),
            (0.211, 0.296, 0.00285),
            "paper" if i % 4 else "pearl",
            0.0003,
            (0, 0, rr.uniform(-0.041, 0.041)),
        )
    sheet(p, (0, 0, n * 0.003), 0.016, pay)
    return p


def pen(p, c, yaw=0):
    q = K.empty(c, p)
    q.rotation_euler.z = yaw
    for z, r, h, m, top in (
        (-0.071, 0.00045, 0.014, "gold", 0.0052),
        (-0.057, 0.0052, 0.098, "ox", 0.006),
        (0.04, 0.0063, 0.003, "gold", None),
        (0.043, 0.006, 0.031, "wine", None),
        (0.074, 0.006, 0.002, "gold", None),
    ):
        cyl(q, (0, z, 0), r, h, m, top, (-pi / 2, 0, 0))
    box(q, (0, 0.056, 0.006), (0.0026, 0.035, 0.002), "gold", 0.0006)
    return q


def card(p):
    box(p, (0, 0, 0), (0.094, 0.0012, 0.056), "white", 0.00048)
    box(p, (-0.034, -0.00071, 0.016), (0.011, 0.00034, 0.011), "wine", 0, (0, 0.77, 0))
    for i in range(5):
        box(p, (-0.014 + i * 0.007, -0.00074, 0.003), (0.0043, 0.00032, 0.0051), "ink")
    for j in range(3):
        box(p, (0.017, -0.00073, -0.011 - j * 0.004), (0.042 - j * 0.008, 0.00034, 0.0013), "slate")


def case(p, c, opened=False):
    q = K.empty(c, p)
    box(q, (0, 0, -0.034), (0.501, 0.346, 0.068), "leather", 0.015)
    box(q, (0, 0, -0.003), (0.496, 0.344, 0.008), "chrome", 0.003)
    box(q, (0, 0, 0.001), (0.479, 0.327, 0.006), "black", 0.003)
    lid = K.empty((0, 0.17, 0), q)
    box(lid, (0, -0.17, 0.028), (0.502, 0.346, 0.056), "leather", 0.015)
    box(lid, (0, -0.17, 0.002), (0.456, 0.302, 0.011), "wine", 0.005)
    for s in (-1, 1):
        box(q, (s * 0.159, -0.177, -0.008), (0.052, 0.012, 0.046), "brass", 0.005)
        box(q, (s * 0.075, -0.199, -0.011), (0.015, 0.061, 0.022), "steel", 0.004)
    box(q, (0, -0.229, -0.011), (0.164, 0.024, 0.028), "leather", 0.009)
    if opened:
        for i in (-1, 0, 1):
            for j in range(4):
                money(q, (i * 0.153, (j - 1.5) * 0.078, 0.006))
        lid.rotation_euler.x = -1.89
    return q, lid


def money(p, c):
    q = K.empty(c, p)
    for i in range(6):
        box(q, (0, 0, i * 0.004), (0.144, 0.069, 0.00386), "bank" if i % 2 else "paper", 0.0006)
    box(q, (0, 0, 0.022), (0.134, 0.061, 0.00072), "green")
    box(q, (0, 0, 0.0225), (0.128, 0.056, 0.0007), "bank")
    for s in (-1, 1):
        ball(q, (s * 0.042, 0, 0.023), (0.015, 0.021, 0.0006), "green")
        ring(q, (s * 0.042, 0, 0.0236), 0.011, 0.0007, "bank")
    box(q, (0, 0, 0.011), (0.031, 0.071, 0.026), "canvas", 0.001)
    box(q, (0.009, 0, 0.025), (0.002, 0.071, 0.001), "wine")
    return q


def shred(nf):
    box(None, (0, 0, 0.7), (0.396, 0.285, 0.107), "steel", 0.026)
    box(None, (0, -0.037, 0.752), (0.316, 0.048, 0.009), "black", 0.004)
    box(None, (0, -0.147, 0.716), (0.061, 0.005, 0.009), "signal")
    a = sheet(None, (0, -0.04, 0.836))
    a.rotation_euler.x = pi / 2
    K.key_loc(a, 1, (0, -0.04, 0.864))
    K.key_loc(a, 25, (0, -0.04, 0.59))
    K.show(a, 1, 15)
    for j in range(21):
        p = K.empty(((j - 10) * 0.01, -0.048, 0.65))
        grid(
            p,
            [[(x, 0.012 * sin(i * 0.45 + j * 0.3), -i * 0.018) for x in (-0.0047, 0.0047)] for i in range(18)],
            "paper",
        )
        K.key_scale(p, 1, (1, 1, 0.09))
        K.key_scale(p, 25, 1)
    for x in (-0.185, 0.185):
        box(None, (x, 0, 0.49), (0.028, 0.23, 0.32), "ink")
    # 同じ紙片を火の中に散らす
    rr = random.Random(72)
    cyl(None, (2, 0, 0.22), 0.211, 0.25, "steel", 0.265)
    cyl(None, (2, 0, 0.47), 0.263, 0.01, "black")
    ring(None, (2, 0, 0.48), 0.26, 0.009, "chrome")
    for j in range(44):
        box(
            None,
            (2 + rr.uniform(-0.15, 0.15), rr.uniform(-0.12, 0.12), rr.uniform(0.49, 0.55)),
            (0.017, 0.172, 0.002),
            rr.choice(["paper", "ash", "walnut"]),
            0,
            (rr.random(), 0, j),
        )
    for i in range(34):
        x, y = 2 + rr.uniform(-0.169, 0.169), rr.uniform(-0.14, 0.14)
        p = K.empty((x, y, 0.49))
        loft(
            p,
            [
                (0, 0.013, 0.01),
                (0.05, 0.042, 0.032),
                (0.14, 0.027, 0.028, 0.02, 0),
                (0.21, 0.013, 0.014, -0.023, 0),
                (0.31, 0, 0, 0.04, 0),
            ],
            rr.choice(["hot", "ember", "flame"]),
            0.22,
            n=9,
        )
        for f in range(22, nf + 5, 4):
            K.key_scale(p, f, (1, 1, rr.uniform(0.34, 1.36)))
            K.key_rot(p, f, (rr.uniform(-0.2, 0.2), rr.uniform(-0.3, 0.4), 0))
    for i in range(125):
        x, y = rr.uniform(1.81, 2.18), rr.uniform(-0.16, 0.16)
        o = box(None, (x, y, 0.46), (0.004, 0.003, 0.008), rr.choice(["ash", "black", "hot", "flame"]))
        f = rr.randrange(7, nf)
        K.key_loc(o, f)
        K.key_loc(o, f + 24, (x + 0.11, y + 0.07, rr.uniform(0.82, 1.28)))
        K.key_rot(o, f)
        K.key_rot(o, f + 24, (7, 1, 4))
    light((2, -0.12, 0.72), (2, 0, 0.46), 12, "ff651c", 0.32)


def meal():
    for a in (0, 2.06, -2.06):
        q = K.empty((0, 0, 0.762))
        q.rotation_euler.z = a
        for x, y, r in ((-0.12, 0.216, 0.087), (0.09, 0.254, 0.067)):
            p = K.empty((x, y, 0), q)
            loft(
                p,
                [(0, 0.041, 0.041), (0.014, 0.046, 0.046), (0.034, r * 0.94, r * 0.94), (0.082, r, r)],
                "wine" if x > 0 else "white",
            )
            ball(p, (0, 0, 0.066), (r * 0.96, r * 0.96, 0.041 if x < 0 else 0.009), "paper" if x < 0 else "brass")
            ring(p, (0, 0, 0.082), r, 0.002, "gold")
        for x in (0.218, 0.232):
            cyl(q, (x, 0.133, 0.006), 0.003, 0.215, "walnut", 0.005, (-pi / 2, 0, 0.12))
        cyl(q, (-0.267, 0.24, 0), 0.037, 0.109, "teal", 0.043)
    cyl(None, (0, 0, 0.76), 0.148, 0.022, "pearl", 0.16)
    for i in range(19):
        ball(
            None,
            (0.082 * cos(i), 0.086 * sin(i), 0.796 + 0.013 * sin(5 * i)),
            (0.045, 0.032, 0.024),
            ("moss", "pine", "c14d1d")[i % 3],
        )


def paper_fold():
    q = K.empty((0, 0, 0.491))
    q.rotation_euler.z = -0.21
    for i in range(7):
        box(q, (0, 0, 0.001 * i), (0.311, 0.378, 0.001), "paper", 0, (0, 0, 0.004 * i))
    b = Batch()
    for j in range(8):
        b.box(((j - 3.5) * 0.03, 0.14, 0.0072), (0.022, 0.035, 0.00048), "ink")
    rr = random.Random(78)
    for k in range(6):
        for i in range(49):
            if k < 3 and i < 16:
                continue
            b.box(
                (-0.12 + k * 0.048, 0.107 - 0.0056 * i, 0.0072),
                (rr.uniform(0.028, 0.044), 0.0022, 0.00042),
                "slate",
            )
    b.box((-0.076, 0.068, 0.0073), (0.138, 0.091, 0.0006), "slate")
    for i in range(8):
        h = rr.uniform(0.013, 0.077)
        b.box((-0.137 + 0.017 * i, 0.024 + h / 2, 0.0077), (0.016, h, 0.0004), "ink")
    b.build("newsprint", q)
    grid(
        q,
        [[(-0.156, -0.19, 0.009), (0.015, -0.19, 0.009)], [(-0.156, -0.023, 0.009), (-0.156, -0.023, 0.009)]],
        "pearl",
    )
    return q


def medal():
    p = K.empty()
    for i in range(16):
        box(p, (0, 0, 0), (0.009, 0.067, 0.003), "gold", 0.001, (0, 0, i * pi / 16))
    cyl(p, (0, 0, 0.001), 0.022, 0.003, "wine")
    ring(p, (0, 0, 0.004), 0.022, 0.002, "gold")
    for i in range(8):
        ball(
            p,
            (0.01 * cos(i * pi / 4), 0.01 * sin(i * pi / 4), 0.005),
            (0.004, 0.008, 0.002),
            "gold",
            (0, 0, i * pi / 4),
        )
    cyl(p, (0, 0, 0.004), 0.006, 0.004, "pearl")
    ring(p, (0, 0.035, 0), 0.006, 0.0017, "gold")
    box(p, (0, 0.068, 0), (0.04, 0.061, 0.002), "wine")
    for x in (-0.013, 0.013):
        box(p, (x, 0.068, 0.0012), (0.004, 0.061, 0.001), "gold")
    box(p, (0, 0.098, 0), (0.046, 0.005, 0.006), "brass", 0.001)
    return p
