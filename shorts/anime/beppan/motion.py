"""人物。MakeHuman の CC0 の全身を基に、顔形・表情、髪、服と歩行を組み立てる。"""

from math import cos, pi, radians, sin, sqrt, tau

import kit as K
import numpy as np
from mathutils import Vector

from portraiture import face, hair_style
from stage import ball, box, cyl, grid, line, loft
from tailoring import bodice, dress_limb, hand

# 身長比、上着、顔幅、顎、鼻、肌、髪
CAST = {
    "lead": (1, "navy", 1.02, 1.06, 1.03, "c58a68", "hair"),
    "senior": (1.02, "jet", 1.07, 1.13, 1.22, "b97c59", "474142"),
    "junior": (1.05, "midnight", 0.96, 0.94, 1.08, "cf926e", "100f12"),
    "partner": (0.94, "crimson", 0.96, 0.83, 0.87, "e4ad88", "241916"),
    "wife": (0.93, "ab6747", 0.989, 0.77, 0.92, "dda17b", "32201c"),
    "child": (0.73, "c79038", 1.01, 0.80, 0.65, "e8af87", "201919"),
    "guard": (1, "camo", 1.02, 1.06, 1.03, "c58a68", "hair"),
    "soldier": (1.04, "camo", 0.96, 1, 0.92, "bc825d", "hair"),
    "masked": (1.03, "coal", 1, 1, 1, "986044", "hair"),
    "local": (0.97, "khaki", 0.99, 0.96, 1.29, "9d623d", "hair"),
    "trader": (1.01, "353b40", 1.06, 1.08, 1.38, "aa6c48", "352721"),
    "plain": (1, "514f47", 1.02, 1.06, 1.03, "c58a68", "hair"),
    "home": (1, "c5ccca", 1.02, 1.06, 1.03, "c58a68", "hair"),
}
WOMEN = ("wife", "partner")
SUITS = ("lead", "partner", "junior", "senior", "trader")


def haircut(p, kind, detail, tree):
    color = CAST[kind][-1]
    if kind in ("guard", "soldier", "masked"):
        m = "camo" if kind != "masked" else "coal"
        loft(
            p,
            [
                (51, 105, 129),
                (59, 111, 139),
                (70, 108, 138),
                (95, 100, 128),
                (145, 77, 95),
                (173, 45, 58),
                (180, 0, 0),
            ],
            m,
            0.008,
        )
        loft(
            p,
            [(53, 106, 131), (54, 114, 140), (61, 113, 141), (64, 109, 137)],
            "olive" if m == "camo" else "black",
        )
        if kind == "masked":
            loft(
                p,
                [(-130, 100, 101), (-90, 110, 124), (-32, 102, 150), (16, 95, 133), (25, 90, 129)],
                "coal",
                0.032,
            )
            for k in range(4):
                ball(p, (0, 0, -55 - k * 18), (106, 148, 24), "18191c", (0.12, k % 2 * 0.23 - 0.11, 0))
        else:
            for s in (-1, 1):
                line(
                    p, [(s * 91, -65, 61), (s * 76, -76, -15), (s * 53, -77, -72), (0, -79, -98)], 6, "olive"
                )
        return
    hair_style(p, "lead" if kind in ("plain", "home") else kind, color, tree, detail)


def jacket(p, kind, m):
    suit = kind in SUITS
    w = 0.94 if kind in WOMEN else 1.06 if kind == "senior" else 1
    top = K.empty(parent=p)
    top.scale.x = w
    front, panel = bodice(top, kind, m, kind in WOMEN)
    neck = loft(
        p,
        [
            (1.44, 0.075, 0.069),
            (1.503, 0.062, 0.058),
            (1.55, 0.054, 0.053, 0, -0.006),
            (1.589, 0.047, 0.045, 0, -0.021),
            (1.62, 0.032, 0.031, 0, -0.032),
        ],
        CAST[kind][-2],
    )
    if kind in WOMEN:
        neck.scale.x = 0.79
        neck.scale.y = 0.83

    if suit or kind == "home":
        collar = "white" if suit else m
        loft(
            top,
            [(1.448, 0.08, 0.083), (1.483, 0.071, 0.075), (1.523, 0.063, 0.064), (1.526, 0.062, 0.063)],
            collar,
        )
        if suit:
            vested = kind == "lead"
            accent = {"lead": "lapel", "junior": "23314a", "trader": "4b4f54"}.get(kind, "24262c")
            if m == "crimson":
                accent = "9e0d1c"
            panel(
                [
                    (1.111, 0, 0),
                    (1.21, -0.034, 0.034),
                    (1.37, -0.071, 0.071),
                    (1.42, -0.079, 0.079),
                    (1.476, -0.068, 0.068),
                    (1.493, -0.057, 0.057),
                ],
                "white",
            )
            if kind != "partner":
                tie = {
                    "lead": "burgundy",
                    "senior": "dotted_wine",
                    "junior": "dotted_blue" if m == "midnight" else "192d51",
                    "trader": "wine",
                }[kind]
                panel(
                    [(1.11, 0, 0), (1.17, -0.019, 0.019), (1.375, -0.016, 0.016), (1.438, -0.012, 0.012)],
                    tie,
                    0.013,
                )
                panel(
                    [
                        (1.424, -0.012, 0.012),
                        (1.436, -0.016, 0.016),
                        (1.476, -0.026, 0.026),
                        (1.492, -0.018, 0.018),
                        (1.502, -0.016, 0.016),
                    ],
                    tie,
                    0.024,
                )
            if vested:
                # 上着の前を開き、ネクタイの下端をベストのVゾーンに収める。
                for s in (-1, 1):
                    panel(
                        [
                            (z, s * a, s * b)
                            for z, a, b in [
                                (0.921, 0.04, 0.04),
                                (0.956, 0, 0.062),
                                (0.97, 0, 0.063),
                                (1.02, 0, 0.062),
                                (1.09, 0, 0.06),
                                (1.18, 0, 0.064),
                                (1.215, 0, 0.066),
                                (1.28, 0.024, 0.069),
                                (1.37, 0.052, 0.074),
                                (1.42, 0.073, 0.078),
                            ]
                        ],
                        "vest",
                        0.017,
                    )
                panel([(z, -0.002, 0.001) for z in (0.956, 0.97, 1.02, 1.09, 1.18, 1.215)], "navy", 0.018)
                for z in (1.183, 1.124, 1.065, 1.006):
                    depth = -front(0, z)
                    ball(top, (0, -depth - 0.02, z), (0.008, 0.004, 0.008), "black_leather")
            for s in (-1, 1):
                panel(
                    [
                        (z, s * a, s * b)
                        for z, a, b in [
                            (1.075, 0.055, 0.062) if vested else (1.075, 0.003, 0.01),
                            (1.2, 0.058, 0.082) if vested else (1.2, 0.026, 0.067),
                            (1.3, 0.062, 0.098) if vested else (1.3, 0.05, 0.105),
                            (1.38, 0.067, 0.143),
                            (1.397, 0.07, 0.106),
                            (1.412, 0.073, 0.137),
                            (1.457, 0.069, 0.101),
                            (1.483, 0.063, 0.073),
                        ]
                    ],
                    accent,
                    0.021 if vested else 0.011,
                )
                box(
                    top,
                    (s * 0.119, front(0.119, 0.969) - 0.008, 0.969),
                    (0.102, 0.008, 0.032),
                    accent,
                    0.003,
                    (0, -s * 0.04, -s * 0.57),
                )
            pocket = K.empty((0.128, front(0.128, 1.287) - 0.015, 1.287), top)
            pocket.rotation_euler = (0, -0.1, 0.56 if vested else 0.5)
            box(pocket, (0, 0, 0), (0.086, 0.006, 0.014), accent, 0.002)
            if vested:
                box(pocket, (0, 0.003, 0.013), (0.074, 0.004, 0.019), "white", 0.001)
                box(pocket, (0.008, 0.006, 0.016), (0.052, 0.003, 0.021), "white", 0.001, (0, -0.12, 0))
            else:
                line(
                    top,
                    [
                        (x, front(x, z) - 0.001, z)
                        for z in np.linspace(0.79, 1.093, 25)
                        for x in [max(0, 0.866 - z) ** 2 * 7]
                    ],
                    0.002,
                    "black",
                )
        for s in (-1, 1):
            # 襟先から台襟まで折り返す。首との間に隙間ができないように巻く。
            rows = []
            for z, a, b, d, e in [
                (1.418, 0.052, 0.053, 0.128, 0.128),
                (1.434, 0.039, 0.061, 0.123, 0.115),
                (1.467, 0.024, 0.073, 0.112, 0.077),
                (1.492, 0.015, 0.072, 0.096, 0.046),
                (1.511, 0.019, 0.068, 0.08, 0.022),
                (1.522, 0.033, 0.064, 0.063, 0.009),
                (1.526, 0.038, 0.064, 0.055, 0),
            ]:
                rows.append(
                    [
                        (s * (a + (b - a) * u), -d - (e - d) * u - 0.014 * sin(pi * u), z)
                        for u in np.linspace(0, 1, 11)
                    ]
                )
            if kind == "home":
                rows = [[(x * 0.92, y + 0.007, 1.52 + (z - 1.52) * 0.78) for x, y, z in row] for row in rows]
            lap = grid(top, rows, collar, sub=1)
            lap.modifiers.new("fold", "SOLIDIFY").thickness = 0.002
        if kind == "lead":
            return
        for i in range(2 if suit else 7):
            z = 1.079 - i * 0.094 if suit else 1.39 - i * 0.087
            ball(
                top,
                (0, front(0, z) - 0.004, z),
                (0.01, 0.005, 0.01) if suit else (0.006, 0.004, 0.006),
                "ox" if suit else "white",
            )
    elif kind in ("guard", "soldier", "masked"):
        loft(
            top,
            [
                (1.419, 0.094, 0.078),
                (1.458, 0.101, 0.1),
                (1.523, 0.079, 0.08),
                (1.531, 0.075, 0.076),
                (1.531, 0.065, 0.063),
            ],
            m,
        )
        box(top, (0, 0, 0.997), (0.365, 0.257, 0.067), "olive", 0.03)
        box(top, (0, -0.139, 0.997), (0.085, 0.02, 0.052), "steel", 0.006)
        for s in (-1, 1):
            box(top, (s * 0.101, -0.127, 1.26), (0.127, 0.04, 0.145), m, 0.01, (0, 0, s * 0.4))
            box(top, (s * 0.101, -0.144, 1.31), (0.13, 0.028, 0.044), "olive", 0.005, (0, 0, s * 0.4))
    else:
        loft(
            top,
            [
                (1.423, 0.089, 0.08),
                (1.474, 0.082, 0.082),
                (1.502, 0.068, 0.07),
                (1.513, 0.067, 0.069),
                (1.515, 0.06, 0.06),
            ],
            m,
        )
        if kind in ("plain", "local"):
            line(
                top,
                [(0, front(0, z) - 0.002, z) for z in np.linspace(0.79, 1.48, 54)],
                0.004,
                "steel",
            )


def orient(ob, f, start, end):
    a, b = map(Vector, (start, end))
    delta = b - a
    q = Vector((0, 0, -1)).rotation_difference(delta)
    ob.rotation_mode = "QUATERNION"
    if ob.rotation_quaternion.dot(q) < 0:
        q.negate()
    ob.rotation_quaternion = q
    ob.keyframe_insert("rotation_quaternion", frame=f)
    K.key_loc(ob, f, a)
    K.key_scale(ob, f, (1, 1, delta.length))


class Actor:
    def __init__(self, kind="lead", x=0, y=0, yaw=0, z=0, grips=None, detail=True, coat=None):
        self.kind = kind
        self.scale, m, *_, tone, _hair = CAST[kind]
        m = coat or m
        self.root = K.empty((x, y, z), name=kind)
        self.root.rotation_euler.z = radians(yaw)
        self.root.scale = (self.scale,) * 3
        self.body = K.empty((0, 0, 0.94), self.root)
        self.chest = p = K.empty((0, 0, -0.94), self.body)
        self.head = K.empty((0, -0.033, 1.61), p)
        self.head.scale = (0.00132 if kind == "child" else 0.00094,) * 3
        identity = "lead" if kind in ("guard", "home", "plain") else kind
        self.keys, self.eyes, tree = face(self.head, identity, detail, CAST[kind])
        haircut(self.head, kind, detail, tree)
        jacket(p, kind, m)
        self.arms = {}
        self.last_arm = {}
        self.legs = {}
        pants = m if kind in SUITS or m == "camo" else "coal"
        shoes = "black_leather" if kind == "lead" else "ox"
        for s in (-1, 1):
            upper, lower, wrist = [K.empty(parent=p) for _ in range(3)]
            self.arms[s] = upper, lower, wrist
            dress_limb(upper, lower, True, kind in WOMEN, detail, m, s)
            if kind in SUITS:
                cyl(lower, (0, 0, -1.021), 0.037 if kind in WOMEN else 0.042, 0.092, "white")
                for k in range(3):
                    ball(
                        lower,
                        (s * (0.033 if kind in WOMEN else 0.041), 0.014, -0.89 + 0.071 * k),
                        (0.004, 0.007, 0.027),
                        "ox",
                        n=10,
                    )
            hand(wrist, s, tone, (grips or {}).get(s))
            self.reach(s, 1, (s * (0.232 if kind in WOMEN else 0.251), -0.053, 0.802))
            thigh, shin, foot = [K.empty(parent=self.root) for _ in range(3)]
            self.legs[s] = thigh, shin, foot
            dress_limb(thigh, shin, False, kind in WOMEN, detail, pants, s)
            ball(foot, (0, -0.06, 0.048), (0.057, 0.144, 0.046), shoes)
            ball(foot, (0, -0.007, 0.079), (0.055, 0.09, 0.065), shoes)
            box(foot, (0, -0.059, 0.017), (0.11, 0.267, 0.028), "black", 0.013)
            self.step(s, 1, 0, 0)
        if self.keys:
            for f, a in [(21, 0), (24, 1), (27, 0), (82, 0), (85, 1), (88, 0)]:
                self.expression(2, f, a)

    def expression(self, i, f, value):
        if self.keys:
            for k in self.keys[i:] if i == 2 else [self.keys[i]]:
                k.value = value
                k.keyframe_insert("value", frame=f)

    def look(self, f, yaw=0, nod=0, tilt=0, bend=0, gaze=0):
        K.key_rot(self.head, f, tuple(map(radians, (nod, tilt, yaw))))
        K.key_rot(self.body, f, (radians(bend), 0, 0))
        for e in self.eyes:
            K.key_rot(e, f, (0, 0, gaze * 0.19))

    def reach(self, s, f, target, elbow=None, pose=None):
        upper, lower, wrist = self.arms[s]
        shoulder = (s * (0.171 if self.kind in WOMEN else 0.198), 0, 1.384)
        if elbow is None:
            elbow = (s * (0.222 if self.kind in WOMEN else 0.243), 0.023, 1.062)
        # 手を大きく振り上げても袖口が離れないよう、位置を補間してから回転を求める。
        last, old_e, old_w = self.last_arm.get(s, (0, elbow, target))
        for i in range(min(f, last + 1), f + 1):
            u = (i - last) / (f - last) if last != f else 1
            mid = K.lerp(old_e, elbow, u)
            orient(upper, i, shoulder, mid)
            end = K.lerp(old_w, target, u)
            orient(lower, i, mid, end)
            K.key_loc(wrist, i, end)
        self.last_arm[s] = (f, elbow, target)
        r = pose or Vector((0, 0, -1)).rotation_difference(Vector(target) - Vector(elbow)).to_euler(
            "XYZ", wrist.rotation_euler
        )
        K.key_rot(wrist, f, r)
        return wrist

    def step(self, s, f, y, lift, bob=0):
        thigh, shin, foot = self.legs[s]
        hip = Vector((s * 0.088, 0, 0.907 - bob))
        ankle = Vector((s * 0.104, y, 0.092 + lift))
        d = ankle - hip
        forward = Vector((0, d.z, -d.y)).normalized()
        knee = (ankle + hip) / 2 + forward * sqrt(max(0.0001, 0.409**2 - d.length_squared * 0.25))
        orient(thigh, f, hip, knee)
        orient(shin, f, knee, ankle)
        K.key_loc(foot, f, (s * 0.104, y, lift))
        K.key_rot(foot, f, (-lift * 2, 0, s * 0.09))

    def walk(self, nf, distance, period=34, phase=0, free=(-1, 1), stop=False, start=1):
        origin = self.root.location.copy()
        speed = distance / (nf - start)
        for f in range(start, nf + 1):
            t = (f - start) / period + phase
            weight = K.smooth((nf - f) / 12) if stop else 1
            loc = origin + self.root.rotation_euler.to_matrix() @ Vector(
                (0.012 * sin(tau * t) * weight, -speed * (f - start), 0)
            )
            K.key_loc(self.root, f, loc)
            bob = 0.027 * cos(t * tau) ** 2 * weight
            K.key_loc(self.body, f, (0, 0, 0.94 - bob))
            K.key_rot(self.body, f, (0.034, 0.014 * sin(t * tau), 0.068 * cos(t * tau) * weight))
            for s in (-1, 1):
                u = (t + (0.5 if s > 0 else 0)) % 1
                y = speed * period / self.scale * (u - 0.25 - K.smooth(2 * u - 1)) * weight
                lift = 0.101 * sin(pi * max(0, 2 * u - 1)) ** 2 * weight
                self.step(s, f, y, lift, bob)
                if s in free:
                    self.reach(
                        s,
                        f,
                        (s * 0.25, -0.075 - y * 0.78, 0.807 + y * y * 0.57),
                        (s * 0.25, 0.016 - y * 0.37, 1.061 + y * y * 0.11),
                    )

    def sit(self):
        self.root.location.z -= 0.35
        for s, (thigh, shin, foot) in self.legs.items():
            knee = (s * 0.144, -0.406, 0.877)
            orient(thigh, 1, (s * 0.09, 0, 0.915), knee)
            orient(shin, 1, knee, (s * 0.137, -0.43, 0.445))
            K.key_loc(foot, 1, (s * 0.137, -0.43, 0.35))
            self.reach(s, 1, (s * 0.159, -0.4, 1.127), (s * 0.235, -0.133, 1.072), (-1.53, s * 0.33, 0))
