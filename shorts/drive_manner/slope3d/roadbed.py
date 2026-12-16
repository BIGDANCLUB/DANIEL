"""Sloping approach, corner splays, cross street, road paint and drainage."""

import itertools

from geometry import (
    GRADE,
    LANE,
    STOP,
    Random,
    V,
    X,
    Y,
    Z,
    add,
    atan2,
    box,
    cos,
    cv2,
    cyl,
    level,
    mat,
    math,
    node,
    noise,
    np,
    original,
    pi,
    pic,
    pose,
    rx,
    ry,
    sheet,
    sin,
    surface,
    torus,
    tube,
)

r = Random(203)
rng = np.random.default_rng(318)


def surfacing():
    # Two scales, broad tyre deposits and patches, then small aggregate in a separate UV set.
    w, h = 1536, 4608
    x = (np.arange(w, dtype="f") / w * 8 - 4)[None, :]
    z = (np.arange(h, dtype="f") / h * 24)[:, None]

    def grain(source, n):
        a = original(source, size=n).mean(2, dtype="f")
        return np.tile(a - a.mean(), (h // n, w // n))

    chip = grain("clean_asphalt", 768)
    road = 83 + chip * 0.92 + grain("asphalt_04", 1536) * 0.53 + grain("asphalt_02", 512) * 0.29
    road += noise(rng, w, h, 96, 203) * 3.4 + noise(rng, w, h, 9, 94) * 2.25
    road -= 24 * np.exp(-(((abs(x) - 3.8) / 0.24) ** 2))
    road += (x > 0.05) * 2.3
    for base in [-LANE, LANE]:
        road -= 6 * np.exp(-(((x - base) / 0.43) ** 2))
        for s in [-1, 1]:
            a = x - base - 0.693 * s + 0.038 * np.sin(z * 0.524 + s)
            road -= 13 * np.exp(-((a / 0.26) ** 2)) - 7 * np.exp(-((a / 0.106) ** 2))
    for i in range(4):
        # Faded patches with a narrow repaired joint.
        u, v, a, b = [
            (124, 440, 230, 651),
            (965, 2144, 332, 403),
            (301, 3082, 465, 456),
            (1186, 4120, 305, 347),
        ][i]
        q = road[v : v + b, u : u + a]
        q[:] = q * 0.92 + chip[v : v + b, u : u + a] * 0.11
        cv2.rectangle(road, (u, v), (u + a, v + b), 50.0, 2)
    for i in range(47):
        u, v = r.randrange(40, w - 40), r.randrange(90, h - 250)
        pts = np.cumsum(rng.normal([r.uniform(-2.9, 3.6), 6.4], [2.9, 3.6], (r.randrange(7, 66), 2)), 0)
        cv2.polylines(road, [np.int32(pts + [u, v])], False, r.uniform(32, 61), r.choice([1, 2]))
    pic("Bitumen", np.stack([road * 1.017, road * 1.006, road * 0.992], 2), 94)
    arm = original("clean_asphalt", "arm").copy()
    arm[:, :, 2] = 0
    mat(
        "Asphalt",
        diff="Bitumen",
        nor=pic("Chippings", original("clean_asphalt", "nor_gl", 2048)),
        arm=pic("Aggregate", arm),
        strength=0.73,
        second=True,
        rough=0.92,
        ao=0,
        cast=False,
    )
    flake = noise(rng, 1024, 1024, 2.8) * 0.72 + noise(rng, 1024, 1024, 1) * 0.56
    flake += noise(rng, 1024, 1024, 28) * 0.32
    color = original("clean_asphalt").mean(2)
    color = np.where(flake > -1.73, 196 + (color - color.mean()) * 0.82 + flake * 13, 112 + flake * 11)
    mat(
        "Painted stripe",
        diff=pic("Weathered paint", np.stack([color * 1.02, color * 1.01, color * 0.963], 2)),
        nor="Chippings",
        strength=0.42,
        tile=1.43,
        rough=0.81,
        ao=0,
        cast=False,
    )
    mat("Sidewalk", "cac7bd", 0.88, diff="Cement", nor="Cement normal", tile=2.96, strength=0.5)


def road():
    surfacing()
    # Continuous ground beneath the corner cuts and between the stepped lots.
    with node("Subgrade"):
        x, z = np.meshgrid(
            np.linspace(-132, 132, 67), np.r_[8, 0, np.linspace(-1, -7, 13), -10, -22, -69, -145, -245]
        )
        surface("Sidewalk", np.stack([x, level(z) - 0.049, z], 2), np.stack([x, z], 2) / 3.47, c=0.79)
        # Continue the road surface under both triangular splays.
        for sign in [-1, 1]:
            points = V([[4 * sign, -0.001, 0], [5.39 * sign, -0.001, 0], [4 * sign, 0.008, -1.39]])
            add(
                "Asphalt",
                points,
                Y,
                [[0, 1, 2]] if sign == 1 else [[0, 2, 1]],
                points[:, [0, 2]] / 8,
                uv2=points[:, [0, 2]] / 2.42,
            )
    with node("Approach"):
        x, z = np.meshgrid(
            np.linspace(-4, 4, 17), np.r_[np.linspace(0, -6, 31), np.arange(-7, -146, -1), -240]
        )
        surface(
            "Asphalt",
            np.stack([x, level(z), z], 2),
            np.stack([(x + 4) / 8, z / 24], 2),
            uv2=np.stack([x, z], 2) / 2.42,
        )
    with node("CrossStreet"):
        x, z = np.meshgrid(np.r_[-200, np.linspace(-70, 70, 71), 200], np.linspace(8, 0, 17))
        surface(
            "Asphalt",
            np.stack([x, z * 0, z], 2),
            np.stack([z / 8, -x / 24], 2),
            uv2=np.stack([x, z], 2) / 2.42,
        )
    with node("Lines"):
        # All longitudinal paint follows the same height function as the asphalt.
        def mark(x, z, w, d, color=1, angle=0):
            a, b = np.meshgrid(
                [-0.5 * w, 0.5 * w], np.linspace(d / 2, -d / 2, max(2, 1 + math.ceil(d / 0.27)))
            )
            u = x + a * cos(angle) + b * sin(angle)
            v = z - a * sin(angle) + b * cos(angle)
            surface(
                "Painted stripe",
                np.stack([u, level(v) + 0.0023, v], 2),
                np.stack([u, v], 2) / 1.43,
                color,
            )

        for s in [-1, 1]:
            mark(s * 3.5, -73.54, 0.143, 136.62)
            mark(s * 3.5, -1.595, 0.143, 0.245)
            for y in [0.48, 7.52]:
                sheet("Painted stripe", (s * 74, 0.0023, y), X * (134 if y < 1 else 147.98), -Z * 0.14)
            sheet("Painted stripe", (s * 19.3, 0.0023, 4), X * 25, -Z * 0.15)
            for j in range(13):
                sheet("Painted stripe", (s * (35 + 8 * j), 0.0023, 4), X * 4, -Z * 0.15)
            sheet("Painted stripe", (s * 8.84, 0.0023, 4 + s * 1.764), X * 0.43, -Z * 3.31)
        mark(0, -18.9, 0.155, 27.1)
        for j in range(14):
            mark(0, -36 - j * 8, 0.152, 4)
        mark(1.796, STOP, 3.41, 0.456)
        # Zebra stripes are parallel to the direction of travel.
        for i in range(9):
            mark((i - 4) * 0.862, -3.29, 0.451, 3.12)
        # Japanese left/right turn arrow. No straight exit at this junction.
        for z in [-18.3, -29.7]:
            mark(LANE, z, 0.166, 3.27)
            mark(LANE, z + 1.58, 1.65, 0.158)
            for sign in [-1, 1]:
                tri = V(
                    [
                        [sign * 1.149, 0, 1.58],
                        [sign * 0.556, 0, 2.035],
                        [sign * 0.762, 0, 1.58],
                        [sign * 0.556, 0, 1.125],
                    ]
                ) + [LANE, 0, z]
                tri[:, 1] = level(tri[:, 2]) + 0.0026
                faces = np.array([[0, 2, 1], [0, 3, 2]])
                add("Painted stripe", tri, Y, faces if sign == 1 else faces[:, ::-1])
    sidewalks()
    manholes()


def sidewalks():
    # Vertical installations stay plumb. Only the sidewalk, curb stones and drains follow the grade.
    for sign in [-1, 1]:
        with node("Footpath" + ("L" if sign > 0 else "R")):

            def top(z):
                return level(z) + np.interp(
                    z, [-9, -5.6, -4.4, -2.2, -1.32, 0], [0.14, 0.14, 0.035, 0.035, 0.14, 0.14]
                )

            xx, zz = np.meshgrid(
                [4, 4.29, 5.51, 5.93, 6.2], np.r_[np.linspace(0, -6, 49), np.linspace(-6.5, -144, 276)]
            )
            xx = sign * (xx + np.clip(1.32 + zz, 0, None) * (6.2 - xx) / 2.2)
            surface(
                "Sidewalk", np.stack([xx, top(zz), zz], 2), np.stack([xx, zz], 2) / 2.96, rev=sign < 0
            )
            # Swept curb on the cut-back corner. A flush ramp meets the crosswalk.
            for z in np.arange(-143.5, -1.5, 1.0):

                def slope(z):
                    return math.atan2(level(z - 0.5) - level(z + 0.5), 1)

                with pose((sign * 3.873, level(z), z), rx(slope(z))):
                    box(
                        "Cement",
                        0,
                        -0.035,
                        0,
                        0.257,
                        0.081,
                        0.998,
                        c=0.64,
                        off=(r.random(), r.random()),
                    )
                    if (z + 1.5) % 11 == 0:
                        box("Iron", 0, 0.008, 0, 0.236, 0.009, 0.54)
                        for j in range(-7, 8):
                            box("Zinc", 0, 0.015, j * 0.034, 0.232, 0.014, 0.011)
                        for dx in [-0.095, 0, 0.095]:
                            box("Grate", dx, 0.014, 0, 0.009, 0.015, 0.529)
                if z < -7 and (z + 0.5) % 3 == 0:
                    with pose((sign * 5.12, top(z), z), rx(slope(z))):
                        box("Cement", 0, 0.0002, 0, 2.12, 0.002, 0.012, c=0.34)
            points = [(sign * 3.977, z) for z in np.r_[np.arange(-144, -7), np.linspace(-7, -1.32, 12)]]
            points += [(sign * 4.40, -0.897), (sign * 4.83, -0.467), (sign * 5.32, 0.023)]
            points += [(sign * x, 0.023) for x in np.arange(6.32, 104, 1)]
            for (x, z), (x1, z1) in itertools.pairwise(points):
                a, b = V([x, top(z), z]), V([x1, top(z1), z1])
                with pose(
                    (a + b) * 0.5,
                    ry(atan2(x1 - x, z1 - z))
                    @ rx(-math.atan2(b[1] - a[1], math.hypot(x1 - x, z1 - z))),
                ):
                    box(
                        "Cement",
                        0,
                        -0.084,
                        0,
                        0.169,
                        0.182,
                        np.linalg.norm(b - a) - 0.005,
                        0.013 if abs(x) < 7 and z > -43 else 0,
                        c=r.uniform(0.78, 1),
                        off=(0, r.random()),
                    )
            box("Sidewalk", sign * 54.1, 0.031, -1.25, 97.8, 0.217, 2.513)
            # Tactile blocks and warning domes next to the curb cut.
            for k in range(8):
                z = -4.34 + k * 0.30
                with pose(
                    (sign * 4.373, top(z) + 0.004, z),
                    rx(math.atan(-float((top(z + 0.1) - top(z - 0.1)) / 0.2))),
                ):
                    box("Paint", 0, 0, 0, 0.294, 0.016, 0.295, c="d4a038")
                    for a in range(-2, 3):
                        for b in range(-2, 3):
                            cyl("Paint", a * 0.054, 0.01, b * 0.054, 0.013, 0.009, 7, c="e9b74a")

            # Paired white pedestrian rails, with space left for entrances.
        with node("PedestrianRail" + ("L" if sign > 0 else "R")):
            for z in [-12, -33, -56, -79, -102, -125]:
                x = 4.21 * sign
                for dz in [-2.0, 0, 2.0]:
                    with pose((x, top(z + dz), z + dz)):
                        cyl("Rail", 0, 0.405, 0, 0.042, 0.834, 10)
                        cyl("Zinc", 0, 0.029, 0, 0.065, 0.056, 10)
                        cyl("Rail", 0, 0.83, 0, 0.044, 0.027, 10)
                        cyl("Stud", 0, 0.738, 0, 0.043, 0.068, 10)
                for y in [0.31, 0.56, 0.791]:
                    tube("Rail", [(x, top(z + t) + y, z + t) for t in [-2.08, 2.08]], 0.029, 9)


def manholes():
    with node("Drains"):
        for x, z in [
            (2.83, -15.5),
            (-0.9, -28.6),
            (0.71, -43.1),
            (-2.68, -68.3),
            (-2.42, 2.3),
            (13.4, 5.3),
        ]:
            with pose(
                (x, level(z) + 0.003, z), rx(math.atan(GRADE) if z < 0 else 0) @ ry(r.random() * pi)
            ):
                cyl("Tar", 0, 0, 0, 0.359, 0.007, 44)
                cyl("Grate", 0, 0.004, 0, 0.332, 0.009, 52)
                for d in [0.061, 0.206, 0.279, 0.315]:
                    torus("Zinc", 0, 0.008, 0, d, 0.005, 42, 4, c=0.53)
                for j in range(20):
                    with pose(r=ry(j * pi / 10)):
                        box("Metal", 0, 0.009, 0.246, 0.029, 0.004, 0.036, c="555555")
                        box("Metal", 0, 0.009, 0.149, 0.013, 0.004, 0.097, c="595757")
