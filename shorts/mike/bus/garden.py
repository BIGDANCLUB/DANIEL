"""Evening street, with a loose canopy that lets the warm horizon through."""

from stage import *


def garden():
    panorama(True)
    rng = random.Random(151)
    wood = mat("302b34", 0.88)
    verts = []
    faces = []

    def twig(p, vec, r, depth):
        q = p + vec
        rod(p, q, r, wood)
        if depth:
            for j in range(3 if depth == 2 else 2):
                direction = vec.normalized() + V(
                    (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.51, 0.57))
                )
                twig(
                    q,
                    direction.normalized() * vec.length * rng.uniform(0.57, 0.84),
                    r * 0.56,
                    depth - 1,
                )
        else:
            for j in range(27):
                v = q + V((rng.gauss(0, 0.23), rng.gauss(0, 0.19), rng.gauss(0, 0.16)))
                base = len(verts)
                s = rng.random() * 6.28
                x = V((cos(s), sin(s), rng.uniform(-0.81, 0.81))) * 0.115
                y = V((-sin(s), cos(s), rng.uniform(-0.72, 0.72))) * 0.047
                verts.extend([v - x, v + y, v + x, v - y])
                faces.append((base, base + 1, base + 2, base + 3))

    for x, y in [
        (-6.3, -3.23),
        (-7.63, 1.18),
        (-6.24, 5.1),
        (-3.15, 6.4),
        (0.16, 6.79),
        (4.86, 6.16),
        (-8.78, 8.61),
        (-1.67, 11.85),
    ]:
        p = V((x, y, 1.025 + rng.random() * 0.81))
        rod((x + 0.1, y, -0.66), p, 0.16, wood)
        for j in range(5):
            d = j * 2.396
            twig(p, V((0.72 * cos(d), 0.72 * sin(d), rng.uniform(0.38, 1.3))), 0.069, 4)
    canopy = mesh((0, 0, 0), verts, faces, mat("132938", light=0.38))
    canopy.visible_shadow = False
    for j in range(8):
        a = j * 0.344 + 0.87
        x, y = 17 * cos(a), 17 * sin(a)
        house = obj(None, (x, y, -0.52))
        house.rotation_euler.z = a - pi / 2
        box((0, 0, 1.63), (5.72, 4.11, 3.36), "263245", 0.06, house)
        for sign in (-1, 1):
            box((sign * 1.55, 0, 3.86), (3.55, 4.62, 0.22), "101a26", 0.03, house).rotation_euler.y = (
                sign * 0.41
            )
        for k in range(-1, 2):
            c = rng.choice(["f7a75b", "ffb96b", "f9d0a7", "6a91bd"])
            box(
                (k * 1.77, -2.1, 1.87),
                (1.11, 0.09, 1.44),
                mat(c, light=rng.uniform(0.58, 2.54)),
                0.04,
                house,
            )
            for w, h in [(0.053, 1.44), (1.13, 0.062)]:
                box((k * 1.77, -2.16, 1.87), (w, 0.08, h), "2f303d", 0.008, house)
        rod((x * 0.62, y * 0.62, -1), (x * 0.62, y * 0.62, 2.28), 0.058, "21323e")
        cyl((x * 0.62, y * 0.62, 2.38), 0.156, 0.29, mat("ffbd6f", light=4.2))
        cyl((x * 0.62, y * 0.62, 2.55), 0.205, 0.045, "18263a")
    box((-5, 4, -0.38), (40, 32, 0.3), "152132")


def curtains(p, angle, width, height):
    base = obj(None, p)
    base.rotation_euler.z = angle
    # Warm room seen through a dark wood frame. Half-drawn, pleated side curtains.
    box((0, 0.034, 0), (width, 0.043, height), mat("83472b", light=0.37), 0.01, base)
    silk = mat("d1a477", light=0.19)
    for sign in [-1, 1]:
        points = []
        quads = []
        for j in range(25):
            z = j / 24 - 0.5
            for i in range(55):
                u = i / 54
                x = sign * width * (0.5 - u * (0.294 + 0.075 * cos(5 * z + 3.96)))
                wave = sin(9 * pi * u + 0.37 * sin(5 * z))
                points.append((x, -0.018 + 0.017 * wave, height * z))
                if i * j:
                    k = len(points) - 1
                    quads.append((k - 56, k - 55, k, k - 1))
        mesh((0, 0, 0), points, quads, silk, base)
    x = (0.124 if angle else -0.116) * width
    rod((x, -0.029, -height * 0.5), (x, -0.029, 0.071), 0.011, "654126", base)
    cyl((x, -0.031, 0.074), 0.118 * width, 0.169 * height, mat("ffc280", light=1.71), base)
    rod((x, -0.038, -height * 0.496), (x, -0.038, -height * 0.31), 0.068, "734d37", base)
    lamp((0, -0.091, 0.12), 5.6, "ffb05a", 0.23, par=base)
