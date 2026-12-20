"""Avenue along X, approach from positive X. The legal direction is negative Z."""

from geometry import (
    Random,
    V,
    X,
    Y,
    Z,
    add,
    box,
    cyl,
    mat,
    node,
    np,
    pi,
    pose,
    rx,
    ry,
    sheet,
    surface,
    torus,
    tube,
)

# isort: split
from junction import signal, signal_lenses

rng = Random(5849)
layout = {
    "curbZ": 7.5,
    "halfWidth": 1.7,
    "mouth": [7.5, 15.9],
    "lanes": [5.25, 1.75, -1.75, -5.25],
    "crossings": [-32, 32],
    "stopOffset": 3.6,
    "noEntry": [-4.10, 2.34, 9.49],
    "oneWay": [1.83, 2.29, 18.8],
    "arrows": [13.36, 33.6, 55.5, 76.1],
    "signalHeads": ["EastIn", "EastOut", "WestIn", "WestOut"],
}


def stripe(x, z, w, d, color=1):
    sheet("Painted stripe", (x, 0.0026, z), X * w, -Z * d, c=color, offset=(x * 0.41, z * 0.29))


def arrow(z):
    # Marking 204. The 5 m straight arrow has a long taper in plan view.
    a = V([[0, 0.003, z], [-0.225, 0.003, z + 2.5], [0.225, 0.003, z + 2.5]])
    add("Painted stripe", a, Y, [[0, 1, 2]])
    stripe(0, z + 3.75, 0.15, 2.50)


def drains(x, z, yaw=0):
    with pose((x, 0.006, z), ry(yaw)):
        box("Iron", 0, 0, 0, 0.236, 0.009, 0.542)
        for j in range(-8, 9):
            box("Zinc", 0, 0.007, j * 0.032, 0.231, 0.014, 0.009, c=0.72)
        for dx in [-0.106, -0.038, 0.038, 0.106]:
            box("Grate", dx, 0.006, 0, 0.009, 0.015, 0.536)


def cover(x, z):
    with pose((x, 0.003, z), ry(rng.random() * pi)):
        cyl("Tar", 0, 0, 0, 0.356, 0.006, 48)
        cyl("Grate", 0, 0.004, 0, 0.325, 0.009, 64)
        for d in [0.059, 0.201, 0.276, 0.31]:
            torus("Zinc", 0, 0.008, 0, d, 0.004, 48, 4, c=0.54)
        for j in range(24):
            with pose(r=ry(j * pi / 12)):
                box("Metal", 0, 0.009, 0.246, 0.023, 0.004, 0.033, c="535557")
                box("Metal", 0, 0.009, 0.143, 0.016, 0.004, 0.092, c="565858")


def corner(side):
    # Loft a quarter ellipse into the footway, with separate gutter and granite lip.
    t = np.linspace(0, pi / 2, 51)
    x, z = 7.5 - 5.8 * np.sin(t), 15.9 - 8.4 * np.cos(t)
    pts = np.stack([x * side, x * 0, z], 1)
    along = np.stack([side * 5.8 * np.cos(t), t * 0, -8.4 * np.sin(t)], 1)
    normal = np.stack([8.4 * side * np.sin(t), t * 0, 5.8 * np.cos(t)], 1)
    normal /= np.linalg.norm(along, axis=1)[:, None]

    def ribbon(m, a, b, shade):
        surface(m, [a, b], c=shade, rev=side < 0)

    ribbon("Cement", pts - 0.22 * normal + 0.004 * Y, pts + 0.004 * Y, 0.66)
    ribbon("Cement", pts, pts + 0.11 * Y, 0.81)
    ribbon("Cement", pts + 0.11 * Y, pts + 0.128 * Y + 0.022 * normal, 0.94)
    ribbon("Cement", pts + 0.128 * Y + 0.022 * normal, pts + 0.128 * Y + 0.18 * normal, 0.96)
    end = pts + 0.18 * normal
    # Fill behind curb with a fan, without an overlapping slab on the roadway.
    p = np.vstack([end, [7.5 * side, 0, 15.9]]) + 0.125 * Y
    f = np.array([[j, j + 1, len(t)] for j in range(len(t) - 1)])
    add("Sidewalk", p, Y, f if side > 0 else f[:, ::-1], c=0.92)
    for j in range(3, 49, 4):
        tube("Grate", [pts[j] + 0.132 * Y + normal[j] * k for k in [0.022, 0.18]], 0.004, 4)


def sidewalk(s, start, end):
    with node(f"Walk_{s}_{start}"):
        # Lower the footway to meet the zebra stripes.
        def h(x):
            return np.interp(abs(abs(x) - 32), [0, 1.75, 2.95], [0.026, 0.026, 0.127])

        a = sorted(set([start, end] + [x for x in np.arange(-130, 131, 0.5) if start < x < end]))
        x, z = np.meshgrid(a, s * np.array([7.50, 7.525, 7.68, 8.7, 9.37, 10.54, 11.72, 15.90]))
        y = h(x) + (0.127 - h(x)) * np.clip((abs(z) - 8.0) / 2.5, 0, 1)
        y[0] -= 0.017
        p = np.stack([x, y, z], 2)
        surface("Sidewalk", p, np.stack([x, z], 2) / 2.96, rev=s > 0)
        surface("Cement", [p[0], p[0] * [1, 0, 1]], rev=s < 0)
        for x0 in np.arange(start + 0.5, end, 1):
            box(
                "Cement",
                x0,
                -0.016,
                7.38 * s,
                0.994,
                0.042,
                0.234,
                c=rng.uniform(0.57, 0.69),
                off=(rng.random(), 0),
            )
            if abs(x0) < 80 and abs(abs(x0) - 32) > 3:
                box("Cement", x0, 0.109, 7.606 * s, 0.995, 0.044, 0.163, c=rng.uniform(0.78, 0.96))
                if (x0 - start - 0.5) % 11 == 1:
                    drains(x0, 7.374 * s, pi / 2)
        for x0 in range(-108, 110, 2):
            if not start + 1 < x0 < end - 1 or abs(abs(x0) - 32) < 3:
                continue
            box("Cement", x0, 0.116, s * 9.55, 0.009, 0.026, 3.62, c=0.39)
        # Linear tactile tiles, ending in a dot field at each crossing.
        for x0 in np.arange(start + 0.3, end, 0.6):
            if abs(x0) > 58 or abs(abs(x0) - 32) < 2.1:
                continue
            box("Paint", x0, 0.127, s * 9.70, 0.594, 0.009, 0.298, c="c79643")
            for j in [-0.108, -0.036, 0.036, 0.108]:
                box("Paint", x0, 0.134, s * 9.70 + j, 0.568, 0.007, 0.028, c="e4b456")
        for cx in layout["crossings"]:
            if not start < cx < end:
                continue
            for j in range(-4, 5):
                box("Paint", cx + j * 0.301, 0.028, s * 7.82, 0.297, 0.012, 0.301, c="cf9b43")
                for i in range(4):
                    for k in range(4):
                        cyl(
                            "Paint",
                            cx + j * 0.301 + (i - 1.5) * 0.067,
                            0.035,
                            s * (7.82 + (k - 1.5) * 0.067),
                            0.014,
                            0.006,
                            6,
                            c="e5b253",
                        )


def streets():
    with node("Subgrade"):
        box("Cement", 0, -0.23, 16, 490, 0.38, 334, c=0.58)
    with node("Boulevard"):
        x, z = np.meshgrid(np.r_[-220, np.arange(-112, 113, 2), 220], np.linspace(7.5, -7.5, 31))
        surface(
            "Asphalt",
            np.stack([x, x * 0, z], 2),
            np.stack([(abs(z) + 0.25) / 8, x / 24], 2),
            uv2=np.stack([x, z], 2) / 2.64,
            c=(1.03 + 0.51 * np.exp(-(((abs(z) - 7.35) / 0.42) ** 2)) * np.exp(-((x / 5.6) ** 4)))[
                :, :, None
            ]
            * V([1, 1, 1]),
        )
    with node("Lane"):
        x, z = np.meshgrid(np.linspace(-7.5, 7.5, 31), np.r_[165, np.arange(100, 7, -1), 7.5])
        tint = (
            1.21
            - 0.43 * np.exp(-(((abs(x) - 1.61) / 0.23) ** 2))
            - 0.1 * np.exp(-(((abs(x) - 0.8) / 0.23) ** 2))
            + 0.043 * np.cos(0.49 * z + 0.2 * x)
        )
        surface(
            "Asphalt",
            np.stack([x, x * 0, z], 2),
            np.stack([(x + 1.75) / 8, z / 24], 2),
            c=tint[:, :, None] * V([1, 0.99, 0.98]),
            uv2=np.stack([x, z], 2) / 2.13,
        )
        for s in [-1, 1]:
            corner(s)
            for j in range(84):
                z = 16.4 + j
                box(
                    "Cement",
                    s * 1.584,
                    -0.015,
                    z,
                    0.23,
                    0.042,
                    0.992,
                    c=rng.uniform(0.65, 0.88),
                    off=(rng.random(), rng.random()),
                )
                box("Cement", s * 1.764, 0.018, z, 0.135, 0.089, 0.997, c=0.78)
                if j % 8 == (3 if s == 1 else 6):
                    drains(s * 1.58, z)
                elif j < 36:
                    for a in [-0.371, 0.371]:
                        box("Grate", s * 1.58, 0.006, z + a, 0.121, 0.003, 0.017)
            box("Cement", s * 5.613, -0.051, 57.95, 7.80, 0.214, 84.1, step=3.0)
        for x, z in [
            (0.69, 16.98),
            (-0.54, 30.8),
            (0.21, 54.28),
            (-6.34, 4.37),
            (10.23, -1.19),
            (-26.7, -6.14),
        ]:
            cover(x, z)
    with node("Direction204"):
        for z in layout["arrows"]:
            arrow(z)
    with node("Markings"):
        for a, b in [(-162, -34), (-30, 30), (34, 162)]:
            stripe((a + b) / 2, 0, b - a, 0.158)
            for s in [-1, 1]:
                if a == -30 and s == 1:
                    for k in [-1, 1]:
                        stripe(18.72 * k, 7.06, 22.52, 0.147)
                else:
                    stripe((a + b) / 2, 7.06 * s, b - a, 0.147)
                for u in range(a + 2, b - 1, 8):
                    stripe(u, s * 3.5, 4, 0.15)
        for cx in layout["crossings"]:
            for s in [-1, 1]:
                stripe(cx + s * layout["stopOffset"], 3.56 * s, 0.45, 6.91)
            for j in range(-8, 9):
                stripe(cx, j * 0.864, 3.23, 0.447)
    sidewalk(-1, -130, 130)
    sidewalk(1, -130.5, -7.5)
    sidewalk(1, 7.5, 130.5)


def signpost(w, h):
    cyl("Cement", 0, 0.097, 0, 0.121, 0.2, 20)
    cyl("Rail", 0, h * 0.5 + 0.11, 0, 0.038, h + 0.15, 20)
    cyl("Zinc", 0, h + 0.193, 0, 0.04, 0.018, 20)
    for y in [-w, w]:
        box("Zinc", 0, h + y, 0.049, 0.435, 0.031, 0.021)
        cyl("Grate", 0, h + y, 0, 0.043, 0.024, 18)
        for s in [-1, 1]:
            tube("Zinc", [(s * 0.051, h + y, 0.034), (s * 0.051, h + y, 0.055)], 0.009, 6)


def signs():
    mat("Vermilion", "d30720", 0.40, 0.03, em="c6010b", glow=0.115, ao=0.17)
    mat("Cobalt", "0046a2", 0.42, 0.015, em="003898", glow=0.125, ao=0.17)
    mat("Retroreflector", "fffef9", 0.45, 0.01, ao=0.16)
    x, h, z = layout["noEntry"]
    with node("NoEntry303", (x, 0, z), ry(pi - 0.23)):
        signpost(0.13, h)
        # White border 15 mm and 500 x 120 mm bar on a 600 mm plate.
        with pose((0, h, 0.064), rx(pi / 2)):
            cyl("Zinc", 0, -0.003, 0, 0.301, 0.011, 120)
            cyl("Retroreflector", 0, 0.004, 0, 0.300, 0.006, 120)
            cyl("Vermilion", 0, 0.008, 0, 0.285, 0.003, 120)
            sheet("Retroreflector", Y * 0.0105, X * 0.50, -Z * 0.12)
    x, h, z = layout["oneWay"]
    with node("OneWay326A", (x, 0, z), ry(-pi / 2)):
        signpost(0.097, h)
        # For this face, local -X is world -Z. Blue margin, white keyline, blue field.
        for name, d, w, b, r in [
            ("Zinc", 0.060, 0.602, 0.352, 0.013),
            ("Cobalt", 0.065, 0.6, 0.35, 0.012),
            ("Retroreflector", 0.070, 0.57, 0.32, 0.009),
            ("Cobalt", 0.075, 0.546, 0.296, 0.008),
        ]:
            box(name, 0, h, d, w, b, 0.018, r if r < 0.009 else 0.008)
        pts = V(
            [
                [-0.25, 0],
                [-0.105, -0.125],
                [-0.105, -0.04],
                [0.25, -0.04],
                [0.25, 0.04],
                [-0.105, 0.04],
                [-0.105, 0.125],
            ]
        )
        add(
            "Retroreflector",
            [[u, h + v, 0.0854] for u, v in pts],
            Z,
            [[0, 1, 2], [0, 2, 5], [0, 5, 6], [2, 3, 4], [2, 4, 5]],
        )
    signal_lenses()
    for i, cx in enumerate(layout["crossings"]):
        # +Z lanes approach from +X. Lamps face their drivers.
        for s in [-1, 1]:
            name = ("West" if i == 0 else "East") + ("In" if cx * s > 0 else "Out")
            signal(name, cx - 2.36 * s, 8.03 * s, s * pi / 2, 4.19)
