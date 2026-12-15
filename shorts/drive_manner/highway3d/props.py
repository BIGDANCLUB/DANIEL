"""Macro metalwork and the second-row golf prop."""

from common import *


def scratched():
    n = 1024
    rng = np.random.default_rng(5)
    r = Random(3)
    field = (
        noise(rng, n, n, 72)
        + noise(rng, n, n, 18) * 0.83
        + noise(rng, n, n, 5) * 0.49
        + noise(rng, n, n, 1) * 0.29
    )
    pits = noise(rng, n, n, 2)
    cuts = np.zeros((n, n), np.float32)
    for i in range(1700):
        x, y = r.randrange(n), r.randrange(n)
        radius = r.expovariate(1 / 43)
        a = r.gauss(0.34 if i % 2 else 1.68, 0.21)
        cv2.line(
            cuts,
            (x, y),
            (int(x + cos(a) * radius), int(y + sin(a) * radius)),
            r.uniform(0.23, 0.97),
            1 if i % 6 else 2,
        )
    rust = np.clip((field + 1.56) * -3, 0, 1)
    brush = 154 + noise(rng, n, n, 38, 1) * 9 + field * 16 + cuts * 97 + pits * 7
    layer = np.stack([brush, brush + 3, brush + 7], 2)
    patina = np.array([126, 67, 31]) + (13 * field + pits * 14)[:, :, None]
    pic('Flaked zinc', layer + (patina - layer) * rust[:, :, None], 96)
    depth = 0.15 * field + cuts * 0.38 + rust * 0.63 + pits * 0.095
    gy, gx = np.gradient(depth)
    normal = unit(np.stack([gx, -gy, np.ones_like(gx)], 2))
    pic('Scoring', 127 * normal + 128, 94)
    pic(
        'Oxidation',
        np.stack(
            [
                233 - rust * 52 + field * 6,
                102 + rust * 114 + field * 11 - cuts * 59 + pits * 9,
                235 - rust * 212,
            ],
            2,
        ),
        96,
    )
    mat('Scrap', diff='Flaked zinc', nor='Scoring', arm='Oxidation', tile=0.185, rough=1, metal=1, both=True)
    mat('Fracture', 'eaedf1', 0.287, 0.91, nor='Scoring', tile=0.081, both=True)
    mat('Dark steel', '676461', 0.38, 0.78, nor='Scoring', tile=0.064)
    mat('Threads', '9d9483', 0.32, 0.92, nor='Scoring', tile=0.056)
    mat('Scale', '884a24', 0.84, 0.21, nor='Scoring', tile=0.047)


def scrap():
    scratched()
    with node('Bracket'):
        # Stamped foot, sheared and folded flange, ground contact at y=0.
        box('Scrap', 0, 0.005, 0, 0.241, 0.01, 0.127, 0.0022, step=0.015)
        box('Scrap', -0.055, 0.014, 0.039, 0.119, 0.009, 0.035, 0.0016, step=0.015)
        edge = [
            (-0.118, 0.026),
            (-0.099, 0.032),
            (-0.084, 0.043),
            (-0.065, 0.036),
            (-0.051, 0.049),
            (-0.044, 0.064),
            (-0.036, 0.058),
            (-0.013, 0.076),
            (-0.002, 0.072),
            (0.036, 0.125),
            (0.041, 0.069),
            (0.053, 0.078),
            (0.056, 0.049),
            (0.069, 0.034),
            (0.081, 0.038),
            (0.09, 0.016),
        ]

        def tab(t, q):
            return V(
                [[x, 0.006 + (y - 0.006) * t, -0.052 + 0.041 * t * t + 0.026 * x * t + q] for x, y in edge]
            )

        tt = np.linspace(0, 1, 13)
        for s in [-1, 1]:
            p = V([tab(t, s * 0.004) for t in tt])
            surface('Scrap', p, p[:, :, :2] / 0.183, rev=s < 0)
        surface('Fracture', [tab(1, 0.004), tab(1.015, 0), tab(1, -0.004)])
        for j in (0, -1):
            surface('Fracture', V([[tab(t, -0.004)[j], tab(t, 0.004)[j]] for t in tt]))
        for i, (x, z, h) in enumerate([(-0.076, 0.031, 0.033), (0.077, 0.017, 0.053)]):
            y = 0.0185 if not i else 0.01
            with pose((x, y, z)):
                cyl('Scale', 0, 0.0006, 0, 0.028, 0.001, 35)
                cyl('Dark steel', 0, 0.0025, 0, 0.026, 0.0042, 42, b=0.0005)
                cyl('Scrap', 0, 0.011, 0, 0.021, 0.015, 6, b=0.0011)
                cyl('Threads', 0, h * 0.5, 0, 0.011, h, 32, b=0.00092)
                cyl('Dark steel', 0, h, 0, 0.008, 0.00024, 24)
                n = int((h - 0.02) / 0.003 * 26)
                tube(
                    'Fracture',
                    [
                        (0.0109 * sin(k * tau / 26), 0.019 + k * 0.003 / 26, 0.0109 * cos(k * tau / 26))
                        for k in range(n)
                    ],
                    0.0012,
                    5,
                )
                for s in [-1, 1]:
                    torus('Scale', 0, 0.0046, 0, 0.022 + s * 0.001, 0.00061, 32, 5)
        # A curled shaving on one end, a fretted lip on the other.
        p = bez(
            [0.077, 0.008, -0.024], [0.136, 0.012, -0.025], [0.137, 0.039, -0.033], [0.117, 0.053, -0.042], k=19
        )
        surface('Scrap', [p, p + Z * 0.019])
        for d in (0, 0.019):
            tube('Fracture', p + Z * d, 0.0012, 6)
        for x in np.linspace(-0.096, 0.091, 17):
            tube('Fracture', [(x, 0.0091, 0.063), (x + 0.0115, 0.009, 0.0626)], 0.00044, 5)
    save('debris', 64)


def leather():
    rng = np.random.default_rng(171)
    n = 512
    a = noise(rng, n, n, 2.33)
    y, x = np.mgrid[:n, :n]
    quilt = np.minimum(abs((x + y + 48) % 128 - 64), abs((x - y) % 128 - 64))
    seam = np.exp(-(quilt**2) / 16)
    grad = np.gradient(a * 0.17 - seam * 2.7 + 0.82 * np.sin(np.minimum(28, quilt) * pi / 56))
    normal = unit(np.stack([-grad[1], grad[0], np.ones_like(a)], 2))
    pic('Grain', 127 * normal + 128, 96)
    mat('Navy hide', '172944', 0.435, 0.06, nor='Grain', tile=0.185, coat=0.19, cr=0.39)
    mat('Ivory hide', 'f3eedc', 0.427, 0.06, nor='Grain', tile=0.22, coat=0.23, cr=0.4)
    mat('Piping', 'b84025', 0.355, 0.08, coat=0.32)
    mat('Webbing', '182131', 0.695)
    mat('Inlay', '080e15', 0.82)
    mat('Carbon', '222830', 0.27, 0.49)
    mat('Shaft', 'e0e4e3', 0.163, 0.969)
    mat('Iron', 'bfc5c9', 0.268, 0.9)
    mat('Face', '767a7c', 0.401, 0.79)
    mat('Slider', 'c39c5a', 0.254, 0.92)
    mat('Thread', 'ebe3d9', 0.72)


def golf():
    leather()
    with node('Bag'):
        lathe(
            'Navy hide',
            0,
            0,
            0,
            [
                (0.09, 0.017),
                (0.123, 0.037),
                (0.124, 0.115),
                (0.117, 0.41),
                (0.124, 0.67),
                (0.134, 0.806),
                (0.129, 0.839),
                (0.117, 0.849),
                (0.107, 0.841),
                (0.105, 0.737),
            ],
            64,
        )
        cyl('Webbing', 0, 0.031, 0, 0.129, 0.062, 48, b=0.008)
        cyl('Inlay', 0, 0.756, 0, 0.106, 0.011, 42)
        for y, r in [(0.063, 0.126), (0.092, 0.125), (0.716, 0.13), (0.746, 0.134), (0.826, 0.131)]:
            torus('Piping', 0, y, 0, r, 0.004, 56)
        for y, r in [(0.075, 0.126), (0.733, 0.13), (0.795, 0.132)]:
            lathe(
                'Ivory hide',
                0,
                0,
                0,
                [(r, y - 0.009), (r + 0.002, y - 0.008), (r + 0.002, y + 0.008), (r, y + 0.009)],
                52,
            )
        torus('Webbing', 0, 0.835, 0, 0.122, 0.014, 64, 10)
        for x in [-0.04, 0.04]:
            box('Webbing', x, 0.824, 0, 0.011, 0.034, 0.211, 0.004)
        box('Webbing', 0, 0.824, -0.007, 0.223, 0.033, 0.012, 0.005)
        for side in [-1, 1]:
            with pose(r=ry(side * 0.96)):
                # Curved accessory pockets with contrast welting, zipper chain and slider.
                for y0, h in [(0.257, 0.278), (0.536, 0.213)]:
                    with pose((0, y0, 0.124)):
                        box('Ivory hide', 0, 0, 0, 0.164, h, 0.082, 0.038, step=0.018)
                        path = []
                        for i in range(4):
                            a = i * pi * 0.5
                            for t in np.linspace(a, a + pi / 2, 9):
                                u = 0.048 * (1 if i in [0, 3] else -1) + cos(t) * 0.023
                                v = (h * 0.5 - 0.044) * (1 if i in [0, 1] else -1) + sin(t) * 0.027
                                path.append(V([u, v, 0.036 - 0.006 * (u / 0.071) ** 6]))
                        tube('Piping', path + [path[0]], 0.0034, 6)
                        tube(
                            'Carbon',
                            [(0.045, t, 0.042) for t in np.linspace(-h * 0.36, h * 0.36, 10)],
                            0.0037,
                            6,
                        )
                        for t in np.arange(-h * 0.34, h * 0.341, 0.005):
                            box('Slider', 0.046, t, 0.046, 0.007, 0.002, 0.001)
                        with pose((0.045, h * 0.34, 0.049), rz(0.41)):
                            box('Slider', 0, -0.012, 0, 0.01, 0.029, 0.004, 0.0015)
                            box('Inlay', 0, -0.019, 0.002, 0.005, 0.009, 0.001)
        for y in [0.287, 0.626]:
            box('Webbing', 0, y, 0.124, 0.057, 0.057, 0.026, 0.011)
            for s in (-1, 1):
                ell('Slider', s * 0.015, y, 0.14, 0.005, 0.005, 0.003, 12, 6)
        handle = bez([0, 0.285, 0.137], [0, 0.319, 0.219], [0, 0.519, 0.211], [0, 0.621, 0.139], k=28)
        tube('Webbing', handle, 0.017, 10)
        tube('Ivory hide', handle[4:-4], 0.019, 12)
        for s in (-1, 1):
            tube('Piping', handle[4:-4] + X * s * 0.019, 0.0027, 5)
            for t in np.linspace(0.105, 0.704, 75):
                a = s * 0.422
                d = 0.122 + 0.013 * abs((t - 0.39) / 0.37) ** 2
                box('Thread', d * sin(a), t, d * cos(a), 0.0014, 0.004, 0.001)
        for i in range(15):
            with pose(r=ry(i * tau / 15)):
                box('Inlay', 0, 0.028, 0.13, 0.013, 0.035, 0.006, 0.002)
    with node('Clubs'):
        # Ferrules, hosels, grooved club faces, a wood and a knit cover.
        for j, (x, z, h) in enumerate(
            [
                (-0.076, 0.038, 1.035),
                (-0.011, 0.035, 1.09),
                (0.074, 0.021, 1.005),
                (0.071, -0.043, 0.952),
                (0.016, -0.052, 1.187),
                (-0.066, -0.057, 1.221),
            ]
        ):
            with pose((x, 0.755, z), rz(-x * 1.1) @ rx(z * 0.77)):
                l = h - 0.755
                cyl('Shaft', 0, l / 2, 0, 0.006, l, 14)
                cyl('Carbon', 0, l - 0.049, 0, 0.008, 0.043, 16)
                torus('Piping', 0, l - 0.056, 0, 0.008, 0.0014, 14, 5)
                if j < 4:
                    with pose((0, l, 0), ry([-0.57, 0.64, 1.509, 2.42][j]) @ rz(-0.274)):
                        beam('Iron', (0, -0.045, 0), (0.013, -0.003, 0), 0.019, 0.018, 0.006)
                        box('Iron', 0.047, 0.008, 0, 0.098, 0.052, 0.018, 0.007, step=0.014)
                        box('Face', 0.048, 0.01, 0.009, 0.08, 0.036, 0.003, 0.001)
                        for v in np.linspace(-0.005, 0.025, 10):
                            box('Iron', 0.049, v, 0.011, 0.071, 0.0012, 0.0009)
                        box('Carbon', 0.047, 0.009, -0.009, 0.072, 0.027, 0.003, 0.001)
                elif j == 4:
                    ell('Carbon', 0.028, l, 0, 0.069, 0.054, 0.061, 32, 16)
                    ell('Iron', 0.041, l + 0.009, 0.049, 0.049, 0.03, 0.012, 28, 14)
                    for v in np.linspace(-0.009, 0.024, 6):
                        box('Face', 0.041, l + v, 0.061, 0.059, 0.001, 0.002)
                else:
                    lathe(
                        'Ivory hide',
                        0,
                        0,
                        0,
                        [
                            (0.018, l - 0.185),
                            (0.019, l - 0.143),
                            (0.028, l - 0.076),
                            (0.054, l - 0.033),
                            (0.06, l + 0.021),
                            (0.056, l + 0.041),
                            (0.039, l + 0.062),
                            (0, l + 0.069),
                        ],
                        32,
                    )
                    for v, rad in [(-0.16, 0.019), (-0.149, 0.019), (-0.132, 0.021), (0.032, 0.059)]:
                        torus('Piping', 0, l + v, 0, rad, 0.004, 24, 6)
    save('golf', 40)


if __name__ == '__main__':
    scrap()
    golf()
