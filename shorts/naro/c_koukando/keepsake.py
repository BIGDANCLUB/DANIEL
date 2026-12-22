"""第6章。画面の右、奥、上が +X、+Y、+Z。手の目標点は舞台座標で共有。"""

from functools import partial
from math import cos, pi, sin

from chars import linear
from make_sheet import camera, lamp, setup
from mathutils import Matrix, Vector

from committee import lighting
from keepsake_faces import express
from keepsake_models import Props, doll, pos, rot, scale
from keepsake_sets import SKY, background, fair, interior
from parts import BOY as Y
from parts import FPS, NIGHT, ease
from parts import GIRL as M
from parts.p06 import FAIR, ROOM
from parts.p06 import LAD as B
from parts.p06 import LASS as G


# 画幅、中心の高さ、左右の寄り、出演者と向き。少年が左、少女が右。
def solo(who, mood, yaw, w, z=None, x=None):
    if z is None:
        z = 1.81 if who in (G, B) else 2.61
    if x is None:
        x = 0.074 * w * (1 if yaw > 0 else -1)
    return w, z, x, [(who, mood, yaw, 0)]


def pair(w, z, him, her, kid=False, angle=25, gap=0.93):
    return (
        w,
        z,
        0,
        [(B if kid else Y, him, angle, -gap), (G if kid else M, her, -angle, gap)],
    )


SHOTS = {
    "tidy": pair(7.72, 2, "smile", "soft"),
    "grateful": solo(M, "bloom", -21, 4.08, 2.77),
    "listen": solo(Y, "smile", 18, 3.1),
    "cool": solo(M, "avert", -6, 2.81, 2.73, -0.06),
    "slip": solo(Y, "surprise", 0, 1.92, 1.77, 0.23),
    "fluster": solo(Y, "shy", 21, 3.67),
    "lift": solo(M, "soft", 0, 2.88, 1.04, 0.56),
    "floor": (1.45, 0.12, 0, []),
    "fallen": pair(6.22, 2.23, "neutral", "wonder"),
    "pickup": (1.63, 0.36, 0, []),
    "palm": solo(Y, "surprise", 12, 3.14, 2.38),
    "old": (1.21, 1.98, 0, []),
    "familiar": solo(Y, "neutral", 26, 2.53, 2.63),
    "pin": solo(M, "wistful", -6, 3.56, 2.77, -0.09),
    "lonely": solo(M, "wistful", -23, 2.57, 2.68, -0.26),
    "sunstar": (0.92, 1.99, 0, []),
    "lanterns": (8, 2, 0, []),
    "crowd6": (7, 2, 0, []),
    "lostgirl": solo(G, "wet", -15, 5.87, 1.42, -0.77),
    "crouch": pair(4.86, 1.51, "neutral", "wet", True, 29),
    "crying": solo(G, "wet", -16, 2.92, 1.81),
    "promise": solo(B, "smile", 19, 3.29),
    "search": solo(B, "neutral", 1, 2.48, 1.1, 0.19),
    "gift": solo(B, "smile", 13, 3.85, 1.64),
    "new": (1.06, 1.24, 0, []),
    "guide": solo(B, "smile", 24, 3.36, 1.69),
    "accept": (1.72, 1.19, 0, []),
    "reflection": solo(G, "stars", -4, 2.26, 1.77, -0.04),
    "yes": solo(B, "smile", 16, 2.85),
    "walk6": pair(5.98, 1.32, "smile", "wonder", True, 8, 0.846),
    "trip": pair(2.87, 0.48, "smile", "wide", True, 8, 0.846),
    "catch": pair(4.32, 1.55, "surprise", "wide", True, 22, 0.846),
    "often": solo(B, "smile", 28, 3.42),
    "firstsmile": solo(G, "bloom", -13, 2.92),
    "launch": (9, 3, 0, []),
    "river": pair(14.6, 3.89, "awe", "awe", True, 171, 0.81),
    "wonderboy": solo(B, "awe", 14, 3.48, 1.98),
    "pretty6": solo(G, "awe", -10, 2.95, 1.91),
    "mother": (9, 2, 0, []),
    "run6": solo(G, "smile", 165, 6, 1.42, 0),
    "name": solo(G, "smile", -15, 3.87, 1.78, -0.22),
    "inaudible": solo(B, "smile", 8, 2.74, 1.9, 0.075),
    "drowned": (8, 2, 0, []),
    "goodbye": solo(G, "bloom", -12, 4.46, 1.62, -0.26),
    "return6": (1.16, 1.98, 0, []),
    "remember": solo(Y, "surprise", 15, 3.07),
    "nod": solo(M, "soft", -22, 4.16, 2.75),
    "silent": solo(M, "memory", -6, 2.81, 2.69, -0.025),
    "always": pair(5.84, 2.39, "smile", "memory", angle=31),
    "entrance6": solo(M, "bloom", -28, 3.78, 2.66),
    "heart6": solo(M, "shy", -5, 2.44, 2.57, -0.061),
    "year": solo(Y, "surprise", 22, 3.71),
    "nodagain": solo(M, "soft", -17, 3.05),
    "wish": pair(6.65, 2.09, "neutral", "memory", angle=22),
    "clumsy": solo(M, "avert", -8, 4.12, 2.74),
    "fear": solo(M, "wistful", -22, 2.92, 2.67, -0.29),
    "mirror": solo(M, "soft", 5, 5.78, 2.18, 0),
    "practice": solo(M, "crooked", 0, 3.48, 2.63, 0),
    "study": solo(M, "soft", -14, 4.69, 2.15),
    "doze": solo(M, "crumbs", 8, 2.73, 1.98, 0.05),
    "balance": solo(M, "soft", 12, 7.95, 2, 0),
    "blushing": solo(M, "flush", -9, 2.84, 2.65),
    "perfect": solo(Y, "neutral", 15, 3.8),
    "forme": pair(5.42, 2.41, "smile", "shy", angle=31),
    "wholeyear": solo(M, "memory", -22, 3.28, 2.74),
    "ticks": (6, 2, 0, []),
    "asforme": solo(Y, "neutral", 10, 3.21),
    "easier": pair(6, 2.25, "smile", "soft"),
    "dots6": solo(M, "dots", -6, 2.8, 2.63, -0.07),
    "poster": solo(Y, "smile", 23, 3.31),
    "red": solo(M, "panic", -17, 3.96, 2.75),
    "blue6": pair(5.36, 2.48, "smile", "panic", angle=20),
    "forget": solo(M, "panic", -5, 3.06, 2.55, -0.08),
    "chuckle": solo(Y, "laugh", 18, 3.18),
    "giggle": solo(M, "laugh", -22, 3.52),
    "together": pair(7.66, 1.95, "laugh", "laugh", angle=20),
    "giveback": (2.04, 1.95, 0, []),
    "neverlost": solo(Y, "smile", 8, 2.88, 2.68, 0.1),
    "wide6": solo(M, "wide", -17, 3.04, 2.62),
    "treasure": solo(M, "softest", -4, 3.9, 2.47, -0.032),
    "reason": pair(5.94, 2.48, "smile", "softest", angle=15),
    "feelings": solo(Y, "neutral", 23, 3.03),
    "numbers": pair(8.16, 2, "neutral", "softest", angle=26),
    "trial": solo(Y, "sleep", 0, 2.51, 1.68, 0.55),
    "asleep": solo(Y, "sleep", 0, 5.04, 2.07, 0),
}


def stage(s, dest, size):
    if s.place == FAIR:
        fair()
    elif s.place != ROOM:
        interior(s.place)
    back = partial(backdrop, s, size)
    if s.fx in ("launch", "drowned", "ticks", "lanterns", "crowd6", "mother"):
        return None, None, None, back
    scene = setup("CYCLES", True)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.use_persistent_data = True
    scene.cycles.samples = 2
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "FAST" if size[0] < 960 else "BALANCED"
    scene.view_settings.exposure = -0.53
    world = scene.world.node_tree.nodes["Background"]
    tint = {NIGHT: "6371c5", FAIR: "eed5ff"}.get(s.place, "ffd1be")
    world.inputs[0].default_value = (*linear(tint), 1)
    cam = camera((0, -16, 2), (0, 0, 2), 4)
    flash = None
    if s.place == NIGHT:
        lamp((0.63, -1.13, 1.8), 6, 0.42, "89cfff", (-0.39, 0, 2))
        lamp((-3, 1, 5), 250, 3, "688aff")
        lamp((4, 2, 4), 95, 3, "c793ff")
    else:
        lighting(s, 0)
        if s.place == FAIR:
            rim, fill, bounce, flash = [
                ob for ob in scene.objects if ob.type == "LIGHT"
            ]
            rim.data.color = linear("ff9861")
            fill.data.color = linear("ffedea")
            bounce.data.color = linear("ffcbd1")
            flash.data.color = linear("aebfff")
    actors = {who: doll(who, s.place == NIGHT) for who, *_ in SHOTS[s.fx][3]}
    return scene, cam, (actors, Props(), flash), back


def perform(s, stage, cam, t, u, animate):
    w, z, x, cast = SHOTS[s.fx]
    f = s.fx
    # 手元のインサートは元の画角を保つ。顔のアップは寄り終わりにも頭頂を残す。
    if len(cast) == 1 and f not in ("slip", "lift", "search", "trial", "asleep"):
        kid = s.place == FAIR
        w = max(w, 3.12 if kid else 3.42)
        if f == "dots6":
            w, z = 3.81, 2.81
        if f in ("palm", "heart6", "treasure"):
            w = 4.32
        if f == "study":
            w = 5.20
        if f == "guide":
            w, z = 3.85, 1.64
        if f in ("reflection", "firstsmile", "pretty6"):
            w, z, x = 3.72, 1.77, -0.39
        crown = 2.59 if kid else 2.87 if f == "doze" else 3.52
        z = max(z, crown - w * 0.222)
    # 数字を出すカットはパンやズームの全区間で頭上に余白を取る。
    score = f in (
        "tidy",
        "grateful",
        "fallen",
        "nod",
        "always",
        "entrance6",
        "wish",
        "clumsy",
        "forme",
        "easier",
        "red",
        "blue6",
        "together",
        "reason",
        "numbers",
    )
    if score:
        z = max(z, 3.52 - 0.168 * w)
    k = ease(u)
    w *= 1 + (0.105 if f in ("river", "numbers", "together", "asleep") else -0.091) * k
    if f == "sunstar":
        w *= 1 - 0.31 * k
    if f == "dots6":
        w *= 1 - 0.137 * ease(t / 0.3)
    if cam is None:
        w = SHOTS[f][0]
    if f == "run6":
        x = 0.6 * (k - 0.5)
    if f == "lift":
        z -= 0.58 * ease((u - 0.56) / 0.36)
    if f == "crouch":
        z -= 0.09 * k
    if f == "catch":
        z += 0.13
    track = {"width": w, "x": x, "z": z, "marks": {}}
    if score:
        track["score"] = True
    if cam is None:
        return track
    cam.data.ortho_scale = w
    cam.location = (x, -16, z)
    # 透明な左右の余白はサンプリングの対象から外す。
    render = cam.users_scene[0].render
    if len(cast) == 1 and f not in (
        "slip",
        "lift",
        "study",
        "doze",
        "balance",
        "run6",
        "trial",
        "asleep",
    ):
        render.use_border = True
        render.border_min_x = max(0, 0.5 + (-1.2 - x) / w)
        render.border_max_x = min(1, 0.5 + (1.2 - x) / w)
    actors, props, flash = stage
    props.counts.clear()
    if flash and f in SKY:
        q = sum(max(0, 1 - abs(t - b) / 1.23) ** 2 for b in (0.57, 1.51, 2.63, 4.5))
        flash.data.color = Vector(linear("aebfff")).lerp(
            Vector(linear("ffdfa6")), min(q, 1)
        )
        flash.data.energy = 389 + 560 * q
    pose(s, actors, props, t, u, track)
    return track


def segment(props, model, start, end, thickness, extra):
    d = end - start
    transform = (
        Matrix.Translation(start.lerp(end, 0.5))
        @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    )
    props.place(model, transform @ scale(thickness, thickness, d.length + extra))


def hand(props, p, k=1):
    props.place("hand", Matrix.Translation(p) @ scale(k))


def arms(props, who, base, targets):
    kid = who in (B, G)
    k = 0.8 if kid else 1
    for j, target in targets.items():
        a = base @ Vector((j * (0.304 if kid else 0.397), 0, 1.243 if kid else 2.02))
        delta = target - a
        bend = Vector((j * 0.33, 0, -1))
        bend -= bend.project(delta)
        b = (
            a.lerp(target, 0.49)
            + bend.normalized()
            * max(0, (0.45 * k) ** 2 - 0.25 * delta.length**2) ** 0.5
        )
        segment(props, who, a, b, k, 0.246 * k)
        segment(props, who, b, b.lerp(target, 0.72), k * 1.022, 0.181 * k)
        hand(props, target, k)


def pose(s, actors, props, t, u, track):
    f = s.fx
    w, x, z = track["width"], track["x"], track["z"]
    night = s.place == NIGHT

    def project(v):
        px, _, pz = v
        return 0.5 + (px - x) / w, 0.5 + (z - pz) / w * 16 / 9

    def key(p, angle=-9):
        track["key"] = project(p)
        props.place(
            "shiny" if s.place == FAIR else "worn",
            Matrix.Translation(p) @ rot(angle, "Y") @ rot(9 * sin(2 * t)),
        )

    r = ease(u)
    if f in ("old", "sunstar", "return6", "new", "accept", "giveback"):
        child = s.place == FAIR
        level = 1.18 if child else 1.92
        k = 0.84 if child else 1
        passing = f in ("accept", "giveback")
        progress = ease((u - 0.14) / 0.67) if passing else 0
        p = Vector(
            (
                -0.218 + 0.388 * progress if passing else 0,
                -0.59,
                level + 0.029 * sin(t * 1.4),
            )
        )
        for j in (-1, 1) if passing else (1,) if f == "return6" else (-1,):
            dist = (
                0.04 + 0.44 * (ease((u - 0.63) / 0.29) if j < 0 else 1 - ease(u / 0.46))
                if passing
                else 0
            )
            for i in range(2 if f == "accept" and j == 1 else 1):
                palm = p + Vector(
                    (
                        j * (dist + 0.065 + 0.112 * i),
                        0.105 - 0.044 * i,
                        -0.086 - 0.033 * i,
                    )
                )
                sleeve = (B if j < 0 else G) if child else (Y if j < 0 else M)
                segment(
                    props,
                    sleeve,
                    palm + Vector((j, 0.05, -0.41)),
                    palm + Vector((j * 0.159, 0, -0.053)),
                    k,
                    0.139,
                )
                hand(props, palm, k * 1.19)
        key(p, 9 * sin(t))
    if f in ("floor", "pickup"):
        rise = ease((u - 0.43) / 0.53) if f == "pickup" else 0
        bounce = 0.089 * abs(sin(10 * t)) * max(0, 1 - t) if f == "floor" else 0
        p = Vector((0, -0.44, 0.062 + 0.55 * rise + bounce))
        if f == "pickup":
            palm = p + Vector((-0.091, 0.091, 0.56 * (1 - ease(u / 0.41))))
            segment(
                props,
                Y,
                palm + Vector((-0.75, 0, 0.83)),
                palm + Vector((-0.11, 0, 0.101)),
                1,
                0.12,
            )
            hand(props, palm)
        key(p, 61 - 54 * rise + 175 * bounce)
    if f in ("tidy", "slip"):
        props.place("table", pos(0, -1.02))
    if f in ("study", "doze"):
        props.place("desk", pos(0, -0.78, 1.38))
    if night:
        props.place("sleeping" if f == "asleep" else "bed", pos(0, 0, 1.32))
        track["screen"] = project((0.627, 0, 1.604))

    for who, mood, yaw, px in SHOTS[f][3]:
        kid = who in (G, B)
        girl = who in (G, M)
        phase = 0 if girl else 0.86
        step = t * (10 if f == "run6" else 5.16)
        walk = f in ("balance", "walk6", "trip", "run6")
        breath = sin(2.16 * t + phase)
        pitch, tilt = 1 + 1.33 * breath, 1.83 * sin(t * 1.68 + phase)
        bob = 0.012 * breath
        turn = 2.7 * sin(1.26 * t + phase)
        lean = 0
        if walk:
            bob += 0.044 * abs(sin(step))
        if f in ("lostgirl", "crouch"):
            crouch = 1 if girl else ease((u - 0.03) / 0.41)
            bob -= 0.218 * crouch
            pitch = 10 if girl else 3
            tilt = 7 if girl else -8
        if f == "lostgirl":
            bob += 0.018 * sin(t * 14)
        if (
            f
            in (
                "grateful",
                "cool",
                "blushing",
                "clumsy",
                "fear",
                "lonely",
                "wish",
                "heart6",
                "silent",
                "forme",
            )
            and girl
        ):
            tilt += -5 * r
            pitch += 3.8 * r
            turn += 9 * r
        if f == "cool":
            mood = "avert" if u < 0.56 else "softest"
            tilt += 8 * r
        if f in ("nod", "nodagain", "firstsmile", "yes"):
            pitch += 11 * sin(pi * ease((u - 0.18) / 0.56))
        if f in (
            "fallen",
            "palm",
            "familiar",
            "search",
            "study",
            "asforme",
            "perfect",
            "feelings",
        ):
            pitch += 8 * (1 - ease((u - 0.48) / 0.43))
        if f == "fluster":
            tilt += 6 * sin(t * 7) * max(0, 1 - t)
        if f == "firstsmile":
            mood = "wonder" if u < 0.39 else "relief" if u > 0.59 else "bloom"
        if f in ("pretty6", "wonderboy", "river"):
            pitch = -11 - 9 * r
        if f == "catch" and girl:
            lean = -9 * (1 - ease(u / 0.72))
        if f == "trip" and girl:
            lean = -9 * ease((u - 0.43) / 0.52)
        if f == "run6":
            px = -0.74 + 1.48 * r
            yaw += 49 * ease((u - 0.75) / 0.25)
            turn += 14 * ease((u - 0.68) / 0.31)
        if f == "name":
            # Match the turn across the cut, skipping the profile.
            yaw = -45 + 30 * ease(t / 1.07)
            turn += 15 * sin(pi * ease(t / 0.94))
            tilt += 5 * r
        if f == "goodbye":
            tilt += 6
        if f == "mirror":
            mood = "bloom" if u > 0.34 else "wonder"
        if f == "practice":
            mood = "bloom" if u < 0.4 else "crooked"
        if f == "study":
            bob -= 0.36 * ease((u - 0.41) / 0.58)
        if f == "doze":
            bob -= 0.596
            tilt = 19
            pitch = 10
        if f == "balance":
            px = -0.91 + 1.82 * r
            tilt += 13 * ease((u - 0.54) / 0.25)
            if u > 0.75:
                mood = "wonder"
        if f == "red" and u < 0.19:
            mood = "dots"
        if f in ("forget", "red"):
            tilt += 5 * sin(t * 9)
        if f == "giggle" and u < 0.33:
            mood = "flush"
        if mood == "laugh":
            bob += 0.042 * abs(sin(t * 9 + phase))
            tilt += -6 if girl else 6
        if f == "treasure":
            pitch += 7.5 * sin(pi * ease((u - 0.28) / 0.38))
            tilt -= 4 * r
            if u < 0.17:
                mood = "wide"
            elif u > 0.67:
                tilt -= 3.5 * ease((u - 0.67) / 0.25)
        if night:
            bob = -0.727 + 0.016 * breath
            tilt = 15
            px = -0.39
        if f == "asleep":
            # 枕のくぼみに左のこめかみを預け、首から右へ布団の中に続く。
            bob, tilt, px = -0.81 + 0.009 * breath, -69, -0.94
            pitch, turn = 3, -8
            props.place("sleeper", pos(0, 0, 0.017 * breath))
        base = pos(px, 0, bob) @ rot(lean, "Y") @ rot(yaw)
        head, face, body = actors[who]
        headsize = scale(0.893, 0.926, 0.916) if kid else scale(0.86, 0.969, 1)
        h = (
            base
            @ pos(0, 0, 1.956 if kid else 2.814)
            @ rot(turn)
            @ rot(tilt, "Y")
            @ rot(pitch, "X")
            @ headsize
        )
        blink = mood not in (
            "dots",
            "panic",
            "wide",
            "wet",
            "stars",
            "awe",
            "laugh",
            "sleep",
            "crumbs",
        ) and any(0 <= t - b - phase * 0.42 < 0.118 for b in s.blinks)
        if f == "treasure":
            blink = 0.337 < u < 0.406
        if f in ("firstsmile", "inaudible", "name", "cool"):
            blink = False
        talking = any(
            role == who and start <= t < end and int((t - start) * FPS / 3) % 2 == 0
            for start, end, role, _ in s.captions
        )
        if f == "inaudible":
            # Two distinct syllables, a breath, then the rest of his name.
            talking = any(
                a <= t < b
                for a, b in (
                    (0.54, 0.82),
                    (0.96, 1.17),
                    (1.47, 1.84),
                    (1.94, 2.19),
                    (2.29, 2.43),
                )
            )
        if mood == "laugh":
            talking = sin(9 * t + phase) > -0.47
        track["marks"][who] = {
            "face": project(h @ Vector((0, -0.55, -0.257))),
            "top": project(h @ Vector((0, 0, 0.73))),
            "open": talking,
        }
        head.matrix_world = h
        express(face, who, mood, talking, blink)
        if night:
            continue
        body.matrix_world = base
        for j, side in [(-1, "R"), (1, "L")]:
            a = 17 * j * sin(step) if walk else 0
            if f == "trip" and girl and j < 0:
                a = -27 * ease(u)
            if f in ("lostgirl", "crouch"):
                a = -48 * crouch
            body["leg." + side].rotation_euler.x = a * pi / 180
        targets = {
            j: base
            @ Vector(
                (
                    j * (0.448 if kid else 0.585),
                    -0.112 + (0.207 * j * sin(step) if walk else 0.009 * breath),
                    0.635 if kid else 1.176,
                )
            )
            for j in (-1, 1)
        }
        if f == "tidy" or f == "slip":
            k = -1 if girl else 1
            p = Vector(
                (px + k * (0.267 + 0.143 * sin(2 * t)), -0.682, 1.828 + 0.11 * breath)
            )
            targets[k] = p
            slip = sin(pi * ease((u - 0.23) / 0.59)) if f == "slip" else 0
            props.place(
                "brush",
                Matrix.Translation(p + Vector((0, -0.107, -0.18 * slip)))
                @ rot(25 * cos(t * 3) + 71 * slip, "Y"),
            )
        if f == "lift":
            up = ease((u - 0.09) / 0.52)
            bag = Vector((0.661, -0.34, 0.411 + 0.433 * up))
            targets[1] = bag + Vector((0, -0.176, 0.73))
            props.place("bag", Matrix.Translation(bag) @ rot(-13 * up, "Y"))
            fall = ease((u - 0.59) / 0.408)
            key(
                bag + Vector((-0.394 - 0.219 * fall, -0.406, 0.248 - 1.022 * fall)),
                12 + 201 * fall,
            )
        if f == "palm":
            targets[1] = Vector((0.244, -0.566, 1.875))
            key(targets[1] + Vector((0, -0.126, 0.063)))
        if f == "pin":
            targets[-1] = targets[-1].lerp(
                h @ Vector((-0.541, -0.713, 0.029)), ease(u / 0.64)
            )
        if f in ("crying", "lostgirl", "crouch") and girl:
            for j in (-1, 1):
                targets[j] = h @ Vector(
                    (j * 0.324, -0.642, -0.471 + 0.024 * sin(t * 7))
                )
        if f in ("search", "gift", "guide"):
            p = Vector((0.218, -0.319, 0.85))
            rise = ease(u / 0.53) if f == "gift" else 0 if f == "search" else 1
            targets[1] = p.lerp(Vector((0.456, -0.539, 1.21)), rise)
            if f == "search":
                targets[1].z += 0.052 * sin(12 * t)
            if rise > 0.17:
                key(targets[1] + Vector((0, -0.11, 0.021)))
        if f in ("walk6", "trip", "catch", "river"):
            j = 1 if girl else -1
            targets[j if f == "river" else -j] = Vector(
                (j * 0.061, -0.275, 0.841 + 0.043 * sin(4 * t))
            )
            if f == "catch":
                targets[-j].z += 0.27 * (1 - r)
                targets[-j].x -= 0.11 * (1 - r)
        if girl and f in (
            "name",
            "goodbye",
            "firstsmile",
            "pretty6",
            "walk6",
            "trip",
            "catch",
            "reflection",
        ):
            targets[1] = base @ Vector((0.167, -0.342, 1.035))
            key(targets[1] + Vector((0, -0.111, 0)))
            if f == "goodbye":
                targets[-1] = Vector(
                    (-0.83 + 0.092 * sin(t * 11), -0.25, 1.715 + 0.06 * cos(t * 11))
                )
        if f in ("red", "forget"):
            for j in (-1, 1):
                targets[j] = Vector((j * 0.557, -0.59, 1.965 + 0.154 * j * sin(12 * t)))
        if f == "study":
            targets[-1] = Vector((-0.37, -0.669, 1.553))
        if f == "balance":
            fall = ease((u - 0.635) / 0.31)
            props.place(
                "book",
                pos(
                    px + 1.38 * (1 - (1 - fall) ** 2),
                    -0.073 - 0.54 * fall,
                    3.531 + bob - 3.131 * fall * fall + 0.155 * sin(pi * fall),
                )
                @ rot(tilt + 156 * fall, "Y"),
            )
        # During his realization she lets him examine the star again.
        if f == "forme":
            p = Vector(
                (
                    0.346 - 0.583 * ease((u - 0.14) / 0.78),
                    -0.548,
                    1.747 + 0.051 * sin(2.16 * t),
                )
            )
            if girl:
                targets[-1] = p + Vector(
                    (0.105 + 0.36 * ease((u - 0.65) / 0.35), 0.053, -0.055)
                )
            else:
                targets[1] = p + Vector(
                    (-0.103 - 0.361 * (1 - ease(u / 0.42)), 0.054, -0.057)
                )
                key(p + Vector((0, -0.067, 0)))
        if not girl and f in ("easier", "blue6", "together"):
            targets[1] = base @ Vector((0.37, -0.491, 1.519))
            key(targets[1] + Vector((0, -0.123, 0.033)))
        if girl and f in (
            "nod",
            "always",
            "entrance6",
            "heart6",
            "wish",
            "clumsy",
            "wide6",
            "treasure",
            "reason",
            "numbers",
        ):
            high = (
                ease((u - 0.02) / 0.293)
                if f == "treasure"
                else 1
                if f in ("reason", "numbers", "heart6")
                else 0
            )
            p = base @ Vector((0, -0.484, 1.492 + 0.373 * high))
            for j in (-1, 1):
                targets[j] = p + Vector((j * 0.113, 0.074, -0.051))
            key(p + Vector((0, -0.072, 0)))
        arms(props, who, base, targets)


def backdrop(s, size, t, u, track):
    f = s.fx
    w, x, z = track["width"], track["x"], track["z"]
    back = background(s, size, t, u)
    r = ease(u)
    if f in (
        "walk6",
        "lostgirl",
        "run6",
        "floor",
        "pickup",
        "river",
        "together",
        "numbers",
        "balance",
    ):
        from PIL import ImageDraw

        pen = ImageDraw.Draw(back, "RGBA")
        for _, _, _, px in SHOTS[f][3] or [(None, None, None, 0)]:
            if f == "balance":
                px = -0.91 + 1.82 * r
            if f == "run6":
                px = -0.74 + 1.48 * r
            small = f in ("floor", "pickup")
            sx, sy = (
                0.5 + (px - x) / w,
                0.5 + (z + (0.084 if small else 0)) / w * 16 / 9,
            )
            sx *= size[0]
            sy *= size[1]
            for i in range(9):
                a = size[0] * (0.026 if small else 0.067) * (10 - i) / w
                pen.ellipse(
                    (sx - a, sy - 0.17 * a, sx + a, sy + 0.17 * a), (36, 22, 53, 12)
                )
    return back
