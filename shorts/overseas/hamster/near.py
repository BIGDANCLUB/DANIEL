"""Near planes for the vertical close-ups, built with the same 3D materials."""

from props import *


def folds(s, p, size, angle, color):
    # Kink the centre of each strip and turn the corners up.
    with at(s, p, rz(angle), size):
        path = np.array(
            [
                [-0.5, 0, 0.09],
                [-0.28, 0, 0.015],
                [0.09, 0, 0.19],
                [0.37, 0, 0.012],
                [0.5, 0, 0.045],
            ]
        )
        grid = np.stack([path + [0, -0.135, 0], path + [0, 0.135, 0.026]])
        s.surface(grid, s.mat(color, "dcb58d", 0.37, 45), False)


def foreground(s, cam, kind, edge, seednum):
    """Use a steeper viewing angle at the near edge of a cutaway.
    Units in the local frame are multiples of the width of the shot.
    """
    rnd = random.Random(seednum)
    # Anchor the near plane to the shot's right axis. Avoid a flat-on
    # view of the vertical section even in the low wheel shots.
    origin = (
        cam.o
        + cam.B[1] * ((edge - 960) * cam.span / 1080)
        + cam.B[2] * (cam.span * 2.5)
    )
    frame = np.stack([cam.B[0], -cam.B[2], -cam.B[1]], axis=1)
    desk = kind in ("desk", "measure", "sticks")
    theta = 0.51 if desk else 0.625
    roll = 0.062 * sin(seednum * 7.1)
    with at(s, origin, frame @ ry(roll) @ rx(theta), cam.span):
        bare = kind in ("bare", "tray")
        material = (
            s.mat("ce8d68", "965d4a", 0.44, 20)
            if desk
            else (
                s.mat("22c8c5", "1e8a99", 0.44, 27)
                if bare
                else s.mat("ffe9ce", "e1bda2", 0.16, 9)
            )
        )
        front = -(1815 - edge) / 1080 / sin(theta)
        length = 1.62 if desk else -front
        s.box((0, -length / 2, -0.045), (1.4, length, 0.09), material)
        if desk:
            for x in range(13):
                s.box(
                    (sin(x * 19) * 0.51, -0.05 - 0.091 * x, 0.002),
                    (0.15 + 0.1 * sin(x), 0.006, 0.002),
                    s.mat("ac684b", width=0),
                )
            if kind in ("measure", "sticks"):
                # Unnumbered ruler on the workbench. No implied dimension.
                side = 1 if kind == "measure" else -1
                y = -(1660 - edge) / 1080 / sin(theta)
                with at(s, (side * 0.254, y - 0.01, 0.021), rz(side * 0.42)):
                    s.box(
                        (0, 0, 0),
                        (0.72, 0.139, 0.035),
                        s.mat("ffce61", "be6c36", 0.71, 51),
                    )
                    for j in range(-16, 17):
                        height = 0.065 if j % 5 == 0 else 0.032
                        s.box(
                            (j * 0.02, 0.067 - height / 2, 0.019),
                            (0.004, height, 0.003),
                            s.mat("704129", width=0),
                        )
                    s.cylinder((-0.338, 0, 0.018), (-0.338, 0, 0.022), 0.012, "83452e")
                stick(s, (-side * 0.36, y + 0.086, 0.004), -0.52 * side, 0.30, 0.045)
                stick(s, (-side * 0.44, y - 0.15, 0.004), -0.36 * side, 0.36, 0.047)
                return
            # folded blue cloth with a stitched border
            with at(s, (-0.31, -0.72, 0.017), rz(0.27)):
                s.box(
                    (0, 0, 0), (0.62, 0.56, 0.032), s.mat("508bbd", "355383", 0.6, 48)
                )
                for j in range(10):
                    s.box(
                        (0.27, 0.212 - j * 0.048, 0.017),
                        (0.007, 0.027, 0.003),
                        s.mat("b2e6eb", width=0),
                    )
            with at(s, (-0.385, -0.616, 0.035), size=1.54):
                dish(s, (0, 0, 0))
            folds(s, (0.33, -0.73, 0.025), 0.42, 0.64, "fff2db")
            folds(s, (0.37, -0.79, 0.039), 0.37, -0.37, "fffaec")
            return
        if bare:
            for i in range(4):
                u = np.linspace(-1, 1, 32)
                s.line(
                    np.stack(
                        [u * 0.57, -0.198 - 0.049 * i + 0.058 * u * u, u * 0 + 0.003], 1
                    ),
                    0.005,
                    s.mat("46dbcf", width=0),
                )
        if not bare:
            for i in range(83):
                x = rnd.uniform(-0.55, 0.55)
                y = rnd.uniform(0.012, -front - 0.072)
                size = (0.032 + 0.127 * y) * rnd.uniform(0.66, 1.3)
                color = rnd.choice(["fffaed", "fff1d8", "e6b78e", "f8d7b4", "fff9e5"])
                if i % 4 == 0:
                    folds(s, (x, -y, 0.001), size, rnd.uniform(0, pi), color)
                else:
                    s.box(
                        (x, -y, 0.0035),
                        (size, 0.32 * size, 0.006),
                        s.mat(color, width=0.19, group=9),
                        rz(i * 2.4),
                    )
        side = 1 if seednum % 2 else -1
        y = (1610 - edge) / 1080 / sin(theta)
        if kind == "tray":
            with at(s, (-0.385, -y + 0.049, 0.002), size=1.27):
                dish(s, (0, 0, 0))
            for j in range(5):
                seed(s, (0.28 + 0.034 * j, -y + 0.095 * sin(j * 4), 0.014), j + 0.36)
        if kind in ("bowl", "bare"):
            with at(s, (side * 0.46, -y - 0.083, 0.002), size=1.62):
                dish(s, (0, 0, 0))
            for j in range(3):
                seed(
                    s,
                    (side * (0.14 + 0.06 * j), -y - 0.12 * sin(j * 4), 0.014),
                    j + 0.36,
                )
        if not bare:
            for j in range(12):
                folds(
                    s,
                    (
                        -side * (0.3 + 0.135 * cos(j * 2.4)),
                        -y - 0.12 * sin(j),
                        0.007 + 0.009 * j,
                    ),
                    0.225 + 0.045 * sin(4 * j),
                    j * 2.4,
                    ["fff3dd", "fffdf3", "ffdcba"][j % 3],
                )
        if kind == "folds":
            for j in range(5):
                folds(
                    s,
                    (
                        side * (0.31 + 0.1 * sin(3 * j)),
                        -y - 0.12 * cos(j),
                        0.008 + j * 0.009,
                    ),
                    0.236,
                    j * 1.846,
                    "fff3db",
                )
            for j in range(3):
                seed(
                    s,
                    (side * (0.108 + 0.056 * j), -y - 0.096 * sin(j * 4), 0.014),
                    j + 0.36,
                )
        if kind == "chew":
            stick(s, (side * 0.37, -y, 0.015), -0.63 * side, 0.41, 0.055)
        # Rolled lip, highlight and recessed band on the viewer's side.
        for h, z, color in [
            (0.42, -0.18, "178b99"),
            (0.066, 0.021, "26c8c3"),
            (0.012, 0.058, "94f6e9"),
        ]:
            s.box((0, front, z), (1.32, 0.097, h), s.mat(color, width=0.67, group=49))
