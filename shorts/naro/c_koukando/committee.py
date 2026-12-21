"""第4章。背景と役者を同一の正投影カメラで撮る。座標は右、奥、上。"""

from math import cos, pi, sin, tan
from math import radians as rad

import bpy
import numpy as np
import sets
from chars import add_beauty_lights, box, linear, link, material, mesh, puff, set_face
from make_sheet import camera, lamp, setup
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from committee_faces import cheeks, express
from madoka import M, handset, one, phone_pose, reach, walk, wave
from parts import BOY, FONT, NIGHT, ease
from parts.p04 import CLOUD, LATE, MORNING, C, D, T
from school import B, Y, costume, speak

TEACHER = "teacher"
BOYS = [
    ("mate1", -3.65, 0, 21, 12),
    ("mate2", -1.83, 0, 11, 8),
    ("mate4", 0, 0, -7, 10),
    (B, 1.83, 0, -16, 25),
    (M, 3.65, 0, -19, 100),
]
# 開始幅、終了幅、画面中心 x,z、俯角、立ち位置（第3章と同じ単位）。
SHOTS = {
    "lottery": (9.3, 8.65, 1.48, 2.82, 0, one(TEACHER, 7, 15)),
    "box": (3.75, 3.25, 0.1, 2.07, 16, one(TEACHER, -9)),
    "change": (6.2, 5.65, 0, 2.62, 2, [(Y, -1, 0, 22, None), (B, 1, 0, -17, 25)]),
    "sure": (3.7, 3, 0.2, 2.71, 0, one(Y, 14)),
    "draw": (3.72, 3.33, -0.08, 2.24, 13, one(TEACHER, 0)),
    "read": (4.5, 3.86, -0.1, 2.81, 1, one(TEACHER, -10)),
    "point": (5.1, 4.4, -0.1, 2.84, 3, one(TEACHER, -5)),
    "chosen": (3.4, 2.62, 0.06, 2.72, 0, one(Y, 7)),
    "second": (6, 5.55, 0, 3.16, 1, one(TEACHER, 10, 15)),
    "silence": (10.85, 10.85, 0, 2.31, 3, BOYS),
    "uproar": (3.3, 2.73, 0.15, 2.66, 0, one("mate1", 18)),
    "cascade": (10.85, 10.33, 0, 2.31, 3, BOYS),
    "minus": (4.95, 4.66, 0, 2.78, 0, one("mate1", 14, 3)),
    "zeroes": (
        5.24,
        4.75,
        0,
        2.78,
        0,
        [("mate2", -1, 0, 17, 0), ("mate4", 1, 0, -14, 2)],
    ),
    "betrayed": (5.18, 4.73, -0.22, 2.85, 0, one(B, -24, 25)),
    "protest": (3.65, 3.14, 0.24, 2.68, 1, one(Y, 23)),
    "wave": (6.68, 4.72, 0.22, 3.02, 0, one(M, -12, 100)),
}


def print_plane(parent, art, pos, width):
    """文字はローカルフォントで印刷し、小道具の座標系に固定。"""
    tex = bpy.data.images.new("print", *art.size)
    tex.pixels.foreach_set(
        (np.asarray(art.convert("RGBA"), dtype=np.float32)[::-1] / 255).ravel()
    )
    mat = material("fffaf0").copy()
    nodes = mat.node_tree.nodes
    node = nodes.new("ShaderNodeTexImage")
    node.image = tex
    bs = nodes["Principled BSDF"]
    for name in ["Base Color", "Emission Color"]:
        mat.node_tree.links.new(node.outputs[0], bs.inputs[name])
    bs.inputs["Emission Strength"].default_value = 0.26
    w = width / 2
    h = w * art.height / art.width
    obj = mesh(
        "印刷",
        parent,
        pos,
        mat,
        [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)],
        [(0, 1, 2, 3)],
    )
    uv = obj.data.uv_layers.new()
    for i, xy in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = xy
    return obj


def text(d, x, y, words, size, color):
    d.text(
        (x, y), words, font=ImageFont.truetype(str(FONT), size), fill=color, anchor="mm"
    )


def classroom(cast):
    room = sets.build_classroom()
    if cast[0][0] == TEACHER:
        room.location.x = -4
        art = Image.new("RGB", (900, 460), "#315856")
        d = ImageDraw.Draw(art)
        for j, word in enumerate(["文化祭", "実行委員", "くじ引き"]):
            text(d, 540, 77 + j * 146, word, 123, ("#ffe399", "white", "#fbc8c4")[j])
        print_plane(room, art, (6.16, 5.60, 3.2), 4.6)
    lamp((-4, 1.6, 6.5), 930, 3.5, "ffdfb2")
    lamp((3, -4, 5), 485, 5, "ffefef")


def lottery(a):
    a["roll"].scale = (0, 0, 0)
    carton = link("くじ", a, (0.15, -0.71, 1.6))
    for i in (-1, 1):
        box(carton, "side", "db5144", (i * 0.345, 0, 0), (0.04, 0.62, 0.59))
        box(carton, "front", "eb6553", (0, i * 0.294, 0), (0.7, 0.04, 0.59))
        box(carton, "stripe", "ffc35a", (0, -0.318, 0.218 * i), (0.69, 0.01, 0.041))
    box(carton, "底", "693137", (0, 0, -0.14), (0.67, 0.59, 0.04))
    for i in range(5):
        box(
            carton,
            "くじ",
            "fff7d7",
            (-0.22 + i * 0.11, 0.12 * sin(i * 7), 0.09),
            (0.115, 0.05, 0.28),
            0.003,
            i * 9 - 20,
        )
    art = Image.new("RGB", (360, 140), "#ffe6a9")
    text(ImageDraw.Draw(art), 180, 65, "くじ", 113, "#96314b")
    print_plane(carton, art, (0, -0.325, 0), 0.53)
    a["slip"] = box(a, "くじの紙", "fff4d5", (0, 0, 0), (0.42, 0.025, 0.22), 0.005)


def stage(s, dest, size):
    w, v, x, z, pitch, cast = SHOTS[s.fx]
    scene = setup("CYCLES", True)
    preview = size[0] < 960
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.cycles.samples = 2
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "FAST" if preview else "BALANCED"
    scene.view_settings.exposure = -0.53
    world = scene.world.node_tree.nodes["Background"]
    tint = {NIGHT: "6371c5", MORNING: "fff3ea", CLOUD: "c1d4f5", LATE: "988cdc"}.get(
        s.place, "ffd1be"
    )
    world.inputs[0].default_value = (*linear(tint), 1)
    span = max(w, v) * 1.06
    cam = camera((x, -16, z + 16 * tan(rad(pitch))), (x, 0, z), span)
    if s.place == MORNING:
        classroom(cast)
    elif s.place == NIGHT:
        sets.bedroom()
        lamp((-3, 1, 5), 250, 3, "688aff")
        lamp((4, 2, 4), 95, 3, "c793ff")
    else:
        committee_room(s)
    scene.render.filepath = str(dest / "background.png")
    bpy.ops.render.render(write_still=True)
    bg = Image.new("RGB", (960, 540), "#ffeecc")
    with Image.open(scene.render.filepath) as im:
        bg.paste(im, mask=im.getchannel("A"))
    for ob in scene.objects:
        if ob.type != "CAMERA":
            ob.hide_render = True
    blur = min(4.3, 14 / span)
    if s.fx == "lottery":
        blur = 0.65
    if s.place == MORNING:
        add_beauty_lights()
    elif s.place == NIGHT:
        lamp((-0.09, -0.77, 2.21), 5, 0.42, "89cfff", (0, 0, 2.68))
        lamp((-3, 1, 5), 250, 3, "688aff")
        lamp((4, 2, 4), 95, 3, "c793ff")
    else:
        blur = lighting(s, blur)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 1 if preview else 2
    scene.render.use_persistent_data = True
    actors = {key: costume(key) for key, *_ in cast}
    if TEACHER in actors:
        lottery(actors[TEACHER])
    if s.place == NIGHT:
        handset(actors[Y])
    elif s.place != MORNING:
        props(s, actors)
    return scene, cam, actors, bg.filter(ImageFilter.GaussianBlur(blur))


def morning(a, key, s, t, u, i):
    f = s.fx
    head = a["head"]
    if key == TEACHER:
        lift = (
            ease((t - 0.46) / 0.82)
            if f in ("draw", "second")
            else float(f in ("read", "point"))
        )
        pointing = ease(t / 0.36) if f == "point" else 0
        reach(a, "L", (0.53, -0.65, 1.61))
        x = -0.04 - 0.38 * lift - 0.11 * pointing
        y = -0.68 - 0.11 * lift - 0.42 * pointing
        z = 1.91 + 0.24 * lift - 0.11 * pointing
        reach(a, "R", (x, y, z))
        slip = a["slip"]
        slip.location = (x + 0.14, y + 0.07, z + 0.08)
        slip.rotation_euler.y = rad(-17 + 12 * lift)
        slip.hide_render = lift < 0.04 or pointing > 0.3
        head.rotation_euler.x += rad(
            14 * (1 - pointing) * (1 - ease((u - 0.45) / 0.25) if f == "second" else 1)
        )
        if f == "read":
            head.rotation_euler.y += rad(-11 * ease(t / 1.1))
            head.rotation_euler.z -= rad(12)
        return "sad" if f == "read" else "neutral"
    if key == M:
        if f == "wave":
            wave(a, t, ease((t - 0.36) / 0.67) * (1 - ease((u - 0.78) / 0.22)))
            head.rotation_euler.y -= rad(6 * ease(u))
        return "m_beam" if f == "wave" and u > 0.56 else "m_soft"
    if f in ("cascade", "betrayed", "minus", "zeroes"):
        delay = s.sounds[i][0] if s.sounds else -0.4
        k = ease((t - delay) / 0.46)
        head.rotation_euler.x += rad(12 * k)
        a.location.z -= (0.14 if f == "cascade" else 0.065) * k
        return "sad" if k > 0.6 else "surprised"
    if f in ("uproar", "protest", "chosen"):
        head.rotation_euler.x -= rad(7 * sin(pi * ease(t / 0.59)))
        a.location.z += 0.13 * sin(pi * ease(t / 0.55))
        return "surprised"
    return "smile" if f == "sure" else "neutral"


def perform(s, actors, cam, t, u, animate):
    w, v, x, z, pitch, cast = SHOTS[s.fx]
    width = w + (v - w) * ease(u)
    cam.data.ortho_scale = width
    crop = 960 * width / (max(w, v) * 1.06)
    result = {"crop": [(960 - crop) / 2, (960 - crop) * 9 / 32, crop], "labels": []}
    for i, (key, px, py, yaw, value) in enumerate(cast):
        a = actors[key]
        a.location = (px, py, 0.012 * sin(2.8 * t + i))
        a.rotation_euler = (0, 0, rad(yaw))
        a["head"].rotation_euler = tuple(
            map(
                rad,
                (1.55 * sin(3 * t + i), 1.7 * cos(2 * t + i), 2.4 * sin(1.6 * t + i)),
            )
        )
        if key == M:
            for j in range(-3, 4):
                a[f"flow{j}"].rotation_euler.y = rad(2.3 * sin(3 * t + j * 0.34))
            for j in (-1, 1):
                a[f"side{j}"].rotation_euler.y = rad(1.7 * sin(3 * t + j))
        if s.place == MORNING:
            mood = morning(a, key, s, t, u, i)
            if key == M:
                if mood == "m_soft" and any(0 <= t - b < 0.115 for b in s.blinks):
                    mood = "m_blink"
                if mood != a["expression"]:
                    set_face(a, mood)
        elif s.place == NIGHT:
            phone_pose(a, 0.77)
            a["head"].rotation_euler.x += rad(11 - 7 * ease(u) * (s.fx == "try"))
            mood = "sad" if s.fx == "try" else "neutral"
        else:
            mood = act(s, actors, key, t, u)
        if key != M:
            speak(
                a,
                s,
                t,
                {Y: BOY, B: D, TEACHER: T, "mate1": "男子A"}.get(key, key),
                mood,
                0.16 * i,
            )
        if value is not None:
            h = 4.51 if key == TEACHER else 4.02
            sy = 0.5 - ((h - z) * cos(rad(pitch)) + py * sin(rad(pitch))) / (
                width * 9 / 16
            )
            result["labels"].append((value, 0.5 + (px - x) / width, sy, width))
    return result


RED, BLUE = "ee424f", "2263d8"
WOOD = "c58a5a"
PAPER = "fff2d8"
PAIR = [(Y, -1.35, 0, 41, None), (M, 1.22, 0, -38, None)]
OVER = [(Y, -1.14, -1.6, 147, None), (M, 0.53, 0, -16, None)]
BACK = [(M, 1.14, -1.6, -147, None), (Y, -0.53, 0, 16, None)]
WALL = {
    "stretch",
    "posted",
    "wrong",
    "what",
    "inverted",
    "freeze",
    "indeed",
    "red",
    "mistake",
}
POST = [(M, -1.13, 0, -139, None)]
HERO = {"relief", "different", "better", "bloom", "choose", "look"}
SHOTS.update(
    {
        "room": (11.1, 9.72, 0, 2.16, 11, PAIR),
        "clock": (2.55, 2.2, 1.73, 4.54, 0, []),
        "beats": (3.46, 2.82, 0.18, 2.62, 0, one(Y, 16)),
        "hello4": (4.48, 4.02, 0, 2.58, 1, OVER),
        "polite": (4.42, 3.98, 0, 2.6, 0, BACK),
        "formal": (3.25, 2.85, -0.22, 2.68, 0, one(M, -12)),
        "retry": (5.78, 5.2, 0, 2.26, 5, PAIR),
        "yes": (3.34, 2.94, -0.16, 2.65, 0, one(M, -14)),
        "close": (5.16, 4.42, 0, 3.11, 0, one(M, -6, 100)),
        "dazzled": (3.29, 2.8, 0.19, 2.73, -2, one(Y, 11)),
        "stretch": (7.63, 7.19, 0.1, 1.85, 0, POST),
        "posted": (5.93, 5.42, 0.16, 2.33, 0, POST),
        "wrong": (
            5.24,
            4.84,
            0,
            2.45,
            0,
            [(Y, -1.25, 0, 28, None), (M, 1.06, 0, -18, None)],
        ),
        "what": (2.91, 2.52, -0.08, 2.67, 0, one(M, -16)),
        "inverted": (4.12, 3.6, 0.68, 2.4, 0, []),
        "freeze": (3.52, 2.83, 0.12, 2.69, 0, one(M, 19)),
        "indeed": (4.23, 3.96, 0.19, 2.47, 0, one(M, 21)),
        "red": (2.9, 2.57, 0.08, 2.63, 0, one(M, 8)),
        "mistake": (4.97, 5.68, 0, 2.34, 1, PAIR),
    }
)


def roundbox(p, c, pos, dims):
    return puff(p, "容器", c, pos, dims, 0.29)


def tube(parent, c):
    ob = link("絵の具", parent, (0, 0, 0))
    box(ob, "tube", "fff6df", (0, 0, 0.06), (0.207, 0.14, 0.47), 0.046)
    box(ob, "label", c, (0, 0, 0.101), (0.218, 0.149, 0.237), 0.031)
    box(ob, "crimp", c, (0, 0, 0.3), (0.23, 0.081, 0.036), 0.008)
    roundbox(ob, "363553", (0, 0, -0.211), (0.128, 0.12, 0.128))
    return ob


def brush(p, pos, paint=BLUE):
    ob = link("筆", p, pos)
    roundbox(ob, "b46034", (0, 0, 0.403), (0.052, 0.052, 0.56))
    roundbox(ob, "cad9db", (0, 0, 0.143), (0.061, 0.061, 0.129))
    puff(ob, "穂先", paint, (0, 0, 0.051), (0.077, 0.074, 0.135))
    return ob


def festival(word="文化祭", sign=False):
    w, h = (1320, 420) if sign else (840, 630)
    art = Image.new("RGB", (w, h), "#fff4d8")
    d = ImageDraw.Draw(art)
    d.rounded_rectangle((14, 14, w - 14, h - 14), 31, outline="#23868e", width=10)
    for i in range(13):
        x = (i + 1) * w / 14
        y = 33 + 35 * sin(pi * x / w)
        c = ("#f59946", "#ee596b", "#1aa69a", "#3476c1")[i % 4]
        d.polygon([(x - 24, y - 11), (x + 24, y - 11), (x, y + 29)], c)
        y = h - 60 - 15 * cos(i)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), c)
    for i, ch in enumerate(word):
        x = w / 2 + (i - 1) * (287 if sign else 239)
        text(
            d, x, h / 2, ch, 256 if sign else 229, ("#e85b4b", "#16989b", "#2263d8")[i]
        )
    if not sign:
        for x in [136, 704]:
            for j in range(9):
                angle = 2 * pi * j / 9
                d.line(
                    (
                        x + 35 * cos(angle),
                        475 + 35 * sin(angle),
                        x + 62 * cos(angle),
                        475 + 62 * sin(angle),
                    ),
                    "#e79a24",
                    10,
                )
    return art


def can(parent, pos):
    ob = link("ペンキ", parent, pos)
    roundbox(ob, "afafb1", (0, 0, 0.31), (0.67, 0.65, 0.63))
    roundbox(ob, "2d739e", (0, 0, 0.31), (0.69, 0.67, 0.434))
    roundbox(ob, "364766", (0, 0, 0.626), (0.62, 0.61, 0.02))
    return ob


def chair(p, x, y):
    ob = link("椅子", p, (x, y, 0))
    for i in [-1, 1]:
        for j in [-1, 1]:
            box(ob, "脚", "696379", (i * 0.37, j * 0.36, 0.44), (0.07, 0.07, 0.88))
        box(ob, "支柱", "696379", (i * 0.37, 0.36, 1.28), (0.07, 0.07, 1))
    box(ob, "座面", "c57a49", (0, 0, 0.86), (0.91, 0.86, 0.1), 0.033)
    box(ob, "背", "c57a49", (0, 0.36, 1.61), (0.9, 0.106, 0.45), 0.032)
    return ob


def table(p, x, y, paints=True):
    ob = link("長机", p, (x, y, 0))
    box(ob, "天板", WOOD, (0, 0, 1.35), (5.76, 1.44, 0.124), 0.03)
    box(ob, "縁", "83504a", (0, 0, 1.24), (5.63, 1.31, 0.16))
    for i in (-1, 1):
        for j in (-1, 1):
            box(ob, "脚", "605a65", (2.63 * i, 0.55 * j, 0.63), (0.115, 0.12, 1.26))
    sheet = print_plane(ob, festival(), (-1.41, 0.04, 1.42), 1.56)
    sheet.rotation_euler = (rad(-90), 0, rad(7))
    can(ob, (2.36, 0.15, 1.41))
    roundbox(ob, "95c8be", (-2.49, 0.09, 1.65), (0.37, 0.37, 0.49))
    for i in range(-1, 2):
        brush(ob, (-2.49 + i * 0.048, 0.08, 1.64)).rotation_euler.y = rad(12 * i)
    roundbox(ob, "fffddf", (1.91, -0.22, 1.63), (0.205, 0.205, 0.45))
    roundbox(ob, "ec773c", (1.91, -0.22, 1.896), (0.18, 0.18, 0.138))
    if paints:
        for i, c in enumerate((RED, BLUE)):
            paint = tube(ob, c)
            paint.location = (1.15 + i * 0.34, -0.27, 1.49)
            paint.rotation_euler = (rad(-90), 0, rad(14))
    return ob


def committee_room(s):
    root = link("委員会室", None, (0, 0, 0))
    for i in range(28):
        box(
            root,
            "床",
            ("b07856", "af7950", "a96c4a")[i % 3],
            (0, 5.8 - i * 0.45, -0.036),
            (18, 0.447, 0.072),
            0.003,
        )
    for x, w in [(-6.4, 3), (4.6, 6.4)]:
        box(root, "壁", "eddac2", (x, 6, 3), (w, 0.24, 7))
    for z, h in [(0.64, 1.28), (5.9, 1.48)]:
        box(root, "腰壁", "eedbc0", (-1.75, 6, z), (6.4, 0.28, h))
    box(root, "巾木", "734839", (0, 5.78, 0.11), (16, 0.12, 0.22))
    for i in range(5):
        box(root, "窓枠", "fff1df", (1.4 - 1.57 * i, 5.88, 3.2), (0.11, 0.18, 3.94))
    for z in (1.25, 3.85, 5.18):
        box(root, "桟", "ecd0b0", (-1.75, 5.83, z), (6.45, 0.25, 0.12))
    for x in [-4.55, 1.03]:
        sets._drape(root, x)
    sky, glow, energy = {
        CLOUD: ("a2c1d5", "eaf4ff", 704),
        LATE: ("786aaa", "e29774", 560),
    }.get(s.place, ("ffb26e", "ffab52", 1290))
    box(root, "空", sets._daylight(sky, 1.5), (-1.8, 13, 3), (14, 0.15, 12))
    for j in range(10):
        box(
            root,
            "家並み",
            sets._daylight("896985" if s.place == LATE else "cc9582", 0.72),
            (-5 + 0.86 * j, 9, 0.44 + sin(j * 4) * 0.44),
            (0.88, 1, 2),
        )
    if s.place != CLOUD:
        puff(
            root,
            "夕日",
            sets._daylight("ffde86", 5),
            (-1.32, 11, 2.88 if s.place != LATE else 1.75),
            (0.63, 0.14, 0.63),
        )
    for col, y, w, h in [(WOOD, 5.76, 3.79, 2.3), ("8f5747", 5.69, 3.59, 2.1)]:
        box(root, "掲示板", col, (3.41, y, 3.03), (w, 0.1, h))
    for j in range(4):
        x = 2.13 + 0.86 * j
        box(
            root,
            "お知らせ",
            ("ffe9ac", "e3f2e4", "cadaed", "ffc3b4")[j],
            (x, 5.61, 3.18),
            (0.71, 0.035, 1.13),
            0.006,
            3 * sin(j * 5),
        )
        puff(root, "ピン", "cd5247", (x, 5.56, 3.66), (0.074, 0.07, 0.075))
        for k in range(4):
            box(root, "罫", "ad8381", (x, 5.58, 3.4 - 0.17 * k), (0.51, 0.02, 0.035), 0)
    for i in range(4):
        box(root, "棚", WOOD, (3.52, 5.2, 0.18 + i * 0.53), (3.7, 0.88, 0.12))
        for j in range(8):
            box(
                root,
                "画材",
                ("6d8c9a", "d96349", "ffbb71", "f7ecd0")[(i + j) % 4],
                (2.14 + j * 0.382, 5.18, 0.42 + i * 0.53),
                (0.34, 0.65, 0.37),
                0.018,
            )
    face = Image.new("RGB", (400, 400), "#eddac2")
    d = ImageDraw.Draw(face)
    d.ellipse((6, 6, 394, 394), "#fff7de", "#6a4741", 22)
    for i in range(12):
        angle = pi * i / 6
        d.line(
            [(200 + r * sin(angle), 200 - r * cos(angle)) for r in [143, 160]],
            "#614642",
            9,
        )
    d.line([(268, 250), (200, 200), (110, 108)], "#40374a", 12)
    print_plane(root, face, (1.88, 5.62, 4.54), 0.89)
    table(root, -0.97, 3.52)
    for x in [-2.42, 0.23, 3.6]:
        chair(root, x, 2.36)
    lamp((-2, 3, 5), energy, 3.5, glow, (0, 0, 1.3))
    lamp((3, -3, 5.2), 490, 5, "ffe5d6" if s.place != LATE else "aaaeff", (1, 4, 2))


def lighting(s, blur):
    fill, rim, power = {
        CLOUD: ("e5efff", "dff6ff", 550),
        LATE: ("ddd9ff", "fe9985", 720),
    }.get(s.place, ("ffede6", "ffac51", 1120))
    lamp((-3, 2, 4.3), power, 2.3, rim)
    lamp((2, -4, 4.2), 336, 5, fill)
    lamp((-3, -3, 3.2), 147, 4, "ffe4cc")
    lamp((3, 1.6, 4.2), 389, 3, "ffddb7")
    return 13 if s.fx in HERO else 0.55 if s.fx == "clock" else blur


def props(s, actors):
    f = s.fx
    if f in ("stretch", "posted", "inverted"):
        art = festival().rotate(180)
        sheet = link("逆さのポスター", None, (0.68, 0.88, 2.4))
        actors["sheet"] = sheet
        print_plane(sheet, art, (0, 0, 0), 2.25)
        for i in (-1, 1):
            box(
                sheet,
                "テープ",
                "fff1a8",
                (i * 0.953, -0.016, 0.81),
                (0.32, 0.012, 0.122),
                0.003,
                -19 * i,
            )
        # The wall and its cork board stay put as the paper moves up.
        box(None, "壁", "ead4b4", (2.59, 1.10, 2.9), (8.15, 0.18, 5.8))
        box(None, "巾木", "936149", (2.59, 0.99, 0.091), (8.15, 0.06, 0.182))
        box(None, "掲示板", "bd8351", (0.68, 0.947, 2.4), (3.83, 0.11, 2.64), 0.04)
    elif f in LETTER or f in ("return4", "still", "turn"):
        workbench(f, actors)
    elif f not in WALL and f != "clock":
        desk = table(None, 0, -1.13, paints=f not in STUDY)
        actors["desk"] = desk
        if f == "room":
            chair(None, -1.5, 0.72)
            chair(None, 1.5, 0.72)
        accessories(s, actors)


def act(s, actors, key, t, u):
    f = s.fx
    a = actors[key]
    h = a["head"]
    if key == Y:
        if f in ("polite", "retry"):
            h.rotation_euler.x += rad(11 * sin(pi * ease((t - 0.23) / 1.2)))
        if f == "beats":
            a.location.z += 0.038 * max(0, sin(8.1 * t)) ** 5
            reach(a, "L", (0.08, -0.43, 1.94))
        if f == "wrong":
            reach(a, "L", (0.91, -0.5, 2.35))
        if f in ("beats", "dazzled", "mistake"):
            return "surprised"
        return boy(s, actors, t, u)
    mood = "soft"
    if f in ("stretch", "posted"):
        lift = ease(u / 0.77) if f == "stretch" else 1
        # Roll forward around the toe of the loafer.
        angle = rad(14 * lift)
        toe = Vector((0, -0.28, -1.245))
        leg = a["leg.R"]
        leg.rotation_euler.x = angle
        a.location.z = 0
        a.location += (
            a.rotation_euler.to_matrix()
            @ (toe - leg.rotation_euler.to_matrix() @ toe)
            * a.scale.x
        )
        for side in "LR":
            a["leg." + side].rotation_euler.x = angle
        # Tape and hands share the same world-space marks on the sheet.
        for side, dx, dz in (("R", -0.94, 0.79), ("L", -1.07, -0.22)):
            pos = Vector((0.68 + dx, 0.754, 1.98 + 0.42 * lift + dz))
            reach(
                a,
                side,
                a.rotation_euler.to_matrix().transposed()
                @ (pos - a.location)
                / a.scale.x,
            )
        actors["sheet"].location.z = 1.98 + 0.42 * lift
    if f == "formal":
        h.rotation_euler.y -= rad(12 * ease(u / 0.6))
        mood = "wonder"
    if f in ("yes", "close"):
        mood = "beam" if f == "close" or u > 0.49 else "soft"
        h.rotation_euler.x += rad(6 * sin(pi * ease(t / 0.84)))
    if f in ("wrong", "what"):
        mood = "wide" if f == "what" or u > 0.65 else "beam"
        h.rotation_euler.y += rad(7 * ease(u))
    if f in ("freeze", "indeed"):
        mood = "dots"
        h.rotation_euler = (0, 0, rad(6))
        a.location.z = 0
    if f in ("red", "mistake"):
        mood = "shy"
        h.rotation_euler.x += rad(8 * ease(t / 0.8))
        h.rotation_euler.z += rad(13 * ease(t / 0.9))
    if f in WALL or f in (
        "room",
        "hello4",
        "polite",
        "formal",
        "retry",
        "yes",
        "close",
    ):
        express(a, s, t, mood)
    else:
        girl(s, actors, t, u)


def accessories(s, actors):
    painting(s, actors)
    workbench(s.fx, actors)
    if s.fx in ("dont", "pout"):
        cheeks(actors[M])


def boy(s, actors, t, u):
    a = actors[Y]
    if s.fx == "offer4":
        actors["cloth"].location = (0.54 + 0.25 * ease(u / 0.5), -0.854, 1.99)
        reach(a, "L", actors["cloth"].location + Vector((-0.085, -0.07, -0.093)))
    if s.fx in ("laugh", "promise", "better"):
        a["head"].rotation_euler.x += rad(6 * sin(pi * ease(u * 2)))
        return "smile"
    return help_other(s.fx, actors, t, u)


SHOTS.update(
    {
        "stir": (3.53, 2.93, 0, 1.87, 24, one(M, -5)),
        "splash": (3.78, 3.28, 0, 2.31, 5, one(M)),
        "spot": (2.92, 2.43, 0.06, 2.57, 0, one(M, 2)),
        "cheek": (4.3, 3.9, 0, 2.61, 0, BACK),
        "where": (3.52, 3.11, -0.13, 2.61, 0, one(M, -11)),
        "rubR": (3.43, 2.93, 0.05, 2.55, 0, one(M, 4)),
        "other": (3.42, 3.04, 0.23, 2.69, 0, one(Y, 18)),
        "rubL": (3.13, 2.87, 0, 2.55, 1, one(M, -2)),
        "laugh": (3.32, 2.84, 0.14, 2.65, 0, one(Y, 13)),
        "dont": (4.66, 3.87, 0, 2.59, 1, OVER),
        "pout": (3.09, 2.41, 0, 2.55, -1, one(M)),
        "offer4": (4.34, 3.65, 0.4, 2.18, 2, one(Y, 27)),
        "accept": (4.39, 3.81, 0, 2.48, 2, OVER),
        "wipe": (3.14, 2.88, 0, 2.47, 0, one(M, 2)),
        "proper": (4.32, 3.85, -0.23, 2.42, 0, one(M, -22)),
        "secret": (3.15, 2.69, -0.08, 2.6, 0, one(M, -9)),
        "promise": (3.67, 3.16, 0.17, 2.71, 0, one(Y, 17)),
        "relief": (2.92, 2.37, 0.01, 2.59, 0, one(M, -6)),
        "different": (2.42, 2.57, -0.07, 2.6, 0, one(M, -11)),
        "better": (5.34, 6.42, 0.03, 2.43, 2, PAIR),
    }
)
CLOTH = {"offer4", "accept", "wipe", "proper", "secret"}


def painting(s, actors):
    f = s.fx
    if f in ("stir", "splash"):
        art = link("パレット", actors[M], (0, -0.81, 1.58))
        puff(art, "皿", "fbefe3", (0, 0, 0), (1.09, 0.71, 0.086))
        for c, x, y, r in [
            (BLUE, -0.061, 0, 0.36),
            (RED, 0.282, 0.12, 0.128),
            ("f8b62b", 0.31, -0.088, 0.129),
            ("3fa794", 0.194, -0.182, 0.132),
        ]:
            puff(art, "絵の具", c, (x, y, 0.041), (r, r, 0.06))
        actors["brush"] = brush(art, (0, 0, 0.041))
        if f == "splash":
            for i in range(6):
                actors[f"drop{i}"] = puff(
                    art, "しずく", "1964cd", (0, 0, 0), (0.068, 0.069, 0.097)
                )
    if f in CLOTH:
        cloth = link("ハンカチ", actors[Y if f == "offer4" else M], (0, 0, 0))
        actors["cloth"] = cloth
        box(cloth, "リネン", "fffdfa", (0, 0, 0), (0.332, 0.075, 0.365), 0.035)
        for i in (-1, 1):
            box(
                cloth,
                "刺繍",
                "5e9aba",
                (i * 0.122, -0.038, 0),
                (0.016, 0.012, 0.32),
                0.002,
            )
            box(
                cloth,
                "刺繍",
                "5e9aba",
                (0, -0.038, i * 0.137),
                (0.285, 0.012, 0.016),
                0.002,
            )


def cheek(a, sg):
    h = a["head"]
    return h.location + h.rotation_euler.to_matrix() @ Vector((0.267 * sg, -0.6, 0.126))


def rub(a, side, k, t):
    sg = 1 if side == "L" else -1
    dest = cheek(a, sg) + Vector((0.036 * sin(t * 17), 0, 0.019 * sin(t * 13)))
    point = Vector((sg * 0.57, -0.64, 1.91)).lerp(dest, k)
    reach(a, side, point)


def girl(s, actors, t, u):
    f = s.fx
    a = actors[M]
    h = a["head"]
    mood = "soft"
    paint = ""
    if f in ("stir", "splash"):
        phase = t * 10 if f == "stir" else 2 + t * 17
        k = 0 if f == "stir" else ease((t - 0.91) / 0.22)
        h.rotation_euler.x += rad(14 - 19 * k)
        tip = actors["brush"]
        tip.location = (
            0.117 * cos(phase) - 0.05 - 0.28 * k,
            0.113 * sin(phase),
            0.052 + 0.39 * k,
        )
        tip.rotation_euler.y = rad(-24 + 7 * sin(phase))
        grip = (
            tip.parent.location
            + tip.location
            + tip.rotation_euler.to_matrix() @ Vector((0, 0, 0.376))
        )
        reach(a, "R", grip)
        reach(a, "L", (0.49, -0.77, 1.588))
        if f == "splash":
            for j in range(6):
                drop = actors[f"drop{j}"]
                r = (t - 1.04 - j * 0.027) / 0.39
                drop.hide_render = not 0 < r < 1
                drop.location = (
                    -0.24 + r * (0.51 + 0.137 * j),
                    0.17 * r,
                    0.27 + 0.59 * r + (0.3 + j * 0.066) * sin(pi * r),
                )
            if t > 1.41:
                paint = "dot"
                mood = "wonder"
    if f in ("spot", "where", "rubR", "rubL", "dont", "pout", "accept", "wipe"):
        mood = "wonder" if f != "spot" else "soft"
        paint = "dot"
    if f == "where":
        for sg, side in [(-1, "R"), (1, "L")]:
            reach(a, side, (sg * 0.77, -0.55, 1.82 + 0.3 * ease(t / 0.42)))
    if f in ("rubR", "rubL"):
        side = "R" if f == "rubR" else "L"
        k = ease(u / 0.25) * (1 - ease((u - 0.68) / 0.28))
        h.rotation_euler.y += rad((6 if side == "L" else -6) * k)
        rub(a, side, k, t)
        if side == "L":
            paint = "both" if u > 0.28 else "right"
        elif u > 0.26:
            paint = "right"
    if f in ("dont", "pout"):
        k = ease((t - 0.09) / 0.54)
        h.rotation_euler.y += rad(3.5 * sin(t * 6.4))
        for sg, side in [(-1, "R"), (1, "L")]:
            reach(
                a,
                side,
                (
                    sg * (0.61 + 0.046 * sin(t * 12)),
                    -0.64,
                    2.04 + 0.108 * sin(t * 12 + sg) + 0.081 * k,
                ),
            )
        express(a, s, t, "pout", "both", puff=k)
        return
    if f == "accept":
        paint = "both"
        mood = "shy"
        cloth = actors["cloth"]
        cloth.location = (-0.654 + 0.29 * ease(u), -0.747, 1.99 + 0.073 * ease(u))
        reach(a, "R", cloth.location + Vector((0.067, -0.09, -0.089)))
    if f == "wipe":
        mood = "beam"
        r = ease((u - 0.368) / 0.25)
        cloth = actors["cloth"]
        cloth.location = cheek(a, -1).lerp(cheek(a, 1), r)
        cloth.scale = (0.84, 0.99, 0.73)
        cloth.location.z += (
            0.031 * sin(t * 15) - 0.24 * sin(pi * r) - 0.41 * ease((u - 0.8) / 0.2)
        )
        cloth.rotation_euler.y = rad(14 * cos(t * 9))
        reach(a, "R", cloth.location + Vector((-0.053, -0.091, -0.094)))
        paint = "both" if u < 0.22 else "left" if u < 0.708 else ""
    if f in ("proper", "secret"):
        cloth = actors["cloth"]
        cloth.location = (-0.18, -0.51, 1.988)
        reach(a, "R", (-0.26, -0.568, 1.917))
        reach(a, "L", (-0.04, -0.553, 1.91))
        h.rotation_euler.x += rad(7 if f == "proper" else 8 * (1 - ease(u / 0.63)))
        mood = "shy" if f == "proper" else "worried"
    if f in ("relief", "different", "better"):
        k = ease((t - 0.23) / 0.92) if f == "relief" else 1
        mood = "relief" if k > 0.76 else "bloom" if k > 0.45 else "worried"
        h.rotation_euler.y -= rad(7 * k)
        h.rotation_euler.x += rad(4 * sin(pi * k))
        a.location.z -= 0.054 * k
    if f in PAINT_SCENE:
        express(a, s, t, mood, paint)
    else:
        later(s, actors, t, u)


PAINT_SCENE = {row[0] for row in C}

GLUE = {"together", "sticky", "peel"}
TINS = {"can", "tug", "poplid"}
LETTER = {"ladder", "overflow", "droop", "mess", "finish", "sign", "fist", "effort"}
STUDY = {"again4", "practice", "stack4", "admit", "triple", "just"}
TUBES = {"approach4", "tubes", "stop4", "lower", "sorry4", "return4", "choose"}
AWAY = [(M, 1.43, 0.42, 168, 100)]
HELP = [(M, 0.24, 0, -7, None), (Y, -1.28, 0, 31, None)]
WRITE = [(M, 2.055, 0, -139, None)]
SHOTS.update(
    {
        "days": (8.24, 7.3, 0, 2.2, 7, PAIR),
        "together": (4.6, 4.13, 0, 2.08, 14, HELP),
        "sticky": (3.85, 3.39, 0.2, 2.33, 4, one(M)),
        "peel": (4.27, 3.91, -0.37, 2.15, 9, HELP),
        "can": (4.67, 4.15, 0.23, 2.18, 6, one(M)),
        "tug": (3.43, 3.07, 0, 2.41, 1, one(M)),
        "poplid": (4.98, 4.31, -0.44, 2.06, 8, HELP),
        "ladder": (9.67, 8.76, 0, 2.44, 0, WRITE),
        "overflow": (4.12, 3.53, 1.15, 3.54, 0, WRITE),
        "droop": (4.35, 4.64, 0.16, 3.38, 0, one(M, -22)),
        "mess": (6.36, 5.66, 0, 3.31, 0, []),
        "again4": (5.7, 4.91, 0.14, 2.1, 16, one(M)),
        "practice": (3.23, 2.82, 0, 1.15, 38, one(M)),
        "stack4": (4.32, 3.75, 0.49, 1.78, 19, one(M)),
        "admit": (3.47, 3.1, -0.2, 2.62, 1, one(M, -15)),
        "triple": (4.55, 4.14, 0, 2.57, 0, OVER),
        "just": (3.07, 2.83, -0.15, 2.66, 0, one(M, -9)),
        "finish": (4.37, 3.81, 1.04, 3.44, 0, WRITE),
        "sign": (5.37, 6.29, 0, 3.38, 0, []),
        "fist": (4.25, 3.76, 0.13, 3.41, 1, one(M, 13)),
        "effort": (
            6.34,
            7.3,
            0,
            2.74,
            0,
            [(M, 2.38, 0, -24, None), (Y, -2.42, 0, 33, None)],
        ),
        "night": (5.74, 4.65, -0.24, 2.24, 3, one(Y, -26)),
        "doubt4": (3.63, 3.04, 0.18, 2.58, 1, one(Y, 22)),
        "try": (2.87, 2.55, -0.11, 2.66, 0, one(Y, -12)),
        "approach4": (7.34, 6.4, 0, 2.07, 5, PAIR),
        "tubes": (4.52, 3.92, -0.11, 2.41, 1, OVER),
        "cold": (3.67, 3.23, -0.14, 2.52, 3, one(Y, -12)),
        "stop4": (2.89, 2.49, 0.05, 2.61, 0, one(M, -6)),
        "lower": (4.19, 4.57, 0, 2.35, 1, one(M, -11)),
        "sorry4": (4.63, 5.25, 0, 2.44, 2, OVER),
        "return4": (7.72, 9.3, 0, 2.27, 4, [(M, 1.43, 0.42, 168, None)]),
        "still": (12.26, 12.26, 0, 2.47, 6, AWAY),
        "sad": (3.33, 3.06, 0.24, 2.57, 2, one(M, 23)),
        "hands": (3.28, 2.89, 0, 1.97, 19, one(Y)),
        "stand": (5.73, 5.27, 0.15, 2.13, 3, one(Y, 18)),
        "turn": (5.67, 4.18, 0.06, 2.32, 0, one(M, 172)),
        "blue": (4.73, 4.21, 0, 2.51, 0, BACK),
        "suits": (3.45, 2.96, 0.21, 2.71, 0, one(Y, 19)),
        "bloom": (2.96, 2.39, -0.06, 2.61, 0, one(M, -8)),
        "choose": (3.83, 3.34, -0.17, 2.45, 0, one(M, -15)),
        "look": (3.41, 2.88, -0.19, 2.67, 0, one(M, -17)),
        "end": (6.72, 9.62, 0, 2.26, 6, PAIR),
    }
)


def workbench(f, actors):
    if f in GLUE:
        sheet = link("のりのついたポスター", actors[M], (0, -0.78, 1.52))
        print_plane(sheet, festival(), (0, 0, 0), 1.42)
        actors["glue"] = sheet
        roundbox(None, "fffdea", (0.99, -0.81, 1.64), (0.226, 0.237, 0.46))
        roundbox(None, "ed7922", (0.99, -0.81, 1.91), (0.174, 0.18, 0.119))
        for side in "LR":
            actors["strand" + side] = roundbox(
                sheet, "fffaea", (0, 0, 0), (0.028, 0.028, 1)
            )
    if f in TINS:
        jar = can(actors[M], (0, -0.75, 1.456))
        actors["lid"] = roundbox(jar, "cfd4d9", (0, 0, 0.65), (0.738, 0.72, 0.099))
    if f in STUDY:
        page = Image.new("RGB", (440, 440), "#fff8e6")
        text(ImageDraw.Draw(page), 220, 218, "祭", 317, "#2c589a")
        for i in range(19):
            row = link(
                "練習", None, (0.961 + 0.044 * cos(i * 4), -1.03, 1.43 + 0.018 * i)
            )
            row.rotation_euler.z = rad(14 * sin(i * 17))
            box(
                row,
                "紙束",
                "f8edd2" if i % 2 else "e5cdac",
                (0, 0, 0),
                (0.924, 0.935, 0.018),
                0.003,
            )
            if i % 4 == 2:
                print_plane(row, page, (0, 0, 0.011), 0.916).rotation_euler.x = -pi / 2
        print_plane(None, page, (0, -0.944, 1.428), 1.01).rotation_euler.x = -pi / 2
        actors["brush"] = brush(None, (0, 0, 0))
    if f in TUBES:
        actors["R"] = tube(actors[M], RED)
        actors["L"] = tube(actors[M], BLUE)
    if f in ("approach4", "stand"):
        seat = chair(None, -1.35 if f == "approach4" else 0, 0.06)
        seat.rotation_euler.z = rad(41 if f == "approach4" else 18)
        actors["seat"] = seat
        # Split the trouser leg at the knee to keep both soles grounded.
        a = actors[Y]
        for side in ("R", "L"):
            leg = a["leg." + side]
            shin = link("knee", leg, (0, 0, -0.619))
            a["knee" + side] = shin
            for ob in leg.children:
                if ob == shin:
                    continue
                if ob.name.startswith("trousers"):
                    ob.hide_render = True
                    color = ob.active_material
                    puff(
                        leg, "thigh", color, (0, 0, -0.302), (0.312, 0.349, 0.76), 0.43
                    )
                    puff(
                        shin,
                        "trouser cuff",
                        color,
                        (0, 0, -0.19),
                        (0.291, 0.326, 0.586),
                        0.46,
                    )
                else:
                    ob.parent = shin
                    ob.location.z += 0.619
    if f == "still":
        chair(None, 1.42, 1.18)
    if f in LETTER:
        signboard(f, actors)


def signboard(f, actors):
    root = link("看板", None, (0, 1.09, 3.47))
    box(root, "木枠", "98583b", (0, 0.052, 0), (4.33, 0.1, 1.47), 0.04)
    for x in (-1.77, 1.77):
        box(root, "支え", "a37454", (x, 0.16, -1.731), (0.14, 0.11, 3.47))
    unfinished = f in ("ladder", "overflow", "finish")
    art = festival("文化" if unfinished else "文化祭", True)
    if f in ("mess", "droop"):
        d = ImageDraw.Draw(art)
        d.line((972, 232, 1051, 390), "#2263d8", 26)
        d.ellipse((1040, 384, 1068, 410), "#2263d8")
    print_plane(root, art, (0, -0.004, 0), 4.18)
    if unfinished:
        # Last character on a narrow print, uncovered by the brush.
        last = festival("文化祭", True).crop((807, 85, 1092, 337))
        actors["ink"] = print_plane(root, last, (0.919, -0.012, -0.005), 0.903)
        actors["brush"] = brush(None, (0, 0, 0))
        actors["spill"] = roundbox(
            root, BLUE, (1.1, -0.025, -0.33), (0.074, 0.048, 0.49)
        )
    if f in ("ladder", "overflow", "droop", "finish", "fist"):
        x = 0 if f in ("droop", "fist") else WRITE[0][1]
        for i in (-1, 1):
            for j in (-1, 1):
                ob = box(
                    None,
                    "脚立",
                    "637181",
                    (x + 0.46 * i, 0.396 * j, 0.465),
                    (0.081, 0.09, 1.08),
                )
                ob.rotation_euler.x = rad(j * 27)
        for j in range(3):
            box(
                None,
                "踏板",
                "b5c0c1",
                (x, -0.536 + j * 0.174, 0.306 + j * 0.299),
                (1.12, 0.236 if j < 2 else 0.785, 0.085),
                0.026,
            )


def help_other(f, actors, t, u):
    a = actors[Y]
    h = a["head"]
    if f in ("peel", "poplid", "together"):
        h.rotation_euler.x += rad(13)
        if f != "together":
            ob = actors["glue" if f == "peel" else "lid"]
            local = Vector((-0.603, 0, 0.03) if f == "peel" else (-0.286, 0, 0.01))
            # Both actors reach into the same space, including the moving lid.
            bpy.context.view_layer.update()
            hand = ob.matrix_world @ local
            reach(a, "L", a.matrix_world.inverted() @ hand)
    if f in ("cold", "hands", "stand", "approach4"):
        up = ease((t - 0.17) / 0.4) if f == "stand" else 0
        h.rotation_euler.x += rad(17 - 22 * up)
        bend = rad(53 * (1 - up))
        if f in ("approach4", "stand"):
            a.location.z = 0.619 * (cos(bend) - 1)
        else:
            a.location.z -= 0.245
        for sg, side in [(-1, "R"), (1, "L")]:
            if f in ("approach4", "stand"):
                a["leg." + side].rotation_euler.x = -bend
                a["knee" + side].rotation_euler.x = bend
            reach(
                a,
                side,
                (
                    sg * 0.252,
                    -0.75,
                    1.93 + 0.16 * sin(t * 2 + sg) * int(f == "hands") - 0.31 * up,
                ),
            )
        if f == "stand":
            actors["seat"].location.x = -0.57 * up
            actors["seat"].rotation_euler.z = rad(18 + 11 * up)
            actors["seat"].location.y = 0.06 + 0.48 * up
        return "sad" if f == "hands" else "neutral"
    if f in ("blue", "suits"):
        h.rotation_euler.x += rad(
            11 * sin(pi * ease(t / 1.66)) if f == "blue" else -4 * ease(u)
        )
        return "sad" if f == "blue" else "smile"
    if f in ("effort", "end"):
        return "smile"
    return "neutral"


def later(s, actors, t, u):
    f = s.fx
    a = actors[M]
    h = a["head"]
    mood = "soft"
    if f in GLUE:
        k = ease(u / 0.65) if f == "sticky" else float(f == "peel")
        pull = ease((t - 0.87) / 0.54) if f == "peel" else 0
        paper = actors["glue"]
        paper.location.z = 1.55 + 0.39 * k - 0.32 * pull
        paper.rotation_euler.x = rad(-78 + 16 * k - 19 * pull)
        for sg, side in [(-1, "R"), (1, "L")]:
            length = 0.043 + 0.094 * k + 0.36 * pull
            strand = actors["strand" + side]
            strand.location = (sg * 0.37, -length / 2, 0)
            strand.scale.z = length
            strand.rotation_euler.x = pi / 2
            strand.hide_render = pull > 0.48
            hand = paper.location + paper.rotation_euler.to_matrix() @ Vector(
                (sg * 0.37, -length - 0.082, 0)
            )
            reach(a, side, hand)
        h.rotation_euler.x += rad(12)
        mood = "dots" if f == "sticky" else "wonder"
    if f in TINS:
        lift = ease((t - 0.85) / 0.43) if f == "poplid" else 0
        effort = sin(26 * t) * 0.022 if f == "tug" else 0
        lid = actors["lid"]
        lid.location = (-0.574 * lift, 0, 0.654 + effort + 0.184 * lift)
        lid.rotation_euler.y = rad(13 * lift)
        for sg, side in [(-1, "R"), (1, "L")]:
            reach(
                a,
                side,
                (sg * (0.39 + 0.21 * lift), -0.736, 2.11 + effort - 0.326 * lift),
            )
        h.rotation_euler.x += rad(10 - 9 * lift)
        mood = "strain" if f == "tug" else "wonder"
    if f in STUDY:
        x = 0.151 * sin(12 * t) - 0.057
        z = 1.441 + 0.044 * sin(13 * t) ** 2
        pen = actors["brush"]
        pen.location = (x, -0.856 - 0.21 * u, z)
        pen.rotation_euler = (rad(-14), rad(-24), 0)
        to_local = a.rotation_euler.to_matrix().transposed() * (1 / a.scale.x)
        grip = pen.location + pen.rotation_euler.to_matrix() @ Vector((0, 0, 0.36))
        reach(a, "R", to_local @ (grip - a.location))
        reach(a, "L", to_local @ (Vector((0.378, -0.721, 1.55)) - a.location))
        if f in ("again4", "practice", "stack4"):
            h.rotation_euler.x += rad(14)
            mood = "wonder"
        if f == "admit":
            mood = "shy"
        if f == "just":
            mood = "beam" if u > 0.46 else "soft"
    if f in LETTER and f != "effort":
        a.location.z = 0.95
        if f in ("ladder", "overflow", "finish"):
            r = 0.67 * ease(u) if f == "ladder" else ease(u)
            if f == "overflow":
                r = 0.67 + 0.33 * ease(u / 0.56)
            pen = actors["brush"]
            pen.location = (
                0.92 + 0.175 * sin(5 * pi * r) + 0.18 * ease((r - 0.91) / 0.09),
                1.071,
                3.868 - 0.787 * r,
            )
            pen.rotation_euler = (rad(135), rad(-37), 0)
            mark = actors["ink"]
            # Reveal rows without stretching the glyph.
            v = max(0.001, r)
            for i in (0, 1):
                mark.data.vertices[i].co.z = 0.399 - 0.798 * v
                mark.data.uv_layers.active.data[i].uv = (i, 1 - v)
            mark.data.update()
            spill = actors["spill"]
            spill.hide_render = f != "overflow" or u < 0.45
            spill.scale.z = ease((u - 0.45) / 0.34)
            spill.location.z = -0.279 - 0.24 * spill.scale.z
            point = pen.location + pen.rotation_euler.to_matrix() @ Vector(
                (0, 0, 0.475)
            )
            reach(
                a,
                "L",
                a.rotation_euler.to_matrix().transposed()
                @ (point - a.location)
                / a.scale.x,
            )
        if f == "droop":
            k = ease((t - 0.28) / 0.7)
            h.rotation_euler.x += rad(16 * k)
            a["head"].location.z = 2.241 - 0.092 * k
            for side in "LR":
                a["arm." + side].location.z = 2.005 - 0.093 * k
            mood = "down" if k > 0.4 else "dots"
        if f == "fist":
            k = ease((t - 0.16) / 0.37) - 0.31 * ease((t - 0.71) / 0.27)
            reach(a, "R", (-0.581, -0.637, 1.74 + 0.59 * k))
            mood = "beam" if k > 0.32 else "soft"
    if f == "effort":
        mood = "beam"
    if f in TUBES:
        r = 0
        if f == "approach4":
            a.location.x += 0.91 * (1 - ease(u))
            walk(a, t, 7, 0.49)
            r = 1 - ease(u)
        if f in ("lower", "sorry4", "return4"):
            r = ease((u - 0.04) / 0.92) if f == "lower" else 1
        for sg, side in [(-1, "R"), (1, "L")]:
            ob = actors[side]
            up = 0.172 * ease(u / 0.6) if f == "choose" and sg == 1 else 0
            ob.location = (
                sg * (0.411 + 0.173 * r + 1.23 * up),
                -0.753 + 0.653 * ease(min(1, r * 1.62)),
                2.066 - 0.775 * r + up,
            )
            ob.rotation_euler.y = rad(sg * (12 - 7 * r))
            reach(a, side, ob.location + Vector((sg * 0.077, -0.042, -0.093)))
        if f == "stop4":
            mood = "soft" if u < 0.18 else "wonder" if u < 0.43 else "worried"
        if f in ("lower", "sorry4", "return4"):
            mood = "down"
            h.rotation_euler.x += rad(9 * r)
            if f == "return4":
                a.location.x -= 1.276 * (1 - ease(u))
                a.location.y -= 0.58 * (1 - ease(u))
                walk(a, t, 6.8, 1 - ease(u))
    if f in ("still", "sad"):
        h.rotation_euler.x += rad(11)
        a["head"].location.z = 2.151
        mood = "down"
    if f == "turn":
        k = ease((t - 0.25) / 1.05)
        a.rotation_euler.z = rad(172 - 187 * k)
        # Turn the head ahead of the shoulders, cutting across the profile.
        h.rotation_euler.z -= rad(21 * sin(pi * k))
        angle = a.rotation_euler.z + h.rotation_euler.z
        if rad(58) < angle < rad(128):
            h.rotation_euler.z += rad(128 if angle > rad(93) else 58) - angle
        h.rotation_euler.x += rad(9 * (1 - k))
        mood = "worried"
    if f == "bloom":
        k = ease((t - 1.21) / 2.77)
        h.rotation_euler.x += rad(-5 * sin(pi * ease(t / 1.37)) + 3 * k)
        h.rotation_euler.y -= rad(7 * k)
        mood = (
            "worried"
            if t < 0.27
            else "wide"
            if t < 1.16
            else "bloom"
            if k < 0.95
            else "relief"
        )
        express(a, s, t, mood, smile=round(k * 10) / 10)
        return
    if f in ("choose", "look", "end"):
        mood = (
            "relief" if f == "choose" and u < 0.46 else "soft" if f != "end" else "beam"
        )
        h.rotation_euler.x += rad(6 * sin(pi * ease(t / 0.92)))
    express(a, s, t, mood)
