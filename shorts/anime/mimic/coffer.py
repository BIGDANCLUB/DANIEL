"""蝶番は背面。開閉、歯の収納、金具の装着を別々に動かす。"""

from math import atan2, cos, pi, sin, tau

import kit as K
from joinery import HALF, arc, move, size, surface, turn, wood
from stage import ball, box, cyl, grid, loft, mesh, rgb


def pop(o, t, d=0.23):
    size(o, (t, 0), (t + d, 1.08), (t + d + 0.09, 1))


def pin(p, x, y, z, r=0.012):
    ball(p, (x, y, z), (r, r * 0.55, r), surface("bronze"), n=12)


def arch(p, x, w, r, mat):
    # 厚みのある帯を丸屋根に沿って曲げる。
    rows = []
    for i in range(29):
        a = pi * i / 28
        rows.append(
            [
                (x + u, -v * cos(a), 0.042 + v * sin(a) * 0.797)
                for u, v in [(-w / 2, r - 0.018), (w / 2, r - 0.018), (w / 2, r), (-w / 2, r)]
            ]
        )
    return grid(p, rows, mat, True)


def teeth(p, lower=False):
    enamel = K.mat("ivory", rgb("ffe9bb"), 0.31)
    s = -1 if lower else 1
    for i in range(10 + int(lower)):
        x = (i - 4.5 - 0.5 * lower) * 0.079
        h = (0.103 + 0.021 * cos(i * 4.3) + 0.063 * (abs(x) > 0.28)) * (0.67 if lower else 1)
        # 先が内側に反る牙。歯の間隔と長さに少しずつ差をつける。
        fang = K.empty((x, 0, 0), p)
        fang.rotation_euler.y = 0.13 * sin(i * 5.1)
        loft(
            fang,
            [
                (-s * h * t, a, b, 0.016 * sin(7 * i) * t, 0.011 * t * t)
                for t, a, b in [
                    (1, 0.001, 0.001),
                    (0.91, 0.007, 0.006),
                    (0.39, 0.03, 0.022),
                    (0.1, 0.041, 0.028),
                    (-0.04, 0.038, 0.025),
                    (-0.12, 0, 0),
                ]
            ],
            enamel,
            n=12,
        )
    ball(p, (0, 0.008, 0.004 * s), (0.428, 0.033, 0.023), "782934")


def lock(p):
    brass, iron = surface("bronze"), surface("iron")
    # 台座、縁飾り、鍵穴の黒いくぼみ。
    for y, w, m in [(0, 0.179, iron), (-0.012, 0.155, brass), (-0.019, 0.128, iron)]:
        box(p, (0, y, 0), (w, 0.027, w), m, 0.011, (0, pi / 4, 0))
    cyl(p, (0, -0.035, 0), 0.064, 0.018, brass, r=(HALF, 0, 0))
    arc(p, (0, -0.055, 0), 0.054, 0.003, "gold")
    black = K.glow("hole", (0.001, 0.0005, 0.001), 1)
    cyl(p, (0, -0.055, 0.013), 0.018, 0.005, black, r=(HALF, 0, 0))
    mesh(
        p,
        [(-0.007, -0.057, 0.01), (-0.014, -0.057, -0.035), (0.014, -0.057, -0.035), (0.007, -0.057, 0.01)],
        [(0, 1, 2, 3)],
        black,
    )
    for x in [-0.086, 0.086]:
        pin(p, x, -0.027, 0, 0.009)
    for s in [-1, 1]:
        box(p, (s * 0.037, -0.006, 0.084), (0.018, 0.028, 0.059), brass, 0.004)
    cyl(p, (0, -0.008, 0.109), 0.018, 0.125, brass, r=(0, HALF, 0))


class Chest:
    def __init__(self, stage=16, loc=(0, 0, 0), real=False):
        p = self.root = K.empty(loc, name="coffer")
        iron, gold = surface("iron"), surface("bronze")
        plank = "bench" if real else "pine"
        box(p, (0, 0, 0.052), (0.929, 0.594, 0.074), wood("dark", "x"), 0.007)
        box(p, (0, 0, 0.114), (0.837, 0.518, 0.07), "190f1b", 0.01)
        for s in [-1, 1]:
            for i in range(4):
                box(p, (0, s * 0.277, 0.111 + 0.084 * i), (0.934, 0.046, 0.083), wood(plank, "x", i), 0.004)
                box(p, (s * 0.446, 0, 0.111 + 0.084 * i), (0.044, 0.51, 0.083), wood(plank, "y", i), 0.004)
            # 両側面の吊り輪
            handle = K.empty((s * 0.476, 0, 0.274), p)
            handle.rotation_euler.z = s * HALF
            box(handle, (0, 0, 0), (0.16, 0.02, 0.067), iron, 0.008)
            arc(handle, (0, -0.025, -0.063), 0.076, 0.009, gold)
            cyl(handle, (0, -0.021, 0), 0.021, 0.107, iron, r=(0, HALF, 0))
            for x in [-0.32, 0.32]:
                box(p, (x, s * 0.305, 0.209), (0.076, 0.021, 0.4), iron, 0.004)
                for z in [0.099, 0.217, 0.345]:
                    pin(p, x, s * 0.317, z)
        hinge = self.hinge = K.empty((0, 0.303, 0.41), p)
        lid = self.lid = K.empty((0, -0.303, 0), hinge)
        box(lid, (0, 0, 0.021), (0.94, 0.6, 0.045), wood(plank, "x", 5), 0.005)
        box(lid, (0, 0, -0.002), (0.84, 0.512, 0.012), "290f1b", 0.007)
        # 屋根の板は円弧を分割し、各弦の長さに合わせる。
        for i in range(11):
            a = pi * (i + 0.5) / 11
            u = 0.286 * sin(a)
            v = 0.228 * cos(a)
            box(
                lid,
                (0, -0.286 * cos(a), 0.042 + 0.228 * sin(a)),
                (0.935, 2 * sin(pi / 22) * (u * u + v * v) ** 0.5, 0.032),
                wood(plank, "x", i % 6),
                0.003,
                (atan2(v, u), 0, 0),
            )
        for s in [-1, 1]:
            pts = [(s * 0.453, -0.288 * cos(pi * i / 36), 0.04 + 0.23 * sin(pi * i / 36)) for i in range(37)]
            mesh(lid, pts, [tuple(range(37))], wood(plank, "y", 1), False)
            arch(lid, s * 0.455, 0.031, 0.313, iron)
            arch(lid, s * 0.32, 0.076, 0.317, iron)
            for dx in [-0.03, 0.03]:
                arch(lid, s * 0.32 + dx, 0.005, 0.319, gold)
            for i in range(8):
                a = i * pi / 7
                ball(lid, (s * 0.32, -0.317 * cos(a), 0.042 + 0.255 * sin(a)), (0.013,) * 3, gold, n=12)
            for q in [-1, 1]:
                box(lid, (s * 0.32, q * 0.306, 0.025), (0.075, 0.023, 0.052), iron, 0.004)
                box(p, (s * 0.32, q * 0.245, 0.028), (0.129, 0.12, 0.056), iron, 0.007)
        if not real:
            self.top = K.empty((0, -0.23, 0), lid)
            self.bottom = K.empty((0, -0.236, 0.396), p)
            teeth(self.top)
            teeth(self.bottom, True)
        if stage >= 6:
            self.lock = K.empty((0, -0.314, 0.298), p)
            lock(self.lock)
        if stage >= 8:
            self.base = K.empty((0, 0, 0.055), p)
            box(self.base, (0, 0, 0), (0.979, 0.65, 0.099), iron, 0.009)
            for z in [-0.033, 0.033]:
                box(self.base, (0, 0, z), (0.983, 0.654, 0.009), gold, 0.003)
            for i in range(-4, 5):
                pin(self.base, 0.108 * i, -0.327, 0)
        if stage >= 9:
            self.rim = K.empty((0, 0, 0.381), p)
            self.cap = K.empty((0, 0, 0.026), lid)
            self.corners = []
            for parent in (self.rim, self.cap):
                for s in [-1, 1]:
                    box(parent, (0, s * 0.31, 0), (0.962, 0.029, 0.052), iron, 0.005)
                    box(parent, (0, s * 0.325, 0), (0.962, 0.004, 0.006), gold, 0.001)
                    box(parent, (s * 0.471, 0, 0), (0.028, 0.638, 0.053), iron, 0.005)
                    for x in [0.19, 0.398]:
                        pin(parent, x * s, -0.327, 0, 0.01)
            for s in [-1, 1]:
                arch(self.cap, s * 0.45, 0.069, 0.332, iron).location.z = -0.026
                arch(self.cap, s * 0.45, 0.009, 0.334, gold).location.z = -0.026
                for q in [-1, 1]:
                    edge = K.empty((s * 0.459, q * 0.29, 0.223), p)
                    self.corners.append(edge)
                    box(edge, (-s * 0.01, q * 0.023, 0), (0.078, 0.028, 0.35), iron, 0.005)
                    box(edge, (s * 0.013, -q * 0.019, 0), (0.026, 0.09, 0.35), iron, 0.005)
                    for z in [-0.103, 0, 0.103]:
                        pin(edge, -s * 0.01, q * 0.036, z, 0.01)
        if stage >= 14 and not real:
            self.tongue = tongue(p)
            self.tongue.scale = (1, 0.05, 0.05)

    def open(self, *poses):
        turn(self.hinge, *[(t, (-a, 0, 0)) for t, a in poses])

    def expose(self, *poses):
        for jaw, inside in [(self.top, -0.23), (self.bottom, -0.236)]:
            move(jaw, *[(t, (0, inside - 0.106 * v, jaw.location.z)) for t, v in poses])


def tongue(p):
    root = K.empty((0, 0.043, 0.414), p)
    rows = []
    for i in range(51):
        u = i / 50
        a = u * 4.85
        x = 0.13 * sin(3.7 * u) - 0.06 * u
        y = -0.94 * u + 0.12 * u**7
        z = 0.095 * sin(a) - 0.093 * u + 0.134 * u**10
        # 楕円断面を進行方向に直交させる。中央に浅い溝。
        dy = -0.94 + 0.84 * u**6
        dz = 0.46 * cos(a) - 0.093 + 1.34 * u**9
        l = (dy**2 + dz**2) ** 0.5
        w = (1 - 0.26 * u) * min(1, ((1 - u) * 9) ** 0.5)
        row = []
        for j in range(32):
            b = tau * j / 32
            h = w * (0.041 * sin(b) - 0.012 * max(0, sin(b)) ** 28)
            row.append((x + 0.125 * cos(b) * w, y + h * dz / l, z - h * dy / l))
        rows.append(row)
    grid(root, rows, K.mat("raspberry", rgb("ed4269"), 0.26), True, 1)
    return root
