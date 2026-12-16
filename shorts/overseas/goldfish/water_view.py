"""Submerged portrait camera. The back of the gravel bed recedes into the water."""

from actions import *
from fish import rz, rx, vec


def submerged(c, n, j, t, u, water, garden, pose):
    """Use screen coordinates for near-field water rather than enlarging the vessel."""
    c.close = True
    base = WATER[water]
    c.rect(-5, -5, 1090, 1930, 0, base)
    gasping = n in ("hot", "morning", "sign", "gulp")
    low = n in ("low", "chlorine", "back", "fins", "spread", "none", "peck")
    x, y, size, opts = pose
    surface_y = (
        y - size * (0.438 if n != "hot" else 0.405) - 19 + 5 * sin(t * 8)
        if gasping
        else 47 + 39 * cos(j * 1.6)
    )
    if n in ("pinch", "checkfeed", "refill", "move"):
        surface_y = 316
    if n == "spread":
        surface_y = 201
    # The backlit underside of the surface, broad soft beams and reflected arcs.
    c.path(
        [(-2, -3), (1085, -3), (1085, 410), (895, 352, 478, 472, -3, 926)], "fffff31d"
    )
    for i, (l, w, h) in enumerate(
        [(96, 281, 1014), (466, 92, 819), (871, 183, 1142), (1092, 53, 1090)]
    ):
        a = l + 47 * sin(0.94 * t + i)
        c.path(
            [(a, -2), (a + w, -2), (a + w - h * 0.46, h), (a - h * 0.55, h + 119)],
            "fffde828",
        )
    if gasping or surface_y > 140:
        c.rect(-9, -10, 1100, surface_y + 12, 0, "cff5ef" if not water else "edf6be")
        for ox, w in [(98, 398), (591, 77), (811, 155)]:
            c.path(
                [
                    (ox, -2),
                    (ox + w, -2),
                    (ox + w - 0.45 * surface_y, surface_y),
                    (ox - 0.45 * surface_y, surface_y),
                ],
                "ffffef6a",
            )
    wave = [
        (v, surface_y + 11 * sin(t * 3 + v * 0.009) + 5 * sin(v * 0.016 - t * 2))
        for v in range(-15, 1109, 8)
    ]
    c.path(
        wave
        + [
            (1090, surface_y + 40),
            (716, surface_y + 87, 311, surface_y + 53, -11, surface_y + 43),
        ],
        SURF[water],
    )
    c.line(wave, AQUA, 6)
    for i in range(5):
        a = i * 249 - 73 + 35 * sin(t * 2 + i)
        h = surface_y + 23 + 6 * sin(i + t * 5)
        c.line([(a, h), (a + 92, h + 5, a + 144, h - 1, a + 172, h + 4)], "ffffffdc", 9)
    # Gentle side bubble trails. Keep the centre clear behind the words.
    for k in range(14):
        v = (t * 0.139 + k * 0.243) % 1
        yy = 1290 - (1260 - surface_y) * v
        xx = 100 + 63 * sin(k * 6.8 + t * 2) + 28 * cos(t * 4.7 + k)
        if k % 2:
            xx = 1080 - xx
        bubble(c, xx, yy, 10 + 13 * (0.5 + 0.5 * sin(7 * k)))
    for a in (0, 1):
        c.push(1080 * a, 0, 1 - 2 * a, 0, 1)
        c.path(
            [
                (-7, 1222),
                (10, 1362, 25, 1620, 263, 1666),
                (630, 1742, 736, 1601, 1084, 1705),
                (1084, 1923),
                (-4, 1923),
            ],
            SHADE[water] + "64",
        )
        c.pop()
    if garden and not low:
        plant(c, 62, 1810, 1.59 if n == "rest" else 1.31, t)
        plant(c, 1059, 1832, 1.42, t + 1)
        rock(c, 195, 1797, 1.61, "9bbac7", "6783a2")
    for k in range(2):
        gravel(c, 540, 1765 + 105 * k, 654, 98)
    # Highlights and foreground stones shift with the viewing angle.
    for a in range(3):
        x0 = 199 + 302 * a + 122 * cos(j * 5 + a * 2)
        c.oval(x0, 1617 + 28 * sin(j + a * 17), 107 - 24 * a, 5, "beeff574")
    for a in range(3):
        rock(
            c,
            114 + 351 * a + 122 * sin(j + a * 5),
            1874 + 19 * cos(j * 2 + a),
            1.52 + 0.32 * sin(j + a),
            ["ffdcaa", "e8a47c", "c09891"][a],
            ["ebb583", "c08272", "967176"][a],
        )
    if n in ("under", "rest"):
        # A drooping leaf forms a canopy above the swimming path.
        c.push(-184, 1509, 2.6)
        c.path(
            [(0, 7), (-78, -327, 65, -582, 411, -390), (114, -450, 21, -275, 0, 7)],
            "70c762",
            "27555a",
            4,
        )
        c.line([(2, -54), (-1, -358, 179, -461, 355, -399)], "c4eb81", 5)
        c.pop()
    if low:
        # Foreshortened view down onto the clear centre of the bed. The floor
        # behind the word is blue, with gravel pushed out to the perimeter.
        c.path(
            [
                (-6, 1231),
                (137, 1080, 928, 1123, 1086, 1202),
                (1086, 1660),
                (709, 1704, 346, 1632, -6, 1682),
            ],
            "64c7e1",
        )
        c.path(
            [
                (-6, 1247),
                (253, 1154, 638, 1157, 1093, 1214),
                (856, 1117, 173, 1067, -6, 1202),
            ],
            "a2e7f2",
        )
        for a in (-1, 1):
            for i in range(6):
                xx = 540 + a * (508 - i * 53)
                yy = 1140 + 14 * sin(i * 9 + a) + 0.00041 * (xx - 540) ** 2
                c.oval(xx, yy + 17, 48, 16, "489ab55e")
                c.oval(
                    xx,
                    yy,
                    38 + 4 * cos(i),
                    15 + 6 * sin(i),
                    ["e19e77", "ffda9b", "edbe9d"][i % 3],
                    "906f6f",
                    4,
                )
                c.oval(xx - 12, yy - 6, 13, 4, "fff6e7aa")
        c.oval(x, 1167, 212, 26, "337b9f57")
        c.oval(x, 1163, 147, 14, "397a995c")
        if n == "peck":
            # The lower bank is further from the camera than the plants.
            plant(c, 59, 1757, 1.12, t)
            plant(c, 1064, 1764, 1.25, t + 1)
            rock(c, 795, 1168, 1.32, "9bbac7", "6783a2")
    if n in ("sink", "bite", "pinch", "checkfeed"):
        if n in ("pinch", "checkfeed"):
            hand(c, 761, 158 + 24 * cos(t * 6), 1.69, -0.11)
        if n == "sink":
            for a in range(15):
                v = (u + 0.071 * a) % 1
                xx = 279 + 452 * sin(11 * a) + 20 * cos(t + a)
                yy = 109 + 1150 * v
                crumb(c, xx, yy, 20, t + a)
            for a in range(8):
                crumb(c, 225 + a * 84, 1718 + 9 * cos(a), 20, a)
        mouth = rz(pi + opts["yaw"]) @ rx(opts["pitch"]) @ vec(0, 0.475, -0.042)
        for a in range(2 if n == "bite" else 1):
            v = (2 * u + 0.52 * a) % 1
            if v < 0.91:
                crumb(
                    c,
                    x + mouth[0] * size + 47 * (1 - v),
                    170 + (y - mouth[2] * size - 164) * v,
                    23,
                    t + a,
                )
    if n in ("waste", "hot"):
        for a in range(26):
            c.oval(
                540 + 506 * sin(a * 11 + t * 0.37),
                (
                    (981 + 296 * cos(7 * a + t * 0.46))
                    if n == "hot"
                    else 775 + 511 * cos(7 * a + t * 0.46)
                ),
                (5 + 10 * ease(u + a * 0.032)) if n == "waste" else 8,
                10,
                "be7674" if not water else "639a57",
                "954f61" if not water else "5ca455",
                3,
            )
    if n in ("spread", "refill"):
        stream(c, 706, -104, surface_y, t, 1.71)
        for a in range(8):
            v = (a / 8 + t * 0.85) % 1
            bubble(
                c, 699 + 91 * sin(t * 3 + a), surface_y + 12 + v * 244, 8 + 8 * cos(a)
            )
    if n == "move":
        net(c, 462, 665 - 517 * u, 2.58, -0.16)
    if n == "hot":
        temp(c, 934, 797, 1.51, 137)
    c.fish(x, y, size, t=t, **opts)
    if n in ("treat", "explore", "glide", "unwell", "simple", "afternoon", "better"):
        mouth = rz(pi + opts["yaw"]) @ rx(opts["pitch"]) @ vec(0, 0.475, -0.042)
        for a in range(3):
            v = (t * 0.75 + a * 0.33) % 1
            bubble(
                c,
                x + mouth[0] * size + 37 * sin(v * 4) + 9,
                y - mouth[2] * size - 269 * v - 25,
                8 + 19 * v,
            )
