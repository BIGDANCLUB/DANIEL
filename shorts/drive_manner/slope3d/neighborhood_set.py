"""Terraced plots, street trees, utilities and an unbuilt field beyond the rail."""

from geometry import (
    GRADE,
    Random,
    S,
    V,
    Y,
    box,
    cos,
    cyl,
    ell,
    lathe,
    level,
    mat,
    math,
    mix,
    node,
    np,
    panel,
    pi,
    pic,
    pose,
    quad,
    rgb,
    rx,
    ry,
    sin,
    surface,
    tau,
    torus,
    tube,
)

# isort: split
# geometry adds the existing town and highway packages to the search path.
from landscape import leaves
from landscape import tree as distant_tree
from neighborhood import home
from plants import branch_atlas, hedge, tree
from street import pole

r = Random(5407)


def glazing():
    # Divide plaster, trim and glass into distinct optical surfaces. Use a translucent-looking
    # lace drape texture with its own UVs behind the sliding sash, without extra alpha passes.
    v, u = np.mgrid[0:1:384j, 0:1:512j]
    folds = (
        1 + 0.145 * np.sin(127 * u + np.sin(v * 3)) + 0.067 * np.sin(351 * u + 0.71 * np.sin(v * 7.3))
    )
    open_gap = np.minimum(1, np.maximum(0, (abs(u - 0.514) - 0.121 - 0.039 * np.sin(v * pi)) * 24))
    tone = (
        (68 + 106 * open_gap * folds)
        * (0.64 + 0.36 * np.sin(v * 2.54))
        * (1 - 0.26 * (abs(u - 0.5) > 0.447))
    )
    mat(
        "Window panes",
        diff=pic("Sheers", np.stack([tone * 0.94, tone * 0.984, tone], 2)),
        rough=0.17,
        metal=0.53,
        coat=0.87,
        cr=0.087,
    )
    tints = [rgb(c) for c in ["465058", "334148", "40535b", "5f7480"]]
    for (name, material), parts in list(S.objects.items()):
        if material != "Metal" or not name.startswith(("West", "East")):
            continue
        frames = []
        for item in parts:
            xyz, normals, f, uv, c, uv2 = item
            if len(xyz) != 24 or not any(np.array_equal(c[0], color) for color in tints):
                frames.append(item)
                continue
            local = (uv - uv.min(0)) / np.maximum(np.ptp(uv, axis=0), 0.01)
            shade = np.broadcast_to(np.clip(c[0] * 3.36, 0.13, 0.91), xyz.shape)
            S.objects[name, "Window panes"].append((xyz, normals, f, local, shade, uv2))
        S.objects[name, material] = frames


def porch(seed):
    # Rain canopy and a small tiled doorstep, with a different mix of flowerpots per lot.
    rng = Random(seed)
    for k in [-1, 1]:
        tube("Iron", [(0.42 + k * 0.8, 2.72, 0.91), (0.42 + k * 0.8, 2.998, 0.07)], 0.011, 6)
    for k in [-1, 1]:
        for j in range(3):
            box(
                "Plaster",
                0.721 + j * 0.514 - 0.816,
                0.284,
                0.701 + 0.248 * k,
                0.51,
                0.017,
                0.239,
                c="b79f88",
            )
    for k in range(1 + seed % 3):
        x = -1.32 + k * 0.41
        z = 2.453
        h = rng.uniform(0.14, 0.234)
        c = rng.choice(["996b56", "ae8465", "9aa49f"])
        lathe(
            "Paint",
            x,
            0,
            z,
            [
                (0.094, 0),
                (0.135, h),
                (0.143, h),
                (0.146, h + 0.026),
                (0.128, h + 0.028),
                (0.124, h - 0.03),
            ],
            12,
            c=c,
        )
        cyl("Trim", x, h, z, 0.128, 0.01, 12)
        hedge(x, h, z, 0.154, 0.14, rng.uniform(0.213, 0.356), seed + k * 15)
        tint = rng.choice(["f1d8bc", "ebafaa", "c2838a", "e1b55f"])
        for j in range(8):
            a = rng.random() * tau
            org = V([x + cos(a) * 0.13, h + rng.uniform(0.15, 0.28), z + sin(a) * 0.119])
            for m in range(5):
                b = m * tau / 5
                v = V([cos(b), 0.53, sin(b)]) * 0.026
                w = V([-sin(b), 0, cos(b)]) * 0.012
                quad("Petal", org, org + v - w, org + v * 1.45, org + v + w, c=tint)


def houses():
    # Each lot is level even on the 7.5% grade. Low retaining walls step downhill.
    for side, key in [(-1, "West"), (1, "East")]:
        for i in range(13):
            z = -8.1 - i * 10.84 - (0.45 if side > 0 else 0.09)
            y = level(z) + 0.36
            seed = 131 + i * 7 + side * 21 + (9 if side > 0 else 0)
            with node(key + str(i), (side * 8.843, y, z), ry(-side * pi / 2)):
                box("Cement", 0, -0.541, -3.953, 10.837, 1.055, 13.32, c=0.76, step=2.4)
                home(0, 0, 0, seed, 2 if i in ([3, 6, 11] if side > 0 else [2, 8]) else 0, i < 7)
                box("Block", 5.332, 0.342, -1.61, 0.17, 0.782, 8.06)
                box("Cement", 5.332, 0.76, -1.61, 0.2, 0.05, 8.11)
                if i < 8:
                    if i % 3 != 1:
                        porch(seed)
                    # Recessed brass letterbox, intercom and unlettered frosted nameplate.
                    for a, b, w, h, tint in [
                        (1.758, 1.19, 0.328, 0.063, "b2a386"),
                        (1.579, 0.883, 0.082, 0.139, "535254"),
                        (1.579, 0.915, 0.054, 0.041, "16181b"),
                    ]:
                        box("Metal", a, b, 2.354, w, h, 0.027 if b != 0.915 else 0.032, c=tint)
                    for j in range(9):
                        box(
                            "Metal",
                            1.649 + j * 0.026,
                            1.189,
                            2.369,
                            0.011,
                            r.uniform(0.009, 0.028),
                            0.003,
                            c="766d59",
                        )
                    for step in range(2):
                        box(
                            "Cement",
                            0.529,
                            -0.069 - step * 0.102,
                            1.668 + step * 0.463,
                            1.502,
                            0.107,
                            0.459,
                        )
                    if i % 2:
                        # Screen-wall slats and hedge on the garden side of the gate.
                        box("Block", 3.563, 0.176, 2.27, 3.442, 0.378, 0.161)
                        for j in range(23):
                            box("Trim", 1.992 + j * 0.142, 0.846, 2.301, 0.084, 1.021, 0.048)
                        for b in [0.44, 1.194]:
                            box("Iron", 3.515, b, 2.267, 3.214, 0.052, 0.051)
                        hedge(3.57, 0, 1.59, 2.79, 0.69, 1.67, seed + 25)
                    else:
                        hedge(4.68, 0, 1.22, 0.8, 1.472, 1.89, seed + 34)
                if i % 3 != 0:
                    # Roof antenna and utility service drop.
                    cyl("Zinc", 2.44, 6.881, -1.36, 0.022, 2.6, 7)
                    box("Iron", 2.44, 8.12, -1.36, 1.241, 0.026, 0.029)
                    for j in range(9):
                        box("Zinc", 1.894 + j * 0.139, 8.136, -1.36, 0.017, 0.021, 0.54 - 0.033 * j)
        with node(key + "SideRoad"):
            for j in range(5):
                x = side * (24.01 + j * 11.06)
                with pose((x, 0.166, -4.986)):
                    home(0, 0, 0, 506 + j + side * 12, 0, j == 0)
            box("Sidewalk", side * 42, 0.002, -9.5, 48, 0.277, 14.66)
        with node(key + "Horizon"):
            # Infill behind the street-facing row ends before the cross street.
            for i in range(12):
                z = -21 - i * 10.85
                for j in range(4):
                    x = side * (24.09 + 11 * j)
                    with pose((x, level(z) - 0.8, z), ry(pi if i % 2 else 0)):
                        w, h = r.uniform(7.3, 9.4), r.uniform(6.1, 8.3)
                        box(
                            "Plaster",
                            0,
                            h * 0.5,
                            0,
                            w,
                            h,
                            7.8,
                            c=r.choice(["cdbfa8", "e0dfcc", "dbc8b9", "e8e7e5"]),
                        )
                        box("Roof", 0, h, 0, w + 0.89, 0.28, 8.41, c="93a4b0")
                        for yy in [2.6, 5.45]:
                            box("Tint", 0, yy, 0, w + 0.14, 1.05, 6.654)
                            box("Zinc", 0, yy - 0.571, 0, w + 0.44, 0.12, 6.89)
                box("Cement", side * 40, level(z) - 1.179, z, 45, 2.11, 10.85, c="908779")
        with node(key + "Gardens"):
            for j in range(12):
                z = -7.49 - 11.22 * j + (1 if side == 1 else -0.92)
                if side == 1 and j == 0:
                    z = -12.4
                if side == -1 and j == 0:
                    z = -6.83
                x = 5.29 * side
                with pose((x, level(z) + 0.142, z), rx(math.atan(GRADE))):
                    box("Cement", 0, 0.026, 0, 1.252, 0.081, 1.729, c=0.64)
                    box("Grate", 0, 0.071, 0, 1.102, 0.021, 1.58)
                    for k in [-0.71, -0.56, -0.424, -0.28, 0.28, 0.424, 0.56, 0.71]:
                        box("Zinc", 0, 0.084, k, 1.053, 0.012, 0.022, c=0.46)
                tree(x, level(z) + 0.22, z, r.uniform(4.3, 6.58), 300 + j * 11 + side, 0.81, j >= 6)
                if j < 7:
                    hedge(x, level(z) + 0.21, z, 0.83, 1.37, 0.327, 323 + j)
            for j in range(12):
                z = -7 - j * 10.96
                tree(side * 17.94, level(z), z, r.uniform(5.23, 10.7), 758 + j + side, 1, True)


def wires():
    with node("Utility"):
        poles = [-5.83 - 22.15 * i for i in range(7)]
        x = 4.665

        def sag(a, b, k, gauge):
            t = np.linspace(0, 1, 18)[:, None]
            tube("Black", mix(V(a), V(b), t) - 4 * k * t * (1 - t) * Y, gauge, 5, caps=False)

        lines = [
            (11.41, -1.136, 0.014, 0.48),
            (11.41, 0, 0.012, 0.49),
            (11.41, 1.136, 0.014, 0.47),
            (9.607, -0.811, 0.014, 0.55),
            (9.607, 0.811, 0.014, 0.56),
            (7.515, 0.089, 0.021, 0.51),
            (6.663, -0.431, 0.017, 0.65),
            (6.663, 0.431, 0.024, 0.65),
            (5.58, 0.17, 0.027, 0.63),
            (5.795, 0.195, 0.01, 0.68),
            (5.926, 0.166, 0.011, 0.78),
        ]
        for i, z in enumerate(poles):
            with pose((x, level(z) + 0.114, z), ry(-pi / 2)):
                pole(0, 0, i % 2 == 0)
            if i > 0:
                for y, dx, radius, bow in lines:
                    sag(
                        [x + dx, y + level(z) + 0.114, z],
                        [x + dx, y + level(poles[i - 1]) + 0.114, poles[i - 1]],
                        bow,
                        radius,
                    )
            if 0 < i < 6:
                for side in [-1, 1]:
                    for a in [0, 0.116]:
                        sag(
                            [x, level(z) + 7.65 + a, z],
                            [side * 9.1, level(z - 2.7) + 5.82 + a, z - 2.7],
                            0.86,
                            0.009,
                        )
        for side in [-1, 1]:
            last = None
            for j in range(3):
                xx = side * (18.8 + j * 21.5)
                with pose((xx, 0.136, -0.56)):
                    pole(0, 0, j % 2 == 1)
                if last is not None:
                    for y, dz, radius, bow in lines:
                        sag([xx, y + 0.136, -0.56 + dz], [last, y + 0.136, -0.56 + dz], bow, radius)
                last = xx
            for y, dx, radius, bow in lines[:3]:
                sag(
                    [x + dx, y + level(poles[0]) + 0.114, poles[0]],
                    [side * 18.8, y + 0.136, -0.56 + dx],
                    bow,
                    radius,
                )
    # Two bent orange supports, black gasket and domed mirror dish.
    for index, (x, z, yaw) in enumerate([(-4.727, -1.464, 2.341), (4.56, -39.652, -2.47)]):
        with node("Convex" + str(index), (x, level(z) + 0.136, z), ry(yaw)):
            orange = "f66d16"
            tube(
                "Paint",
                [(0, 0, 0), (0, 2.29, 0), (-0.04, 2.43, 0), (-0.18, 2.56, 0), (-0.19, 2.94, 0)],
                0.046,
                14,
                c=orange,
            )
            for y in [0.276, 0.47, 1.29]:
                cyl("White", 0, y, 0, 0.05, 0.12, 16)
            box("Rail", 0, 1.83, 0, 0.173, 0.42, 0.099, 0.008)
            panel("Caution", 0, 1.83, 0.051, 0.152, 0.397)
            with pose((-0.19, 2.87, 0.112), rx(pi * 0.54)):
                cyl("Paint", 0, 0, 0, 0.414, 0.088, 42, c=orange)
                ell("Nickel", 0, 0.042, 0, 0.391, 0.062, 0.391, 48, 12)
                torus("Rubber", 0, 0.051, 0, 0.39, 0.012, 48, 6)
                t = np.linspace(-1.26, 1.26, 32)
                cap = np.stack([np.sin(t), t * 0, -np.cos(t)], 1)
                surface("Metal", [cap * 0.418, cap * 0.421 + Y * 0.166], c=orange)


def meadow():
    # No buildings or pedestrians behind the rail, including in the distance.
    with node("VacantLot"):
        x, z = np.meshgrid(np.linspace(-169, 169, 119), np.r_[260, 138, 87, np.linspace(57, 8, 58)])
        y = (
            -0.017
            + np.minimum(1, (z - 8) * 0.23) * (0.22 * np.cos(0.62 * x) + 0.16 * np.cos(z * 0.42))
            + 0.014 * (z - 8)
        )
        surface(
            "Grass",
            np.stack([x, y, z], 2),
            uv=np.stack([x, z], 2) / 4.1,
            c=(0.76 + 0.12 * np.sin(x * 0.44) * np.cos(z * 0.47))[:, :, None] * V([1.0, 1.0, 0.97]),
        )
        for j in range(24):
            x = -34.2 + j * 3
            hedge(x, 0, 9.52, 2.98, 1.12, r.uniform(0.72, 1.39), 12 + j)
            if abs(x) < 13:
                hedge(x, -0.017, 9.13, 3.34, 0.98, 0.694, 53 + j)
        for i in range(1160):
            x, z = r.uniform(-19, 19), r.uniform(8.48, 14.51)
            h = r.uniform(0.113, 0.596)
            with pose((x, -0.048, z), ry(r.random() * pi)):
                for a in [0, pi * 0.5, pi, pi * 1.5]:
                    with pose(r=ry(a)):
                        quad(
                            "Tall grass",
                            (-h, 0, 0),
                            (h, 0, 0),
                            (h, h, 0.07),
                            (-h, h, 0.07),
                            c=0.91,
                            norm=Y,
                        )
        for i in [-1, 1]:
            for j in range(5):
                x = i * (9.8 + 5 * j + r.random() * 2.61)
                z = r.uniform(12.6, 19.5)
                tree(x, -0.19, z, r.uniform(4.7, 8.22), 71 + j * 11 + i, 1.32, abs(x) > 18)
    with node("HorizonTrees"):
        for j in range(418):
            x, z = r.uniform(-110, 110), r.uniform(25, 66)
            distant_tree(x, -0.5, z, r.uniform(4.76, 13.7), z < 34 and abs(x) < 48)
        # Break up the gap below the high crowns at the far edge of the field.
        for i in range(250):
            distant_tree(r.uniform(-72, 72), -0.77, r.uniform(25, 37), r.uniform(1.57, 5.66), False)
        for i in range(170):
            x, z = r.uniform(-112, 112), r.uniform(-166, -139)
            distant_tree(x, 8, z, r.uniform(5.2, 14.33), False)
        mat("Ridges", "7c9896", 0.99, ao=0, both=True, cast=False)
        for k in range(3):
            a = np.linspace(0, tau, 742)
            rad = 166 + 74 * k
            h = (
                19
                + 11 * k
                + 6 * np.sin(7 * a + 2 * k)
                + 4 * np.cos(18 * a)
                + 2.4 * np.sin(34 * a + k)
                + np.sin(92 * a)
            )
            h += np.array([r.uniform(-0.52, 0.52) for _ in a])
            h[-1] = h[0]
            points, shades = [], []
            for f in np.linspace(0, 1, 9):
                d = rad + 29 * f + 10.1 * np.cos(16 * a + k + f * f) + 6 * np.sin(a * 48 + 2 * f)
                points.append(np.stack([np.sin(a) * d, (20 + h) * f - 20, np.cos(a) * d], 1))
                tone = 0.53 + 0.148 * np.cos(a * 17 + k + 2 * f) + 0.103 * np.cos(a * 46 - f) + 0.07 * f
                shades.append(tone[:, None] * V([0.71, 0.91, 0.89]))
            surface("Ridges", points, c=shades)


def surrounds():
    branch_atlas()
    leaves()
    houses()
    glazing()
    wires()
    meadow()
