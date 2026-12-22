from acting import *


def foyer():
    wood = mat("914c31", 0.39, grain=9)
    brass = mat("cd9559", 0.25, 0.77)
    white = "dfc8a5"
    amber = mat("ffbc6d", light=5)
    for i in range(40):
        box((0, 1.18, i * 0.147), (10, 0.15, 0.144), mat("465664", grain=44), 0.006)
    for i in range(-26, 10):
        box((0, i * 0.24 - 1, -0.046), (9, 0.238, 0.09), mat("785345", grain=10), 0.005)
    for i in [-1, 1]:
        for x in [0.7, 1.31, 2.82]:
            box((x * i, 0.99, 1.35), (0.123, 0.24, 2.75), white, 0.008)
            for h in [0.15, 2.51]:
                box((x * i, 0.95, h), (0.19, 0.32, 0.23), white, 0.006)
        box((i, 1.05, 1.35), (0.59, 0.09, 2.6), amber)
        for j in range(8):
            box((i, 0.99, 0.22 + j * 0.33), (0.61, 0.08, 0.034), white, 0.003)
        for j in range(3):
            box((i * (0.73 + j * 0.27), 0.99, 1.31), (0.027, 0.055, 2.62), white)
        box((i * 1.61, 0.84, 1.88), (0.25, 0.21, 0.42), amber, 0.025)
        for z in (1.62, 2.13):
            box((i * 1.61, 0.84, z), (0.33, 0.29, 0.12), brass, 0.02)
        cyl((i * 1.7, 0.42, 0.23), 0.245, 0.46, wood)
        for j in range(88):
            x, y = random.uniform(-0.27, 0.27), random.uniform(-0.25, 0.25)
            ball(
                (2.46 * i + x, 0.42 + y, 0.52 + random.random() * 0.44),
                (0.13, 0.08, 0.33),
                random.choice(["42724a", "1b4137", "748552"]),
            ).rotation_euler.y = x * 4
    box((0, 1.01, 1.28), (1.35, 0.16, 2.56), wood, 0.012)
    for i in [-1, 1]:
        for z, h in [(0.45, 0.64), (1.45, 1.14), (2.27, 0.31)]:
            for k in range(3):
                box(
                    (i * 0.302, 0.921 - 0.016 * k, z),
                    (0.56 - k * 0.046, 0.035, h - 0.055 * k),
                    wood if k != 1 else "643423",
                    0.014,
                )
    ball((0.52, 0.82, 1.01), (0.084, 0.112, 0.084), brass)
    for i in range(21):
        x = (i - 10) * 0.28
        ball((x, 0.55, 2.52 + 0.15 * sin(x * 3)), (0.052,) * 3, amber)
    lamp((-1, 1, 2.52), 240, "ffae66", 1.38, (0, 0, 1.5))
    lamp((1.3, -1.89, 2.36), 145, "ffdeb9", 1.65, (0, 0, 1.45))
    lamp((-1.6, -1.33, 1.43), 68, "adcfff", 2.2, (0, 0, 1.35))
    lamp((1.2, 0.7, 1.65), 65, "ff9e4e", 0.62)


def home():
    foyer()
    m, e = cast("mike", True), cast("emily")
    rig.embrace(m, e)
    end = [capture(r) for r in (m, e)]
    flow = part(e, "Flow controls").data.shape_keys.key_blocks
    a, b = SHOTS["porch"]
    stop = ROWS[-1][-1][2]

    def step(t, u, n):
        v = (t - a) / (b - a)
        h = (t - b) / (stop - b)
        hold = smooth(h, 0.27, 0.99)
        lock = smooth(h, -0.19, 0.44)
        lift = smooth(h, 0.26, 0.62)
        shift = 0.02 * sin(6 * h) * lift
        for i, r in enumerate((m, e)):
            d = min(0, v - 1.18)
            run = i == 1
            sec = d * (b - a) if not run else min(0, max(-0.93, d * (b - a)))
            yaw = 65 if not run else -106
            speed = 0.91 if not run else 1.49
            gait(r, sec, end[i][0], yaw, speed, 0.99 if not run else 0.65, run, phase=0.64 * i)
            if run and d * (b - a) < -0.93:
                absolute(e, "Head", xyz(3, 0, 29 * smooth(v, 0.28, 0.02)))
            start = capture(r)
            blend(r, start, end[i], lock)
            r.location.x += shift
            r.location.z += lock * (
                0.018
                - 0.092 * sin(pi * clamp(h / 0.61)) ** 2
                + i * (0.065 * lift + 0.045 * sin(pi * lift))
            )
            if i:
                flow["SwayRight"].value = 0.42 + 0.28 * sin(11 * v) * (1 - hold)
                flow["FallForward"].value = 0.42 * sin(lock * pi)
                for side, sg in sides:
                    if lift:
                        rotate(e, side + "Leg", xyz((21 + sg * 10) * lift))
            if lock == 1 and not i:
                update()
                for side, sg in sides:
                    ankle(m, side, (-0.17 + 0.06 * sg, 0.079 + 0.152 * sg, 0.102))
            face(
                r,
                v * 1.24 + i,
                Smile=(0.84 if i else 0.33) * smooth(v, 0.12, 0.95),
                CloseEyes=smooth(h, 0.17, 0.53),
                Relief=0.18 * lock,
                OpenMouth=0.08 * (1 - lock),
            )
        if n == "porch":
            cam((0.65 - 0.51 * u, -6.33 + 2.2 * u, 1.64), (-0.015, 0, 1.23), 31 + 5 * u, -3 + 3 * u)
        else:
            z = smooth(h, 0.28, 1)
            cam(
                (0.38 - 0.25 * z, -3.71 + 1.86 * z, 1.16 + 0.49 * z),
                (0.029 + 0.032 * z, -0.04, 1.01 + 0.57 * z),
                36 + 26 * z,
                2 + 15 * z,
                0.001 * (1 - z),
                3.8,
            )

    return step
