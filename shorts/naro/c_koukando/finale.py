"""第7章の演技。回想と冒頭のカメラは元の撮影手順を再使用する。"""

from dataclasses import replace
from math import cos, pi, sin
from math import radians as rad

from chars import SPECS, box, build_character
from mathutils import Vector
from PIL import ImageFilter

import committee
import festival
import finale_faces
import keepsake
from festival import NAMES, F, K, X
from festival_faces import express
from keepsake_faces import express as emotion
from keepsake_sets import over_river
from madoka import M, handset, phone_pose, reach, walk, wave
from parts import GIRL, ROOF, ease
from parts.p04 import SUN
from parts.p05 import WING
from parts.p07 import BENCH, REPRISE
from school import B, Y

FLASH = {
    "inverted": (committee, SUN),
    "pout": (committee, SUN),
    "forced": (festival, WING),
    "treasure": (keepsake, SUN),
}


def memory(s):
    module, place = FLASH[s.fx]
    return module, replace(s, place=place, actor=GIRL)


def stage(s, dest, size):
    if s.fx in FLASH:
        module, source = memory(s)
        return module.stage(source, dest, size)
    if s.fx in REPRISE:
        from film import prepare

        return prepare(REPRISE[s.fx], dest, size)
    return build(s, dest, size)


def perform(s, actors, cam, t, u, animate):
    f = s.fx
    if f in FLASH:
        module, source = memory(s)
        track = module.perform(source, actors, cam, t, u, animate)
        track.pop("score", None)
        if f in ("forced", "pout"):
            cam.data.ortho_scale = max(3.3, cam.data.ortho_scale)
            cam.location.z = 2.77 if f == "forced" else 2.77 - 16 * 0.017455
        return track
    if f in REPRISE:
        original = replace(REPRISE[f], captions=s.captions)
        cam.data.shift_y = 0
        track = animate(original, actors, cam, t, u)
        if f in ("smile", "doubt"):
            # Keep the original lens and orbit, shift the gate just enough for the crown.
            cam.data.shift_y = max(
                0, ((0.124 if f == "doubt" else 0.066) - track["y"]) * 9 / 16
            )
        if f != "doubt":
            finale_faces.apply(
                actors,
                M,
                "wet",
                f == "smile"
                and any(
                    a <= t < b and int((t - a) * 8) % 2 == 0 for a, b, *_ in s.captions
                ),
                any(0 <= t - b < 0.11 for b in original.blinks),
            )
        return track
    return act(s, actors, cam, t, u)


def one(key, mood, angle, w, z=2.74, x=None):
    return (
        w,
        z,
        (0.065 * w * (1 if angle > 0 else -1) if x is None else x),
        [(key, 0, angle, mood)],
    )


def pair(left, right, w, z, gap=1, angle=24):
    return w, z, 0, [(left[0], -gap, angle, left[1]), (right[0], gap, -angle, right[1])]


DUET = (Y, "neutral"), (M, "soft")
BACKS = (Y, "neutral"), (M, "wonder")
PLAN = {
    "turn7": one(M, "bloom", -23, 5.5, 2.39, -0.13),
    "name7": one(Y, "surprise", 15, 3.94),
    "talk": pair(*DUET, 7.38, 2.02, 1.37, 33),
    "answer": one(M, "soft", -18, 4.13, 2.69),
    "still7": one(Y, "neutral", 9, 3.42, 2.79, 0.06),
    "cheat": one(Y, "shy", 26, 4.89, 2.37),
    "tilt": one(M, "wonder", -12, 3.62, 2.81),
    "today7": pair(*DUET, 5.76, 2.42, 1.07, 30),
    "either": one(Y, "neutral", 23, 4.62, 2.52),
    "happy": one(Y, "smile", 7, 3.52, 2.79, 0.06),
    "clumsy7": pair((Y, "smile"), (M, "avert"), 6.74, 2.1, 1.13),
    "patience": one(M, "wistful", -12, 3.79, 2.76),
    "more7": one(Y, "neutral", 19, 4, 2.62),
    "tremble": one(Y, "neutral", 8, 1.73, 1.33, 0.36),
    "confess": one(Y, "shy", 6, 3.26, 2.795, 0.04),
    "teardrop": one(M, "wide", -8, 3.31, 2.81, -0.04),
    "pico": one(Y, "neutral", 4, 1.52, 1.48, -0.25),
    "return7": one(M, "memory", 19, 5.16, 3.04, 0),
    "closer": one(M, "memory", -17, 5, 2.39, -0.33),
    "forever": one(M, "memory", -7, 3.32, 2.82, -0.08),
    "rise7": one(M, "softest", 9, 7, 3.35, 0),
    "bloom7": pair(*BACKS, 12.6, 4.3, 0.95, 173),
    "hands7": pair(*BACKS, 1.85, 1.23, 0.95, 178),
    "last7": pair(*BACKS, 19.9, 5.32, 1.03, 171),
}


def build(s, dest, size):
    if s.place != ROOF:
        from finale_sets import stage

        return stage(s, dest, size, PLAN[s.fx])
    from film import prepare

    f = s.fx
    cast = PLAN[f][-1]
    scene, cam, a, bg = prepare(replace(s, actor=NAMES[cast[0][0]]), dest, size)
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "FAST" if size[0] < 960 else "BALANCED"
    cam.data.type = "ORTHO"
    cam.rotation_euler = (pi / 2, 0, 0)
    actors = {cast[0][0]: a}
    if len(cast) > 1:
        actors[M] = build_character(SPECS[M], style="C")
    if f == "pico":
        handset(a)
        a["phone"].location = (-0.285, -0.236, 1.38)
        a["phone"].rotation_euler.z = rad(180)
        box(
            a,
            "ポケット",
            "32354c",
            (-0.285, -0.306, 1.285),
            (0.425, 0.054, 0.51),
            0.026,
        )
    if f in ("confess", "still7", "more7", "happy", "name7"):
        # 目にかかる毛先だけを、根元を動かさず風で上げる。
        for lock in a["head"].children_recursive:
            if lock.name.startswith("fringe"):
                for v in lock.data.vertices:
                    v.co.z += 0.108 * ease((-v.co.z - 0.29) / 0.48)
    if f in ("bloom7", "hands7", "last7"):

        def sky(t, u, track):
            return over_river(size, "drowned" if f == "hands7" else "river", t, u)

        bg = sky
    elif f in ("forever", "teardrop", "confess"):
        bg = bg.filter(ImageFilter.GaussianBlur(11))
    return scene, cam, actors, bg


def act(s, actors, cam, t, u):
    f = s.fx
    w, z, x, cast = PLAN[f]
    r = ease(u)
    w *= 1 + (0.105 if f in ("last7", "rise7", "without", "alone") else -0.079) * r
    if f == "closer":
        w -= 0.68 * r
        z += 0.24 * r
    if f == "rise7":
        z += 1.65 * r
    if f == "turn7":
        x += 0.23 * (1 - r)
    cam.data.ortho_scale = w
    cam.location = (x, -16, z)
    track = {"width": w, "marks": {}, "crop": [27 + 20 * u, 20, 872]}

    def project(v):
        return [0.5 + (v[0] - x) / w, 0.5 + (z - v[2]) * 16 / (9 * w)]

    for i, (key, px, yaw, mood) in enumerate(cast):
        a = actors[key]
        who = NAMES.get(key, key)
        phase = 2.47 * t + i
        a.location = (px, 0, 0.012 * sin(phase))
        a.rotation_euler = (0, 0, rad(yaw))
        h = a["head"]
        h.rotation_euler = tuple(
            map(
                rad,
                (1.3 * sin(phase), 1.8 * cos(phase * 0.67), 2.6 * sin(phase * 0.76)),
            )
        )
        if f == "pico":
            display = next(
                o for o in a["phone"].children if o.name.startswith("display")
            )
            bs = display.active_material.node_tree.nodes["Principled BSDF"]
            bs.inputs["Emission Strength"].default_value = 2.2 * max(
                0, 1 - abs(t - 0.26) / 0.19
            )
            bs.inputs["Base Color"].default_value = (0.021, 0.025, 0.064, 1)
        if key == M:
            wind = 1 if s.place == ROOF else 0.32
            for j in range(-3, 4):
                lock = a[f"flow{j}"]
                lock.rotation_euler.y = rad(
                    wind * (6 + 6 * sin(4 * t + j * 0.38) + 2 * sin(7 * t + j))
                )
                lock.rotation_euler.x = rad(wind * (2 + 2 * sin(3 * t + j)))
            for j in [-1, 1]:
                a[f"side{j}"].rotation_euler.y = rad(wind * (2 + 2.5 * sin(4 * t + j)))
        if s.place == ROOF:
            if "tie" in a:
                a["tie"].rotation_euler.y = rad(6 * sin(3.9 * t))
            if f == "turn7":
                a.rotation_euler.z = rad(-165 + 142 * ease((u - 0.14) / 0.29))
                h.rotation_euler.z += rad(22 * sin(pi * ease((u - 0.06) / 0.41)))
            if f in ("tilt", "forever", "patience"):
                h.rotation_euler.y -= rad((11 if f == "tilt" else 5) * ease(u * 2))
            if f in ("cheat", "confess", "still7"):
                h.rotation_euler.x += rad(6 - 10 * ease(u * 3))
            if f in ("confess", "tremble"):
                a.location.x += 0.005 * sin(t * 26)
                reach(
                    a,
                    "L",
                    (
                        0.476 + 0.016 * sin(t * 27),
                        -0.28,
                        1.16 + 0.024 * sin(21 * t) + 0.067 * r,
                    ),
                )
                a.location.z += 0.033 * sin(pi * ease(u * 3))
            if f == "closer":
                walk(a, t, 5, 0.68 * sin(pi * u))
                a.location.x -= 0.22 * r
            if f in ("bloom7", "hands7", "last7"):
                h.rotation_euler.x -= rad(14)
                j = 1 if key == M else -1
                k = 0 if f == "bloom7" else ease(u * 1.49) if f == "hands7" else 1
                target = Vector(
                    (j * (0.32 - 0.252 * k), 0.04, 1.16 + 0.06 * k + 0.018 * sin(3 * t))
                )
                reach(
                    a,
                    "L" if j > 0 else "R",
                    a.rotation_euler.to_matrix().inverted() @ (target - a.location),
                )
        else:
            mood = school_action(s, actors, key, mood, t, u, i)
            if f == "stairs":
                from finale_sets import climb

                climb(a, cam, u)
        blink = f not in (
            "confess",
            "forever",
            "teardrop",
            "return7",
            "struck",
            "spit",
        ) and any(0 <= t - b - 0.14 * i < 0.115 for b in s.blinks)
        opened = any(
            start <= t < end and role == who and int((t - start) * 8) % 2 == 0
            for start, end, role, _ in s.captions
        )
        if f in ("bite", "half7"):
            opened = cos(4 * t) > 0.57
        if key.startswith("mate") and (
            cast is YARD_CAST or f in ("friends7", "wow", "best")
        ):
            if f == "friends7":
                opened = sin(8 * t + 0.6) > 0
            elif cast is YARD_CAST:
                opened = key in (X, "mate3", "mate7") and sin(5 * t + i) > 0
            finale_faces.apply(a, key, mood, opened, blink)
        elif (
            key == B
            or (key == Y and mood != "pale")
            or f in ("confess", "forever", "teardrop", "closer", "return7")
        ):
            style = {
                "confess": "confess",
                "teardrop": "well" if u > 0.38 else "wide",
                "forever": "fall" if u > 0.42 else "wet",
                "closer": "wet",
                "return7": "well",
            }.get(f, mood)
            finale_faces.apply(a, key, style, opened, blink)
        elif key in (Y, M) and mood not in ("tears", "pale", "worried"):
            if f == "friends7":
                opened = sin(8 * t) > 0
            emotion(a["face_mesh"], who, mood, opened, blink)
        else:
            express(a, key, mood, who, s, t, 0.14 * i)
        track["marks"][who] = {
            "feet": project(a.location),
            "top": project(a.location + Vector((0, 0, 3.556 * a.scale.z))),
            "open": opened,
        }
    return track


# 数字が消える順。横位置、足元の高さ（奥行き）、体の向き、表情。
YARD_POSITIONS = {
    X: (-4.78, -0.15, 51, "laugh"),
    F: (-3.06, 0.02, -43, "smile"),
    "mate3": (6.02, 0.28, -50, "smile"),
    "mate2": (4.16, 0.64, 36, "laugh"),
    "mate4": (-1.48, 0.98, -132, "smile"),
    "mate5": (1.61, 1.2, -144, "smile"),
    "mate6": (-6.24, 1.60, 64, "smile"),
    "mate7": (2.85, 1.76, 143, "smile"),
    M: (0, 1.92, -12, "bloom"),
}
YARD_CAST = [(k, px, angle, mood) for k, (px, _, angle, mood) in YARD_POSITIONS.items()]
SEATS = (Y, "neutral"), (B, "dry")
SENIORS = (K, "doubt"), (M, "soft")
AUDIENCE = [
    (f"mate{i}", (i - 4) * 1.72, 171 if i < 4 else -171, "neutral") for i in range(9)
]
PLAN.update(
    {
        "morning7": (20, 4.58, 0, YARD_CAST),
        "crowd7": (15.66, 3.44, 0, YARD_CAST),
        "apron": one(M, "bloom", -12, 5.64, 2.64, 0.04),
        "reply": one(Y, "smile", 18, 3.81),
        "hundred": one(M, "soft", -7, 4.34, 3.02, -0.03),
        "relieved": one(Y, "smile", 8, 3.43, 2.8, 0.04),
        "closed": one(Y, "surprise", 24, 4.45, 2.55),
        "wait7": one(Y, "surprise", 6, 3.53, 2.76, 0.1),
        "erase": (15.57, 3.2, 0, YARD_CAST),
        "flicker": one(M, "bloom", -9, 5.24, 2.96, 0),
        "gone": one(Y, "pale", 13, 3.76, 2.74),
        "blind": (
            10,
            2.42,
            0,
            [(Y, -2, 162, "neutral"), (M, 1.7, 18, "bloom"), (F, 3.48, -25, "smile")],
        ),
        "friends7": pair((M, "laugh"), (F, "laugh"), 5.54, 2.54, 0.97, 22),
        "alone": one(Y, "pale", 17, 8, 1.94, 0.94),
        "afraid": one(Y, "neutral", 9, 3.59, 2.25, 0.1),
        "real": one(M, "soft", -19, 4.54, 2.55),
        "noodles": one(B, "grin", -4, 1.94, 1.68, 0),
        "daichi": one(B, "toothy", -18, 5.58, 2.31),
        "listen7": one(Y, "neutral", 22, 3.82, 2.15),
        "like": pair(*SEATS, 6.1, 2.11, 1.16),
        "spit": one(B, "spit", -14, 4.57, 2.53),
        "value": one(Y, "neutral", 9, 3.52, 2.27, 0.04),
        "absurd": one(B, "dry", -23, 3.67, 2.77),
        "face7": pair(*SEATS, 6.86, 2.02, 1.16, 27),
        "struck": one(Y, "surprise", 5, 3.36, 2.28, 0.1),
        "share": pair((Y, "surprise"), (B, "toothy"), 5.98, 2.04, 1.19, 14),
        "bite": one(Y, "smile", 6, 4.13, 2.075, 0.03),
        "half7": pair((Y, "smile"), (B, "toothy"), 7.64, 1.79, 1.01, 8),
        "notice7": (
            11.2,
            2.53,
            0,
            [(Y, -3, 154, "neutral"), (K, 0.23, 27, "doubt"), (M, 2.64, -21, "wonder")],
        ),
        "bow": pair(*SENIORS, 6.9, 2.07, 1.24, 30),
        "accept7": one(M, "wonder", -22, 3.77),
        "light7": pair(*SENIORS, 5.73, 2.45, 1.12, 26),
        "flush7": one(K, "freeze", 16, 4.13, 2.92),
        "senior7": one(Y, "neutral", 21, 4.47, 2.45),
        "ear": one(K, "shy", 27, 3.63, 2.92),
        "realise": one(Y, "smile", 8, 3.55, 2.78, 0.1),
        "without": pair((K, "shy"), (M, "bloom"), 8.46, 2.04, 1.32, 26),
        "blackout": (19, 4.7, 0, AUDIENCE),
        "galaxy": (25, 6.21, 0, AUDIENCE),
        "dome": (19, 6.86, 0, AUDIENCE),
        "wow": one(F, "wonder", -16, 4.38, 2.59),
        "best": pair((X, "laugh"), (F, "smile"), 6.45, 2.3, 1.04, 12),
        "applause": one(M, "stars", -14, 3.83, 2.76),
        "seeking": one(M, "worried", -16, 5.14, 2.38),
        "here": one(Y, "smile", 19, 4.94, 2.4),
        "found": one(M, "bloom", -9, 3.54, 2.8),
        "empty": one(Y, "smile", 7, 3.81, 2.77),
        "run7": one(Y, "neutral", -18, 7.83, 2, 0),
        "stairs": one(Y, "neutral", -90, 8.67, 2.63, 0),
    }
)


def school_action(s, actors, key, mood, t, u, i):
    a = actors[key]
    h = a["head"]
    f = s.fx
    if f in ("morning7", "crowd7", "erase"):
        depth = YARD_POSITIONS[key][1]
        a.scale = (1 - 0.155 * depth,) * 3
        a.location.y = 3 * depth
        a.location.z += depth
        if key in ("mate3", "mate6"):
            walk(a, t + i, 5, 0.55)
            a.location.x += (0.48 if key == "mate6" else -0.48) * (u - 0.5)
        elif key in (X, "mate2"):
            h.rotation_euler.z += rad(9 * sin(2 * t + i))
            reach(a, "R", (-0.49, -0.63, 1.78 + 0.13 * sin(4 * t + i)))
        elif key == M:
            wave(a, t, 0.78)
        else:
            h.rotation_euler.x += rad(5 * sin(2.8 * t + i))
    if f in ("closed", "wait7"):
        phone_pose(a, 0.78 + 0.055 * sin(4 * t))
        h.rotation_euler.x += rad(9 if f == "closed" else 7 - 13 * ease(u * 2))
    if f in ("apron", "hundred"):
        wave(a, t, 1 - ease((u - 0.59) / 0.4) if f == "apron" else 0.18)
    if f == "relieved":
        h.rotation_euler.x += rad(7 * sin(pi * u))
    if s.place == BENCH:
        if key == Y or (key == B and f == "half7"):
            a.location.z -= 0.54
            if f in ("alone", "like", "face7", "share", "half7"):
                if f != "half7":
                    for sign, side in ((1, "L"), (-1, "R")):
                        reach(a, side, (sign * 0.34, -0.371, 0.98))
            else:
                for side in ("L", "R"):
                    a["leg." + side].rotation_euler.x = rad(-72)
        if f in ("afraid", "alone"):
            h.rotation_euler.x += rad(7)
        if f == "struck":
            h.rotation_euler.x += rad(6 - 11 * ease(u * 3))
        if key == B and f in ("like", "face7", "share"):
            a.location.y = -0.68
        if key == B or f in ("bite", "half7"):
            if f == "daichi":
                walk(a, t, 6, 1 - u)
                a.location.x += 0.75 * (1 - ease(u * 1.6))
            if f == "spit":
                h.rotation_euler.x += rad(
                    14 * sin(19 * t) * ease(t / 0.4) * (1 - ease(t / 1.21))
                )
                if t > 1.23:
                    mood = "dry"
            if f == "absurd":
                h.rotation_euler.z += rad(7 * sin(6 * t))
            from finale_sets import meal

            meal(a, key, f, t, u)
        elif f == "share":
            reach(
                a,
                "L",
                (0.51 + 0.26 * ease(u * 1.6), -0.51, 1.82 + 0.23 * ease(u * 1.6)),
            )
    if key == K:
        bow = {
            "bow": ease(u * 2.7),
            "light7": 1 - 0.77 * ease((u - 0.59) / 0.37),
            "flush7": 0.3 * (1 - ease(u * 3)),
        }.get(f, 0)
        a.rotation_euler.x = rad(12 * bow)
        h.rotation_euler.x += rad(9 * bow)
        if f in ("flush7", "ear", "without"):
            if f == "flush7" and u > 0.43:
                mood = "shy"
            h.rotation_euler.y += rad(4 * sin(pi * u))
    if f == "accept7":
        h.rotation_euler.x += rad(8 * sin(pi * u))
    if f in ("wow", "best", "applause", "dome", "galaxy", "here"):
        h.rotation_euler.x -= rad(8 * ease((u - i * 0.014) * 3))
    if f == "best" and key == X:
        wave(a, t, ease(t / 0.4))
    if f == "seeking":
        h.rotation_euler.z += rad(15 * sin(2 * pi * u))
    if f == "found":
        if u < 0.24:
            mood = "worried"
        h.rotation_euler.y -= rad(6 * ease((u - 0.23) / 0.46))
    if f == "here":
        wave(a, t, ease((u - 0.09) * 2))
    if f == "run7":
        a.location.x += 1.7 - 3.4 * u
        walk(a, t, 10, 1.5)
    return mood
