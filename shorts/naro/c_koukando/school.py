"""Part 2 blocking. Positions in Blender units, looking towards +Y."""

from math import cos, sin
from math import radians as rad

import bpy
import sets
from bpy_extras.object_utils import world_to_camera_view
from chars import SPECS, box, build_character, linear, link, plate, puff, set_face
from make_sheet import camera, lamp, setup
from mathutils import Vector
from PIL import Image, ImageFilter

from parts import BOY, DAY, FPS, MOM, ease
from parts.p02 import ROAD, SHOP, D, T, V


def perform(s, actors, cam, t, u, animate):
    if s.place == DAY:
        from dataclasses import replace

        if s.actor == MOM:
            track = animate(
                replace(s, fx="sway"),
                actors,
                cam,
                t,
                u if s.fx == "hurry" else 0.8 - 0.6 * u,
            )
            track["labels"] = [(78, track["x"], track["y"] * 0.5, 263)]
            return track
        a = actors
        a.rotation_euler.z = rad(-22 if s.fx == "bye" else 15)
        a["head"].rotation_euler = (
            rad(8 * sin(t * 3)),
            rad(4 * sin(t * 2)),
            rad(7 * sin(t)),
        )
        a["arm.R"].rotation_euler.y = rad(
            (118 + 14 * sin(9 * t)) * ease(t / 0.6) * (1 - ease((u - 0.62) / 0.3))
            if s.fx == "bye"
            else 6
        )
        speak(a, s, t, BOY, "smile" if s.fx == "bye" or u > 0.54 else "neutral")
        width = 4.35 - 0.61 * u if s.fx == "bye" else 3.12 + 0.52 * u
        cam.location = (0.34 if s.fx == "easy" else -0.35, -1.57 * width, 2.54)
        cam.rotation_euler = (rad(90), 0, 0)
        cam.data.lens = 36 * 1.57
        return {}
    return blocking(s, actors, cam, t, u)


def speak(a, s, t, who, mood="neutral", phase=0):
    face = mood
    for start, end, role, _ in s.captions:
        if role == who and start <= t < end:
            opened = int((t - start) * FPS / 3) % 2 == 0
            if mood == "smile":
                face = "smile_open" if opened else "smile"
            else:
                face = "surprised" if opened else "surprised_closed"
    if any(0 <= t - b - phase < 0.115 for b in s.blinks):
        face = "blink"
    if a["expression"] != face:
        set_face(a, face)


# Start width, end width, camera centre x/z, downward tilt, cast (key,x,y,yaw,score).
Y = "you_c"
B = "daichi_c"
P = "mutt"
CAST = {
    "commute": (
        11,
        9,
        0,
        2.1,
        10,
        [("worker", -1, 0, 48, 0), (Y, 1, -1.57, -57, None)],
    ),
    "student": (6, 5.3, 0, 2.7, 1, [("student", 0, 0, 38, 0)]),
    "granny": (5.3, 5.98, 0.3, 2.35, 0, [("granny", 0, 0, -32, 2)]),
    "remember": (4.25, 3.55, -0.35, 2.51, 0, [(Y, 0, 0, -34, None)]),
    "puppy": (5.3, 3.96, -0.95, 1.19, 9, [(P, -1, 0, 26, 35)]),
    "pet": (7.8, 6.82, 0, 1.78, 4, [(P, -0.9, 0, 32, 35), (Y, 0.32, 0.2, -77, None)]),
    "owner": (6.25, 5.4, -0.5, 2.88, 0, [("owner", 0, 0, -24, 4)]),
    "wag": (4.26, 4.9, -1, 1.23, 4, [(P, -1, 0, 0, 35)]),
    "hint": (4.43, 4.05, 1, 2.58, 0, [(Y, 0, 0, 18, None)]),
    "meter": (3.46, 3.05, 0.78, 2.63, 0, [(Y, 0, 0, 25, None)]),
    "secret": (3.1, 3.89, 0.28, 2.61, 1, [(Y, 0, 0, 27, None)]),
    "skip": (7.91, 9.67, 0, 2, 6, [(Y, 0, 0, 64, None)]),
}


def puppy():
    a = link("mutt", None, (0, 0, 0))
    spec = SPECS[P]
    fur, cream, ear = spec["fur"], spec["cream"], spec["ears"]
    puff(a, "tummy", cream, (0, 0.29, 0.63), (0.96, 1.18, 0.9))
    puff(a, "saddle", fur, (0, 0.54, 0.76), (1, 1, 0.81))
    for i in (-1, 1):
        for j in (-0.01, 0.62):
            puff(a, "paw", cream, (i * 0.32, j, 0.23), (0.34, 0.37, 0.46))
    tail = link("wag", a, (0, 0.77, 0.75))
    a["tail"] = tail
    puff(tail, "plume", fur, (0, 0, 0.49), (0.35, 0.32, 1.16))
    puff(tail, "tip", cream, (0, 0, 1.02), (0.31, 0.3, 0.43))
    puff(a, "collar", "28878d", (0, 0, 0.91), (0.94, 0.95, 0.23))
    puff(a, "bell", "f8ac31", (0, -0.47, 0.79), (0.16, 0.12, 0.17))
    h = link("dog", a, (0, -0.12, 1.32))
    a["head"] = h
    puff(h, "fur", fur, (0, 0, 0), (1.27, 1.1, 1.08))
    puff(h, "blaze", cream, (0, -0.43, 0.11), (0.31, 0.25, 0.61))
    for i in (-1, 1):
        puff(h, "flop", ear, (i * 0.61, 0, 0.014), (0.42, 0.54, 0.89), 0.91, i * -16)
        puff(h, "eye", "271928", (i * 0.259, -0.511, 0.02), (0.119, 0.086, 0.15))
        puff(
            h,
            "catchlight",
            "ffffff",
            (i * 0.259 - 0.014, -0.554, 0.051),
            (0.042, 0.021, 0.046),
        )
        puff(h, "muzzle", cream, (i * 0.124, -0.46, -0.17), (0.45, 0.34, 0.351))
    puff(h, "nose", "342032", (0, -0.634, -0.117), (0.22, 0.123, 0.133))
    puff(h, "tongue", "eb7278", (0, -0.53, -0.337), (0.174, 0.106, 0.226))
    return a


def costume(key):
    if key == P:
        return puppy()
    a = build_character(SPECS[key], style="C")
    h = a["head"]
    if key in ("granny", "teacher"):
        front = -0.609 if key == "teacher" else -0.557
        for i in (-1, 1):
            for j in (-1, 1):
                box(
                    h,
                    "spectacles",
                    "433440",
                    (0.19 * i, front, 0.34 + j * 0.118),
                    (0.363, 0.035, 0.024),
                )
                box(
                    h,
                    "rims",
                    "433440",
                    ((0.19 + 0.17 * j) * i, front, 0.34),
                    (0.026, 0.035, 0.245),
                )
        box(h, "bridge", "433440", (0, front, 0.38), (0.07, 0.027, 0.02))
    if key == "granny":
        puff(h, "bun", "bbbbbd", (0, 0.39, 1.1), (0.66, 0.65, 0.63))
        puff(a, "scarf", "eca495", (0, -0.035, 2.12), (0.73, 0.65, 0.274))
    if key == "worker":
        box(
            a["arm.R"],
            "briefcase",
            "684834",
            (-0.1, 0, -1.21),
            (0.25, 0.94, 0.63),
            0.057,
        )
    if key in ("teacher", "baker", Y):
        props(a, key)
    return a


def stage(s, dest, size):
    w, v, x, z, pitch, cast = CAST[s.fx]
    scene = setup("CYCLES", True)
    scene.view_settings.exposure = -0.51
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.cycles.samples = 2
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
        *linear("fff4e8"),
        1,
    )
    lamp((-4, 1.6, 6.5), 948, 3.5, "ffdeaa")
    lamp((3, -4, 5), 493, 5, "ffefee")
    if s.fx == "class":
        lamp((0, -8, 5), 1120, 8, "fff5ee")
    else:
        lamp((-3, -4, 3), 181, 3, "d6efff")
    span = max(w, v) * 1.12
    cam = camera((x, -16, z + 16 * sin(rad(pitch)) / cos(rad(pitch))), (x, 0, z), span)
    if s.place == ROAD:
        sets.street()
    else:
        interior(s)
    scene.render.filepath = str(dest / ".background.png")
    bpy.ops.render.render(write_still=True)
    bg = Image.new("RGB", (960, 540), "#c5eafc")
    with Image.open(scene.render.filepath) as im:
        bg.paste(im, mask=im.getchannel("A"))
    for ob in scene.objects:
        if ob.type not in ("CAMERA", "LIGHT"):
            ob.hide_render = True
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 2 if size[0] >= 960 else 1
    scene.render.use_persistent_data = True
    actors = {key: costume(key) for key, *_ in cast}
    if s.place == SHOP:
        counter(s, actors)
    return scene, cam, actors, bg.filter(ImageFilter.GaussianBlur(min(4, 12 / span)))


def blocking(s, actors, cam, t, u):
    w, v, _, _, _, cast = CAST[s.fx]
    width = w + (v - w) * ease(u)
    cam.data.ortho_scale = width
    crop = 960 * width / (max(w, v) * 1.12)
    result = {"crop": [(960 - crop) / 2, (960 - crop) * 9 / 32, crop], "labels": []}
    for i, (key, x, y, yaw, score) in enumerate(cast):
        a = actors[key]
        a.location = (x, y, 0.016 * sin(3 * t + i))
        a.rotation_euler.z = rad(yaw)
        if key == P:
            a["tail"].rotation_euler.y = rad(
                -46 + 36 * sin(t * 14) if yaw else 61 + 25 * sin(t * 13)
            )
            a["head"].rotation_euler = (
                rad(-9 + 4 * cos(t * 7)),
                rad(7 * sin(4 * t)),
                rad(6 * sin(3 * t)),
            )
        else:
            act(a, key, s, t, u, i)
    bpy.context.view_layer.update()

    def project(vec):
        p = world_to_camera_view(bpy.context.scene, cam, vec)
        return p.x, 1 - p.y

    for key, x, y, yaw, score in cast:
        if score is None:
            continue
        h = actors[key]["head"]
        top = h.matrix_world @ Vector(
            (0, 0, 0.57 if key == P else 1.42 if key in ("baker", "granny") else 1.34)
        )
        px, py = project(top)
        height = min(170, 970 / width, py * 780)
        result["labels"].append((score, px, py - (height * 0.62 + 28) / 1080, max(2, height)))
    if s.fx == "light":
        result["door"] = project(Vector((6.3, 4.5, 2.2)))
    return result


def act(a, key, s, t, u, i):
    f = s.fx
    h = a["head"]
    left = a["arm.L"]
    wave = sin(3 * t + i)
    h.rotation_euler = (
        rad(3 * wave),
        rad(3 * cos(t * 2 + i)),
        rad(6 * sin(1.4 * t + i)),
    )
    mood = (
        "smile"
        if key in ("granny", "owner", "student") or f in ("skip", "secret", "pet")
        else "neutral"
    )
    if f in ("commute", "student", "skip", "granny", "remember", "bell", "lunch"):
        walk(a, key, t, u, f)
    if f == "pet":
        h.rotation_euler.x = rad(26 + 4 * wave)
        a.location.z = 0.0
        left.rotation_euler = (rad(-86 + 4 * sin(8 * t)), 0, rad(-15))
        a.rotation_euler.x = rad(6)
    if f in ("hint", "meter"):
        h.rotation_euler.z = rad(11 + wave * 4)
        mood = "surprised_closed"
    if s.place != ROAD:
        mood = inside(a, key, s, t, u, i)
    speak(a, s, t, {Y: BOY, B: D, "teacher": T, "baker": V}.get(key, key), mood, 0.2 * i)


def walk(a, key, t, u, f):
    step = sin(t * 7)
    a.location.z = 0.061 * abs(step)
    if f != "remember":
        distance = {
            "commute": 4.5,
            "student": 2.7,
            "granny": 1.53,
            "skip": 5,
            "bell": 3,
            "lunch": 2.2,
        }[f]
        a.location.x += distance * (u - 0.5) * (1 if a.rotation_euler.z > 0 else -1)
    for side, sg in [("R", -1), ("L", 1)]:
        a["arm." + side].rotation_euler.x = rad(19 * sg * step)
        a["leg." + side].rotation_euler.x = rad(-22 * sg * step)


MATES = [
    (
        f"mate{i}",
        (-4.8 + 2.4 * i if i < 5 else -3.6 + 2.4 * (i - 5)),
        0.55 if i < 5 else -3.1,
        (1 if i % 2 == 0 else -1) * 27,
        score,
    )
    for i, score in enumerate([8, 12, 5, 10, 7, 14, 9, 6, 11])
]
PAIR = [(Y, -0.91, 0, 37, None), (B, 0.92, 0.22, -32, 23)]


def solo(key, yaw=0, score=None, x=0):
    return [(key, x, 0, yaw, score)]


CAST.update(
    {
        "class": (14.45, 13.35, 0, 1.89, 19, MATES),
        "row": (7.7, 6.66, -2.4, 2.47, 2, MATES[:3]),
        "average": (6.18, 5.24, 3.5, 2.67, 0, MATES[3:5]),
        "quiet": (4, 3.22, -0.19, 2.6, 0, solo(Y, -18)),
        "wave": (8.1, 6.13, 0.15, 2.33, 3, solo(B, -15, 23)),
        "buddy": (5.87, 5.47, 0, 2.72, 0, PAIR),
        "read": (3.12, 2.8, 0.28, 2.61, 0, solo(Y, 29)),
        "what": (4.79, 4.17, -0.43, 2.93, 0, solo(B, -26, 23)),
        "hide": (4.33, 3.83, 0.47, 2.53, 0, solo(Y, 22)),
        "years": (6.13, 7.04, 0.34, 2.53, 5, PAIR),
        "compare": (3.49, 2.93, -0.25, 2.55, 1, solo(Y, -12)),
        "lean": (5.96, 4.83, 0, 2.6, 0, PAIR),
        "pray": (4.64, 3.59, -0.08, 2.37, 0, solo(B, -9)),
        "again": (3.66, 3.19, 0.46, 2.55, 0, solo(Y, 24)),
        "drop": (4.77, 4.08, 0.03, 2.97, 0, solo(B, -10, 23)),
        "loss": (6.71, 6.08, -0.17, 2.7, 2, [PAIR[0], (B, 0.96, 0.1, -35, 21)]),
        "agree": (4.2, 3.52, 0.29, 2.48, 0, solo(Y, 18)),
        "best": (4.6, 5.35, 0, 2.42, 0, solo(B, -8)),
        "gain": (5.27, 4.68, -0.33, 2.96, 0, solo(B, -22, 21)),
        "cheap": (3.06, 3.92, -0.25, 2.58, 1, solo(Y, -16)),
        "bell": (10.8, 9.1, 4.39, 2.49, 10, solo("teacher", -28, 15, 4.84)),
        "roll": (7.35, 6.12, 5.63, 3.06, 0, solo("teacher", 12, 15, 5.33)),
        "book": (3.89, 3.56, 5.34, 2.49, 1, solo("teacher", -11, None, 5.21)),
        "name": (4.43, 3.84, 5.41, 2.95, 0, solo("teacher", -21, None, 5.82)),
        "second": (3.56, 4.15, 0.13, 2.56, 0, solo(Y, 11)),
        "unknown": (6.41, 7.6, 5.15, 2.91, 4, solo("teacher", 16, 15, 5.07)),
        "light": (14.08, 12.37, 2.62, 2.5, 13, []),
    }
)


def interior(s):
    if s.place == SHOP:
        if s.fx in ("yes", "lunch"):
            sets.build_classroom()
        else:
            sets.kiosk()
        return
    room = sets.build_classroom()
    if s.fx in ("light", "bell"):
        # Leave the doorway and the aisle clear in the wide shots.
        for desk in room.children:
            if desk.name.startswith("desk and chair") and desk.location.x > 6:
                for part in desk.children:
                    part.hide_render = True
        box(room, "wall extension", "e4d5bc", (11, 6, 3), (2.5, 0.29, 6))
        for j in range(16):
            box(room, "floor", "b37b54", (0, -5.39 - 0.341 * j, -0.026), (24, 0.336, 0.052))
        for x in (6.22, 8.93):
            box(room, "jamb", "795047", (x, 4.56, 2.3), (0.17, 0.2, 4.6))
        box(room, "lintel", "85583f", (7.57, 4.56, 4.68), (2.9, 0.25, 0.2))
        box(room, "door", "b47454", (7.69, 4.57, 2.27), (2.39, 0.14, 4.56))
        box(room, "frame", "784d43", (7.68, 4.48, 3.16), (1.97, 0.06, 2.23))
        box(room, "glass", "a8c6ce", (7.68, 4.44, 3.16), (1.78, 0.04, 2.02))
        box(room, "pull", "55393a", (6.72, 4.43, 1.91), (0.11, 0.11, 0.57))
        box(
            room,
            "sun",
            sets._daylight("fff6bb", 8),
            (6.40, 4.65, 2.27),
            (0.21, 0.05, 4.54),
        )
    if s.fx == "class":
        for x in (-5.9, -3.6, -1.2, 1.2, 3.6, 5.9):
            sets._desk(room, x, -1.65, 0)


def inside(a, key, s, t, u, i):
    f = s.fx
    h = a["head"]
    left, right = a["arm.L"], a["arm.R"]
    if key.startswith("mate"):
        h.rotation_euler.x = rad(-14 + 5 * sin(t * 4 + i))
        h.rotation_euler.z = rad(11 * cos(t * 2 + i))
        right.rotation_euler.x = rad(-36 + 24 * sin(4 * t + i))
        return "smile_open" if sin(5 * t + i) > 0.5 else "smile"
    if key == B:
        beat = sin(6 * t)
        h.rotation_euler.y = rad(6 * beat)
        if f in ("wave", "best"):
            a.location.z = 0.21 * abs(beat)
            left.rotation_euler.y = rad(-121 + 20 * sin(11 * t))
            if f == "best":
                right.rotation_euler.y = rad(119 + 14 * beat)
            else:
                a.location.x = 1.37 - 1.72 * ease(u)
                right.rotation_euler.x = rad(22 * beat)
                a["leg.R"].rotation_euler.x = rad(-24 * beat)
                a["leg.L"].rotation_euler.x = rad(24 * beat)
        if f == "what":
            h.rotation_euler.y = rad(-13 * ease(t * 2))
        if f == "lean":
            k = ease(t / 0.8)
            a.location.x -= 0.28 * k
            a.rotation_euler.z = rad(-32 + 27 * k)
            right.rotation_euler.y = rad(14 + 86 * k + 6 * beat)
        if f in ("pray", "loss"):
            for arm, sg in ((left, 1), (right, -1)):
                arm.rotation_euler = (rad(-91 + 5 * beat), 0, rad(-sg * 19))
            h.rotation_euler.x = rad(14 + 9 * beat)
        return "sad" if f in ("drop", "loss") else "neutral" if f == "what" else "smile"
    if key == "teacher":
        if f == "bell":
            a["roll"].location = (0.61, -0.1, 1.14)
            a["roll"].rotation_euler = (0, 0, rad(90))
        if f != "bell":
            h.rotation_euler.x = rad(
                (21 if f == "book" else 17 * (1 - ease(t * 1.8))) + 3 * sin(t * 3)
            )
            for arm, sg in ((left, 1), (right, -1)):
                arm.rotation_euler = (rad(-80), 0, rad(-sg * 4))
        else:
            a.rotation_euler.z = rad(-45 + 43 * ease(u))
        return "neutral"
    if key == "baker":
        left.rotation_euler.x = rad(-66 + 9 * sin(3 * t))
        return "smile"
    if f == "lunch":
        left.rotation_euler.x = right.rotation_euler.x = rad(-68 + 4 * sin(t * 6))
    if f in ("read", "loss", "second"):
        h.rotation_euler.x = rad(-9 * ease(t * 2))
    if f == "hide":
        h.rotation_euler.z = rad(18 * cos(10 * t))
    if f in ("agree", "cheap", "lunch", "yes"):
        h.rotation_euler.x = rad(9 + 6 * sin(3 * t))
    if f == "lean":
        a.rotation_euler.z = rad(37 - 34 * ease(t / 0.9))
        a.location.x -= 0.12 * ease(t / 0.9)
    if f in ("compare", "again", "loss", "cheap", "second", "lunch"):
        return "sad"
    return "surprised_closed" if f in ("read", "lean", "buddy") else "neutral"


def props(a, key):
    if key == "baker":
        h = a["head"]
        puff(h, "kerchief", "df6546", (0, 0.052, 1.07), (1.398, 1.446, 0.644))
        plate(h, "fold", "ff9972", [(-0.48, 1.134), (0.48, 1.134), (0.08, 0.905)], -0.677)
        for i in (-1, 0, 1):
            puff(h, "spot", "fff2db", (0.181 * i, -0.695, 1.071), (0.045, 0.021, 0.045))
        for i in (-1, 1):
            puff(h, "knot", "ef7656", (i * 0.15, 0.59, 1.02), (0.37, 0.45, 0.38))
            box(
                a,
                "strap",
                "5a9683",
                (i * 0.241, -0.268, 1.933),
                (0.113, 0.054, 0.5),
                0.016,
                -i * 9,
            )
        box(a, "apron", "599581", (0, -0.284, 1.47), (0.81, 0.095, 0.858), 0.043)
        box(a, "pocket", "ffda85", (0, -0.343, 1.611), (0.442, 0.045, 0.235), 0.025)
    if key == "teacher":
        book = link("出席簿", a, (0, -0.84, 1.98))
        book.rotation_euler.x = rad(-33)
        for i in (-1, 1):
            page = link("page", book, (0, 0, 0))
            page.rotation_euler.z = rad(i * 19)
            box(page, "binding", "35605a", (i * 0.261, 0, 0), (0.53, 0.08, 0.68))
            box(page, "paper", "fff1d9", (i * 0.267, 0.05, 0), (0.504, 0.072, 0.65))
            box(page, "label", "ffe9bb", (i * 0.27, -0.05, 0.128), (0.27, 0.02, 0.11))
        a["roll"] = book


CAST.update(
    {
        "bread": (9.26, 7.36, 0, 2.32, 4, solo("baker", 6, 41)),
        "two": (4.24, 3.68, 0.27, 2.47, 0, solo("baker", 14)),
        "yes": (3.29, 4, -0.25, 2.51, 0, solo(Y, -20)),
        "record": (5.72, 4.66, 0, 3, 0, solo("baker", -7, 41)),
        "highest": (7.61, 8.6, 0.73, 2.58, 6, solo("baker", 11, 41)),
        "lunch": (5.96, 7.73, 0.16, 2.22, 4, solo(Y, 38)),
    }
)


def bun(parent, x, y, z):
    puff(parent, "roll", "d88037", (x, y, z), (0.83, 0.43, 0.31))
    for i in range(9):
        puff(
            parent,
            "noodles",
            "8b4323",
            (x - 0.295 + 0.073 * i, y - 0.11, z + 0.123),
            (0.152, 0.19, 0.115),
            tilt=i * 31,
        )
    puff(parent, "bread", "fdb25c", (x, y - 0.165, z + 0.035), (0.811, 0.19, 0.216))
    for i in range(3):
        puff(
            parent,
            "ginger",
            "df4a31",
            (x + 0.062 * i, y - 0.143, z + 0.195),
            (0.025, 0.09, 0.024),
            tilt=i * 18,
        )


def counter(s, actors):
    if Y in actors:
        if s.fx == "lunch":
            a = actors[Y]
            for i, side in enumerate(("R", "L")):
                arm = a["arm." + side]
                tray = link("roll in hand", arm, ((i - 0.5) * 0.125, -0.15, -0.87))
                tray.rotation_euler.x = rad(102)
                tray.scale = (0.89,) * 3
                bun(tray, 0, 0, 0)
        return
    shelf = link("window", None, (0, 0, 0))
    box(shelf, "counter", "b97951", (0, -1.13, 1.384), (6.86, 1.28, 0.18), 0.05)
    box(shelf, "wall", "7eb2ad", (0, -1, 0.66), (6.54, 0.49, 1.34))
    for i in (-1, 1):
        x = i * 1.72
        box(shelf, "basket", "af6f38", (x, -1.1, 1.577), (2.1, 0.91, 0.21), 0.075)
        for j in range(12):
            box(
                shelf,
                "wicker",
                "e7ac5d",
                (x - 1 + 0.18 * j, -1.56, 1.59),
                (0.11, 0.04, 0.228),
            )
        for row in range(2):
            for col in (-1, 1):
                bun(shelf, x + 0.464 * col, -1.28 + 0.375 * row, 1.765 + row * 0.095)
        box(shelf, "tag", "ffefbb", (x, -1.801, 1.39), (0.94, 0.051, 0.419))
        text = bpy.data.curves.new("price", "FONT")
        text.body = "120" if i < 0 else "150"
        text.align_x = text.align_y = "CENTER"
        text.size = 0.361
        text.materials.append(sets.material("783d32"))
        obj = link("price", shelf, (x, -1.84, 1.38), text)
        obj.rotation_euler.x = rad(90)
