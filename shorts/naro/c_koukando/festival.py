"""第5章。委員会室、体育館、夕方の廊下を同一の正投影スケールで撮る。"""

from dataclasses import replace
from math import cos, pi, sin, tan
from math import radians as rad

import bpy
import sets
from chars import box, linear, link, puff
from make_sheet import camera, lamp, setup
from mathutils import Vector
from PIL import Image, ImageFilter

from committee import TEACHER as T
from committee import brush, committee_room, festival, lighting, print_plane, table
from festival_faces import KUJO as K
from festival_faces import express
from madoka import M, corridor, handset, reach, walk, wave
from parts import BOY, GIRL, ease
from parts.p05 import GYM, HALL, SHOW, SUN, WING, A, D
from school import B, Y, costume

X = "mate1"
F = "mate0"
G = "mate3"
NAMES = {
    M: GIRL,
    Y: BOY,
    B: D,
    K: "九条",
    T: "先生",
    X: "男子A",
    F: "女子A",
    G: "女子B",
}


# 画幅（始・終）、高さ、配役（役、x、向き、表情）、俯角、カメラの横位置。
def solo(key, mood, yaw, w=3.75, v=3.04, z=None, x=None):
    if z is None:
        z = {K: 2.91, T: 3.03, M: 2.63}.get(key, 2.65)
    if x is None:
        x = 0.16 if yaw > 0 else -0.16 if yaw < 0 else 0
    return w, v, z, [(key, 0, yaw, mood)], 0, x


def group(w, v, z, *cast, pitch=0, x=0):
    return w, v, z, cast, pitch, x


KM = [(K, -1.37, 26, "idol"), (M, 1.37, -24, "wonder")]
YM = [(Y, -1.12, 26, "neutral"), (M, 1.12, -23, "soft")]
SHOTS = {
    "paint5": group(7.65, 6.4, 2.05, *YM, pitch=6),
    "blue": solo(M, "soft", -13, 3.45, 2.58),
    "quiet": solo(Y, "smile", 18),
    "slide": solo(K, "idol", 5, 8, 6, 2.25, 0),
    "idol": solo(K, "idol", 11, 5.7, 4.4, 2.85),
    "greet": solo(K, "idol", 16, 4.2, 3.42),
    "senior": solo(K, "idol", -10, 3.25, 2.86),
    "popular": group(
        7.5, 6.8, 2.52, (Y, -2, 18, "neutral"), (M, 0, -10, "soft"), (K, 2, -23, "idol")
    ),
    "invite": group(5.6, 4.85, 2.64, *KM),
    "pretty": solo(K, "idol", 21, 3.45, 2.86),
    "job": solo(M, "wonder", -18),
    "leaveit": group(5.7, 5, 2.6, (K, -1, 13, "idol"), (Y, 1, -18, "surprised")),
    "who": solo(K, "idol", 24, 3.73, 3.08),
    "minus50": solo(K, "idol", 0, 5.6, 4.8, 3.14),
    "minusword": solo(Y, "surprised", 0, 3.35, 2.46),
    "below": solo(K, "idol", 12, 6.4, 5.38, 3.06),
    "ten": group(7.1, 6.5, 2.85, (K, -1.23, 23, "idol"), (Y, 1.23, -24, "surprised")),
    "why": solo(Y, "doubt", -16, 4.45, 3.46),
    "upgrade": solo(Y, "surprised", -8, 5.4, 4.6, 2.33),
    "ability": solo(Y, "neutral", 12, 4.6, 3.94, 2.44),
    "three": group(7.5, 6.86, 2.75, *KM),
    "only": group(6.45, 5.85, 2.84, *KM),
    "compare": group(6.72, 7.12, 2.75, *KM),
    "lie": solo(Y, "firm", 17, 3.34, 2.48),
    "leaves": group(7, 7.6, 2.1, (K, -0.76, -150, "idol"), (M, 1.34, -22, "worried")),
    "sigh": solo(M, "down", -16, 4.7, 3.8),
    "okay": group(5.75, 5.18, 2.47, (Y, -1, 22, "doubt"), (M, 1, -26, "worried")),
    "used": solo(M, "forced", -11, 3.7, 2.69),
    "hall": group(9, 7.15, 2.31, *YM),
    "how": solo(M, "worried", -16, 4.5, 3.18),
    "somehow": solo(Y, "shy", 18, 4.25, 3.7),
    "because": solo(Y, "smile", 12, 3.62, 2.9),
    "widen": solo(M, "wide", -6, 3, 2.49),
    "noticed": solo(M, "touched", -14, 3.8, 3),
    "tears": solo(M, "tears", -7, 2.98, 2.43),
    "thanks": solo(M, "tears", -10, 3.36, 2.88),
    "constant": solo(M, "tears", -4, 5.65, 4.85, 2.98, 0),
    "mystery": solo(Y, "shy", 11, 3.48, 3.07),
    "larger": solo(M, "tears", -6, 5.1, 4.61, 2.96, 0),
}
PAINT = {r[0] for r in A}


def snapshot(s, dest):
    """証拠を差し出すカットは単独でも撮影可能。次のアップと同じポーズを先に撮る。"""
    photo = replace(s, fx="photo", captions=(), blinks=())
    scene, cam, actors, bg = stage(photo, dest, (480, 270))
    track = perform(photo, actors, cam, 0, 0, None)
    scene.render.filepath = str(dest / "snapshot.png")
    bpy.ops.render.render(write_still=True)
    x, y, w = track["crop"]
    im = bg.resize((480, 270), box=(x, y, x + w, y + 9 * w / 16))
    with Image.open(scene.render.filepath) as fg:
        im.paste(fg, mask=fg.getchannel("A"))
    return im.crop((172, 0, 318, 270))


def stage(s, dest, size):
    f = s.fx
    w, v, z, cast, pitch, x = SHOTS[f]
    if f == "proof":
        thumb = snapshot(s, dest)
    scene = setup("CYCLES", True)
    scene.cycles.samples = 2
    preview = size[0] < 960
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "FAST" if preview else "BALANCED"
    scene.view_settings.exposure = -0.53
    world = scene.world.node_tree.nodes["Background"]
    tint = {SHOW: "adacec", WING: "9584b9", GYM: "d9ebff"}.get(s.place, "ffd1be")
    world.inputs[0].default_value = (*linear(tint), 1)
    span = max(w, v) * 1.06
    distance = 44 if f in ("assembly", "turnall") else 16
    cam = camera((x, -distance, z + distance * tan(rad(pitch))), (x, 0, z), span)
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    if s.place == SUN or f == "photo":
        committee_room(s)
    elif s.place == HALL:
        corridor()
        lamp((-2, 2.4, 3.1), 920, 3, "ff9a40")
        lamp((1, -4, 5), 420, 5, "ffe0cc")
    else:
        from festival_sets import gym

        gym(s)
        if f in ("assembly", "turnall", "gaze", "plunge", "soar"):
            for who, px, *_ in cast:
                if who != K:
                    puff(
                        None,
                        "足元",
                        "79412f",
                        (px, floor_y(f, who, px), 0.013),
                        (1.1, 1.29, 0.016),
                    )
    scene.render.filepath = str(dest / "bg.png")
    bpy.ops.render.render(write_still=True)
    bg = Image.new("RGB", (960, 540), "#ffe1b8")
    with Image.open(scene.render.filepath) as pic:
        bg.paste(pic, mask=pic.getchannel("A"))
    for ob in scene.objects:
        if ob.type != "CAMERA":
            ob.hide_render = True
    blur = min(5, 13 / span)
    if s.place in (SUN, HALL) or f == "photo":
        lighting(s, blur)
        if s.place == HALL:
            lamp((1.4, 2.3, 3.45), 800, 2, "ffb766")
            blur = 12 if f != "hall" else 1.3
    else:
        lamp((-3, -4, 5), 407, 5, "fff2ee")
        lamp((3, -4, 4), 263, 4, "ffe5c8" if s.place == GYM else "bdceff")
        lamp((-2, 2, 5), 910, 3, "ffe5b9" if s.place != WING else "b9a9ff")
        lamp((4, 2, 4), 492, 3, "ffe9d7")
        if f == "turnall":
            lamp((-1, -7, 4.1), 212, 3, "fff3e7", (0, -4.2, 2.34))
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 1 if preview else 2
    scene.render.use_persistent_data = True
    actors = {key: costume(key) for key, *_ in cast}
    if T in actors:
        actors[T]["roll"].scale = (0, 0, 0)
    if f == "paint5":
        table(None, 0, -1.14, False)
        board = link("看板", None, (0, -1.15, 1.45))
        box(board, "木枠", "d79555", (0, 0, 0), (4.17, 1.325, 0.052))
        print_plane(board, festival(sign=True), (0, 0, 0.031), 4.1).rotation_euler.x = (
            -pi / 2
        )
        for key in [Y, M]:
            actors[key]["brush"] = brush(actors[key], (0, 0, 0))
    if f == "slide":
        for side in [-1, 1]:
            panel = link("引き戸", None, (0, 1.1, 0))
            actors[side] = panel
            box(panel, "板", "bb8056", (0, 0, 2.44), (5, 0.12, 5))
            box(
                panel,
                "窓",
                sets._daylight("ffd99a", 1.5),
                (0, -0.073, 3.26),
                (4.48, 0.04, 2),
            )
            box(panel, "取手", "463750", (-side * 2.31, -0.12, 1.87), (0.13, 0.1, 0.57))
        box(None, "光", sets._daylight("fff5d0", 3), (0, 3.73, 2.5), (6, 0.1, 5))
    if f in ("upgrade", "ability", "proof"):
        handset(actors[Y])
        if f == "proof":
            print_plane(
                actors[Y]["phone"], thumb, (0, 0.042, 0), 0.323
            ).rotation_euler.z = pi
    if f not in PAINT and s.place != HALL:
        from festival_sets import props

        props(f, actors)
    return scene, cam, actors, bg.filter(ImageFilter.GaussianBlur(blur))


def lift_phone(a, k, t, show=False):
    phone = a["phone"]
    x = 0.48 + 0.13 * (1 - k) + 0.028 * sin(52 * t) * (1 - k)
    y = -0.57 - 0.22 * k
    z = 1.26 + (0.65 if show else 0.535) * k
    phone.location = (x, y, z)
    phone.rotation_euler.x = rad(-7 if show else -23)
    reach(a, "L", (x + 0.165, y - 0.027, z - 0.12))


def evening(a, key, s, t, u, mood):
    f = s.fx
    h = a["head"]
    if f == "paint5":
        sg = 1 if key == Y else -1
        x = 0.25 * sg + 0.21 * sin(t * 4)
        tip = (x, -0.96, 1.5)
        a["brush"].location = tip
        a["brush"].rotation_euler.x = rad(-29)
        reach(a, "L" if sg > 0 else "R", (x, -0.808, 1.79))
        h.rotation_euler.x += rad(-3 if key == Y else 8)
    if f == "slide":
        a.location.y = 2.26 * (1 - ease((t - 0.36) / 1.7))
        walk(a, t, 7, 1 - ease((u - 0.71) / 0.24))
    if key == K:
        if f == "greet":
            wave(a, t, ease(t / 0.54) * (1 - ease((u - 0.62) / 0.32)))
        if f in ("invite", "leaveit", "pretty"):
            reach(a, "L", (0.99, -0.49, 1.96 + 0.16 * sin(3 * t)))
        if f == "who":
            h.rotation_euler.z -= rad(25 * ease((u - 0.21) / 0.35))
        if f == "leaves":
            a.location.x -= 2.8 * u
            walk(a, t, 8)
    if key == Y:
        if f in ("upgrade", "ability"):
            k = ease(t / 0.63) if f == "upgrade" else 1
            lift_phone(a, k, t)
            h.rotation_euler.x += rad(3 * k)
        if f == "minusword":
            h.rotation_euler.x -= rad(7 * sin(pi * ease(t / 0.49)))
        if f in ("somehow", "mystery"):
            h.rotation_euler.x += rad(7 * sin(pi * u))
    if key == M:
        if f == "sigh":
            h.rotation_euler.x += rad(6 * ease(t / 0.85))
        if f == "used" and u < 0.19:
            mood = "worried"
        if f == "widen" and u > 0.54:
            mood = "touched"
        if f == "noticed":
            h.rotation_euler.y -= rad(6 * u)
        if f == "thanks":
            h.rotation_euler.x += rad(5 * sin(pi * u))
    return mood


def perform(s, actors, cam, t, u, animate):
    f = s.fx
    w, v, z, cast, pitch, x = SHOTS[f]
    if f == "photo":
        t = 0  # 写真の中では人形を動かさず、カメラだけ寄る。
    width = w + (v - w) * ease(u)
    cam.data.ortho_scale = width
    crop = 960 * width / (max(w, v) * 1.06)
    result = {
        "crop": [(960 - crop) / 2, (960 - crop) * 9 / 32, crop],
        "width": width,
        "marks": {},
    }

    def project(pos):
        px, py, pz = pos
        return [
            0.5 + (px - x) / width,
            0.5
            - ((pz - z) * cos(rad(pitch)) + py * sin(rad(pitch))) / (width * 9 / 16),
        ]

    if f == "slide":
        for side in [-1, 1]:
            actors[side].location.x = side * (2.5 + 1.62 * ease(t / 0.83))
    for i, (key, px, yaw, mood) in enumerate(cast):
        a = actors[key]
        phase = t + 0.42 * i
        a.location = (px, 0, 0.012 * sin(phase * 2.6))
        a.rotation_euler = (0, 0, rad(yaw))
        h = a["head"]
        h.rotation_euler = tuple(
            map(
                rad,
                (1.6 * sin(phase * 3), 1.68 * cos(phase * 2), 2.8 * sin(phase * 1.7)),
            )
        )
        if key == M:
            for j in range(-3, 4):
                a[f"flow{j}"].rotation_euler.y = rad(2.6 * sin(3 * t + j * 0.36))
            for j in (-1, 1):
                a[f"side{j}"].rotation_euler.y = rad(1.8 * sin(3 * t + j))
        if f in PAINT or s.place == HALL:
            mood = evening(a, key, s, t, u, mood)
        else:
            mood = action(actors, key, f, mood, t, u, i)
        paint = "both" if f == "photo" else "dot" if f in PAINT else ""
        express(a, key, mood, NAMES.get(key, key), s, t, 0.13 * i, paint)

        def on_face(x, y, z, h=h, a=a):
            local = h.location + h.rotation_euler.to_matrix() @ Vector((x, y, z))
            return project(
                a.location + a.rotation_euler.to_matrix() @ (local * a.scale.x)
            )

        result["marks"][NAMES.get(key, key)] = {
            "top": project(a.location + Vector((0, 0, 4.02 * a.scale.z))),
            "eye": on_face(0.26, -0.55, 0.24),
            "mouth": on_face(0.066, -0.44, 0.151),
            "face": on_face(0, -0.48, 0.37),
        }
    return result


# 客席の正面を撮るカットは横一列、舞台側からの引きは扇形に並べる。
AUDIENCE = [
    (f"mate{i}", (i - 4) * 1.78, 168 if i < 4 else -168, "neutral") for i in range(9)
]
CROWD = [
    (
        k,
        (j - 5) * 1.78,
        0 if k == Y else 22 if j < 5 else -22,
        "firm" if k == Y else "surprised",
    )
    for j, k in enumerate(
        ("mate6", "mate5", "mate8", F, X, Y, G, "mate4", "mate2", "mate7", B)
    )
]


def arrows(key):
    return group(
        11.7,
        11.32,
        2.85,
        (F, -4.52, 23, "neutral"),
        (X, -2.87, 20, "neutral"),
        (key, 0, 0, "worried" if key == M else "surprised"),
        (G, 2.87, -20, "neutral"),
        ("mate2", 4.52, -23, "neutral"),
        pitch=4,
    )


SHOTS.update(
    {
        "sketch": solo(M, "soft", -14, 5.48, 4.54, 2.11),
        "pages": group(2.54, 2.16, 1.67, pitch=76),
        "whats": solo(Y, "neutral", 22, 4.33, 3.62),
        "plan": solo(M, "soft", -21, 4.74, 4.22, 2.37),
        "stars": solo(M, "soft", -6, 4.1, 3.51),
        "dream": solo(M, "wonder", -10, 3.38, 2.83),
        "good": solo(Y, "smile", 17, 4.1, 3.15),
        "hug": solo(M, "beam", -7, 5.05, 4.46, 2.26),
        "assembly": group(
            21.8,
            19.7,
            4.18,
            (K, 0, 0, "idol"),
            *AUDIENCE,
            (B, 8.84, -155, "neutral"),
            pitch=9,
        ),
        "claim": solo(K, "idol", 15, 5.84, 4.32, 2.65),
        "stolen": solo(K, "idol", -11, 4.38, 3.12),
        "wow": solo(X, "surprised", 18, 4.3, 3.37, 2.48),
        "admire": group(5.1, 4.68, 2.35, (F, -0.93, 16, "smile"), (G, 1, -13, "smile")),
        "stiff": solo(M, "stiff", -7, 5.62, 4.17, 2.27),
        "mine": solo(M, "stiff", 4, 3.33, 2.75),
        "written": group(2.24, 2.72, 1.65, pitch=79),
        "beside": solo(Y, "surprised", 17, 4.58, 3.22),
        "curtain": group(
            6.55, 5.48, 2.46, (K, -1.14, 23, "idol"), (M, 1.07, -21, "stiff")
        ),
        "whisper": solo(K, "cold", 23, 3.77, 2.97),
        "understand": solo(K, "cold", 8, 3, 2.5),
        "mask": solo(M, "forced", -12, 4.7, 3.57, 2.52),
        "smiling": group(
            5.95, 5.21, 2.6, (K, -1.2, 147, "idol"), (M, 0.95, -19, "forced")
        ),
        "schoolface": solo(M, "forced", -21, 3.82, 3.22),
        "know": solo(Y, "doubt", 21, 3.77, 2.85),
        "forced": solo(M, "forced", -6, 3.03, 2.32),
        "grip": solo(M, "down", 0, 1.88, 1.44, 1.61, 0),
        "broken": group(7.5, 5.94, 0.59, pitch=17),
        "accuse": solo(T, "angry", 14, 5.85, 4.3),
        "price": group(4.84, 3.92, 0.687, pitch=9, x=0.9),
        "handup": solo(K, "idol", -11, 6.88, 5.24, 2.68),
        "blame": solo(K, "idol", 16, 4.57, 3.39),
        "gaze": group(
            11.7,
            10.67,
            2.34,
            (F, -3.91, 0, "neutral"),
            (X, -2, 0, "neutral"),
            (M, 0, 0, "stiff"),
            (G, 2, 0, "neutral"),
            ("mate2", 3.91, 0, "neutral"),
            pitch=6,
        ),
        "pale": solo(M, "pale", 7, 3.68, 2.64),
        "really": solo(X, "surprised", 23, 3.86, 3.11, 2.58),
        "no": solo(G, "surprised", -17, 4.16, 3.1, 2.54),
        "plunge": arrows(M),
        "innocent": solo(M, "down", -7, 4.13, 3.09),
        "bond": group(
            7.05, 6.41, 2.75, (Y, -1.43, 25, "doubt"), (M, 1.36, -19, "down")
        ),
        "invisible": solo(Y, "doubt", 8, 4.5, 3.3),
        "risk": group(
            6.34,
            5.55,
            2.48,
            (X, -1.94, 142, "neutral"),
            (Y, 0, 4, "doubt"),
            (G, 1.94, -151, "neutral"),
        ),
        "clench": solo(Y, "firm", 0, 1.74, 1.2, 1.46, 0.545),
        "resolve": solo(Y, "firm", 9, 3.8, 2.67),
        "shout": solo(Y, "cry", 0, 3.53, 2.46, 2.62),
        "turnall": group(21.48, 20.85, 3.23, *CROWD, pitch=6),
        "um": solo(T, "surprised", -17, 4.45, 3.66),
        "name": solo(Y, "firm", 17, 4.65, 3.74),
        "alibi": group(5.7, 4.78, 2.53, (Y, -0.98, 19, "firm"), (M, 1.07, -22, "wide")),
        "logbook": solo(Y, "firm", 12, 3.41, 2.94),
        "time": group(3.75, 3.21, 1.65, pitch=83),
        "deny": solo(K, "freeze", -17, 4.44, 3.02),
        "truth": group(
            5.29, 4.65, 2.74, (K, -1.35, 146, "idol"), (Y, 0.86, -18, "firm")
        ),
        "proof": solo(Y, "firm", -6, 5.14, 4.57, 2.32),
        "photo": solo(M, "beam", -3, 4.64, 4.38, 2.39, 0),
        "panic5": solo(M, "panic", 14, 4.24, 3.09),
        "laugh": group(
            6.9,
            6,
            2.29,
            (X, -1.83, 22, "smile"),
            (F, 0, -7, "smile"),
            (G, 1.83, -18, "smile"),
        ),
        "call": solo(T, "neutral", 11, 3.92, 3.29),
        "lastnight": group(
            6.32, 5.7, 2.66, (T, -1.22, 24, "neutral"), (K, 1.25, -19, "idol")
        ),
        "alone": solo(T, "angry", 16, 4.17, 3.44),
        "crack": solo(K, "freeze", -7, 3.6, 2.67),
        "tsk": solo(K, "stung", -14, 3.47, 3.13),
        "lost": solo(K, "stung", -13, 5.41, 6.63, 3.08, 0),
        "eighty": solo(K, "stung", 161, 8.26, 8.68, 2.45, 0.3),
        "unafraid": solo(Y, "smile", 14, 4.52, 3.36),
        "soar": arrows(Y),
        "dash": solo(B, "smile", 13, 7.91, 5.46, 2.71, 0),
        "bread5": group(
            6.86, 5.77, 2.64, (B, -1.12, 26, "smile"), (Y, 1.12, -17, "shy")
        ),
        "askname": solo(T, "neutral", 13, 6.49, 5.58, 3.07),
        "first": solo(Y, "surprised", -16, 4.2, 3.46),
    }
)


def hold(a, f, t, u):
    book = a["book"]
    k = ease((u - 0.28) / 0.38) if f in ("grip", "hug") else 0
    x = -0.22 if f == "photo" else 0
    y = -0.72 + 0.24 * k if f == "hug" else -0.59
    z = 1.614 + 0.064 * k + 0.012 * sin(3 * t)
    book.location = (x, y, z)
    for side, sg in [("L", 1), ("R", -1)]:
        if f == "photo" and side == "L":
            reach(a, side, (0.794, -0.67, 2.19))
            continue
        if f == "grip":
            hand = a["palm" + side]
            hand.location.z = -0.105 + 0.09 * sg + 0.032 * k
            hand.location.x = sg * (0.468 - 0.023 * k)
            for j in range(3):
                finger = a[f"curl{side}{j}"]
                finger.location.x = -sg * (0.059 + 0.027 * k)
                finger.rotation_euler.y = rad((j - 1) * sg * 14 * (1 - k))
            reach(a, side, (sg * 0.62, y - 0.121, z + hand.location.z))
            continue
        reach(
            a,
            side,
            (
                x + sg * 0.4,
                y - 0.107,
                z - 0.105 + 0.09 * sg + 0.036 * k,
            ),
        )


def floor_y(f, key, x):
    if f == "assembly":
        return -4.35 + 0.012 * x * x
    if f == "turnall":
        return -4.2 if key == Y else 2.18 - 0.041 * x * x
    return 0


def action(actors, key, f, mood, t, u, i):
    a = actors[key]
    h = a["head"]
    if key == M and a.get("book"):
        hold(a, f, t, u)
    if f == "assembly":
        if key == K:
            a.location = (0, 3.89, 1.2)
            wave(a, t, 0.91)
        else:
            a.location.y = floor_y(f, key, a.location.x)
    elif f == "turnall":
        a.location.y = floor_y(f, key, a.location.x)
    if key == K:
        if f in ("claim", "stolen"):
            for sign, side in [(-1, "R"), (1, "L")]:
                reach(a, side, (sign * 1.14, -0.386, 1.83 + 0.36 * ease(t / 0.74)))
        if f == "curtain":
            a.location.x -= 1.19 * (1 - ease(u))
            walk(a, t, 6, 1 - u)
        if f in ("whisper", "understand"):
            h.rotation_euler.x += rad(4 + 3 * u)
        if f == "handup":
            wave(a, t, ease(t / 0.67))
        if f == "blame":
            reach(a, "L", (0.98, -0.52, 1.98))
        if f == "crack" and t < 0.54:
            mood = "idol"
        if f == "lost":
            h.rotation_euler.x += rad(6 * ease(u))
            a.rotation_euler.z += rad(174 * ease((u - 0.5) / 0.22))
        if f == "eighty":
            a.location.x += 2.83 * u
            walk(a, t, 8)
    if key == M:
        if f == "sketch":
            h.rotation_euler.x += rad(7)
        if f == "stars":
            h.rotation_euler.x -= rad(8 * ease(u))
        if f == "hug" and u < 0.24:
            mood = "wide"
        if f == "mask":
            mood = "worried" if u < 0.32 else "half" if u < 0.59 else "forced"
            h.rotation_euler.x += rad(6 * sin(u * pi))
        if f in ("innocent", "bond", "plunge"):
            h.rotation_euler.x += rad(7 * ease(t / 0.82))
        if f == "panic5":
            h.rotation_euler.z += rad(11 * sin(12 * t) * (1 - u))
            for side, sg in [("L", 1), ("R", -1)]:
                reach(a, side, (0.55 * sg, -0.69, 2.12 + 0.09 * sin(18 * t + sg)))
    if key == Y:
        if f == "turnall":
            h.rotation_euler.x -= rad(11)
            reach(a, "L", (0.287, -0.65, 1.96 - 0.18 * u))
        if f == "clench":
            k = ease((t - 0.31) / 0.71)
            reach(a, "L", (0.591 - 0.077 * k, -0.316 - 0.26 * k, 1.24 + 0.275 * k))
            for j in range(4):
                tip = actors["finger" + str(j)]
                tip.location.z = -0.838 - 0.061 * j + 0.047 * k
                tip.rotation_euler.y = rad(55 * (1 - k))
        if f in ("resolve", "shout", "name", "truth"):
            h.rotation_euler.x -= rad(5 * ease(t / 0.56))
            reach(a, "L", (0.287, -0.65, 1.773 + 0.196 * ease(t / 0.61)))
            if f == "resolve" and u < 0.37:
                mood = "doubt"
        if f == "proof":
            lift_phone(a, ease(t / 0.64), t, True)
            a["phone"].rotation_euler.z = rad(180)
        if f == "first" and u > 0.62:
            mood = "shy"
    if f == "laugh":
        mood = "m_beam_open" if sin(t * 10 + i * 3) > 0.03 else "m_beam"
        h.rotation_euler.x += rad(3.6 * sin(t * 12 + i))
    if f in ("wow", "admire", "laugh"):
        a.location.z += 0.072 * abs(sin(t * 6 + i))
        for sg, side in [(-1, "R"), (1, "L")]:
            reach(
                a,
                side,
                (
                    sg * (0.21 + 0.106 * sin(14 * t + i)),
                    -0.71,
                    1.9 + 0.056 * sin(6 * t),
                ),
            )
    if f == "gaze" and key != M:
        a.rotation_euler.z = rad((33 if i < 2 else -33) * ease((t - 0.058 * i) / 0.55))
    if f == "turnall" and key != Y:
        side = 1 if i < 5 else -1
        k = ease((t - 0.027 * abs(i - 5)) / 0.335)
        a.rotation_euler.z = rad(side * (155 - 121 * k))
        h.rotation_euler.z += rad(9 * side * k)
        a.location.z += 0.116 * sin(pi * k)
    if f == "dash":
        k = ease(t / 1.34)
        a.location.x = -2.45 * (1 - k)
        walk(a, t, 13, 1 - k)
        wave(a, t, k)
    if f == "askname" and u > 0.43:
        mood = "smile"
    return mood
