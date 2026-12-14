from mesh import *
from finish import BAYS, WIDTH, DEPTH, STOP_Z


def stop(x, z, rng):
    with pose((x, 0, z), ry(rng.uniform(-0.018, 0.018))):
        # Precast wheel stop. Tapered shoulders, pin recesses, rubber pad & reflectors.
        c = rng.uniform(0.75, 1.0)
        box("Rubber", 0, 0.004, 0, 0.554, 0.008, 0.127)
        profiles = [
            (0.005, 0.301, 0.081),
            (0.014, 0.307, 0.087),
            (0.045, 0.307, 0.087),
            (0.106, 0.279, 0.048),
            (0.114, 0.269, 0.04),
        ]
        for i in range(4):
            with pose(r=ry(i * pi * 0.5)):
                q = []
                for h, a, b in profiles:
                    if i % 2:
                        a, b = b, a
                    q.append([[-a, h, b], [0, h, b], [a, h, b]])
                surface("Cement", q, c=c)
        box("Cement", 0, 0.113, 0, 0.536, 0.0023, 0.079, c=c)
        for dx in [-0.205, 0.205]:
            cyl("Grate", dx, 0.1146, 0, 0.016, 0.0018, 12)
            cyl("Zinc", dx, 0.1159, 0, 0.0095, 0.0029, 6)
            with pose((dx, 0.075, 0.068), rx(-0.562)):
                box("Zinc", 0, 0, 0, 0.093, 0.039, 0.005, 0.001)
                box("Paint", 0, 0, 0.003, 0.083, 0.029, 0.003, c="f4bc48")
                for j in [-0.025, -0.015, -0.005, 0.005, 0.015, 0.025]:
                    box("Paint", j, 0, 0.0049, 0.0015, 0.026, 0.0008, c="fbe5a2")


def drain(x, z, length, y=0):
    with pose((x, y, z)):
        box("Iron", 0, 0.0005, 0, length, 0.001, 0.235)
        for sign in [-1, 1]:
            box("Cement", 0, 0.002, sign * 0.173, length, 0.005, 0.112, c=0.79)
            box("Zinc", 0, 0.004, sign * 0.115, length, 0.007, 0.015)
        for dz in [-0.067, 0, 0.067]:
            box("Grate", 0, 0.003, dz, length, 0.004, 0.005)
        count = round(length / 0.035)
        for i in range(count):
            k = i * length / count - length / 2 + 0.006
            box("Zinc", k, 0.005, 0, 0.006, 0.006, 0.217, c=0.81 if i % 27 else 0.54)
            if i % 27 == 0:
                box("Grate", k, 0.007, 0, 0.023, 0.003, 0.22)


def cover(x, z, y=0):
    with pose((x, y, z), ry(0.3)):
        cyl("Iron", 0, 0.001, 0, 0.355, 0.003, 64)
        cyl("Grate", 0, 0.002, 0, 0.336, 0.003, 64)
        for r, t in [(0.345, 0.003), (0.322, 0.003), (0.304, 0.002), (0.1, 0.003), (0.077, 0.002)]:
            torus("Grate", 0, 0.0037, 0, r, t, 60, 5, c=1.6)
        for rad, num in [(0.136, 18), (0.2, 26), (0.266, 34)]:
            for j in range(num):
                with pose(r=ry(tau * (j + 0.5 * (num == 26)) / num)):
                    for a in [-1, 1]:
                        with pose((a * 0.012, 0.005, rad), ry(a * 0.62)):
                            box("Grate", 0, 0, 0, 0.008, 0.004, 0.038, c=1.62)
        for dx in [-0.285, 0.285]:
            box("Black", dx, 0.0046, 0, 0.023, 0.003, 0.065)
            box("Zinc", dx, 0.006, 0, 0.024, 0.003, 0.011)
        cyl("Grate", 0, 0.004, 0, 0.025, 0.006, 24, c=1.5)
        for i in range(6):
            with pose(r=ry(tau * i / 6)):
                ell("Grate", 0, 0.004, 0.05, 0.009, 0.004, 0.018, 8, 4, c=1.7)


def parking_sign():
    with node("Rule_sign", (1.54, 0.112, 1.08)):
        for dx in [-0.357, 0.357]:
            box("Cement", dx, 0.055, 0, 0.225, 0.11, 0.251, 0.009)
            cyl("Zinc", dx, 1.085, 0, 0.026, 2.03, 14)
            cyl("Iron", dx, 0.17, 0, 0.033, 0.16, 14)
            for h in [1.53, 2.07]:
                cyl("Zinc", dx, h, 0, 0.035, 0.035, 14)
        for h in [1.53, 2.07]:
            box("Zinc", 0, h, 0.032, 1.03, 0.035, 0.026, 0.005)
        box("Rail", 0, 1.80, 0.057, 1.113, 0.81, 0.034, 0.012)
        panel("Parking rule", 0, 1.8, 0.075, 1.094, 0.782)
        for i in [-1, 1]:
            for j in [-1, 1]:
                ell("Zinc", 0.508 * i, 1.8 + 0.346 * j, 0.076, 0.008, 0.008, 0.004, 8, 4)


def lot():
    rng = Random(1234)
    with node("Parking_surface"):
        u, v = np.meshgrid(np.linspace(0, 1, 35), np.linspace(0, 1, 24))
        p = np.stack([(u - 0.5) * WIDTH, v * 0, v * DEPTH], -1)
        surface("Parking", p, np.stack([u, v], -1), rev=True, uv2=p[:, :, [0, 2]] / 2.27)
        box("Cement", 0, -0.083, 6.9, 22, 0.15, 14)
        drain(0, 13.69, 21.95)
        drain(0, 1.955, 15.78)
        cover(3.39, 8.44)
        cover(-8.36, 5.1)
        for x in BAYS:
            for j in (-1, 1):
                stop(x + 0.73 * j, STOP_Z, rng)
        for i in [-1, 1]:
            for k in range(22):
                box(
                    "Cement",
                    i * 10.86,
                    0.064,
                    -6.78 + k * 0.94,
                    0.19,
                    0.149,
                    0.935,
                    0.01,
                    c=rng.uniform(0.72, 0.98),
                )
            box("Block", i * 11.12, 0.34, -0.15, 0.26, 0.72, 16.4, step=1)
            box("Cement", i * 11.12, 0.727, -0.15, 0.301, 0.075, 16.45)
            for j in range(9):
                cyl("Iron", i * 11.12, 0.993, -7.95 + j * 1.99, 0.023, 0.48, 8)
            for h in [0.85, 1.17]:
                box("Zinc", i * 11.12, h, 0, 0.032, 0.027, 16)
            for j in range(120):
                box("Zinc", i * 11.12, 1, -7.94 + j * 0.134, 0.009, 0.32, 0.012)
    with node("Apron"):
        box("Cement", 0, 0.014, 0.835, 15.2, 0.174, 1.788, 0.016, step=1.1)
        box("Pavers", 0, 0.107, 0.822, 15.172, 0.014, 1.77, step=0.19)
        box("Cement", 0, 0.084, 1.708, 15.19, 0.067, 0.052, 0.007)
        for i in range(29):
            box("Cement", i * 0.52 - 7.28, 0.008, 1.736, 0.516, 0.021, 0.045)
        box("Cement", 0, 0.033, 1.777, 2.52, 0.066, 0.173, 0.008)
        box("Cement", 0, 0.124, 0.045, 1.89, 0.042, 0.294, 0.008)
        box("Rubber", 0, 0.118, 0.567, 1.17, 0.009, 0.679, 0.003)
        box("Canvas", 0, 0.124, 0.567, 1.12, 0.006, 0.635, c="48574a")
        for i in range(27):
            box("Canvas", 0, 0.127, 0.27 + 0.0228 * i, 1.1, 0.0024, 0.007, c="35463a")
    parking_sign()
