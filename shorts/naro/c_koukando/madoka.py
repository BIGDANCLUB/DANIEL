"""Chapter 3. Camera widths and marks are in the same stage units as school.py."""

from math import cos, pi, sin, tan
from math import radians as rad

import bpy
import sets
from chars import add_beauty_lights, box, linear, link, puff, set_face
from make_sheet import camera, lamp, setup
from mathutils import Vector
from PIL import Image, ImageFilter

from parts import BOY, FPS, GIRL, ease
from parts.p03 import DESK, DUSK, HALL, LESSON, MORNING, NOON, D
from school import MATES, B, P, Y, bun, costume, speak

M = "madoka_c4"


def one(key, angle=0, value=None):
    return [(key, 0, 0, angle, value)]


# Start and end field width, centre x/z, tilt, then key/x/y/yaw/score.
SHOTS = {
    "door": (8.4, 6.95, -0.85, 2.13, 4, []),
    "entrance": (7.56, 6.37, 0, 1.86, 1, one(M, -17)),
    "locks": (3.85, 3.25, -0.22, 2.43, -3, one(M, -27)),
    "hello": (3.53, 3.15, 0.13, 2.62, 0, one(M, -18)),
    "bounce": (13.21, 12.38, 0, 2.23, 9, MATES[:5]),
    "portrait": (2.99, 2.53, -0.14, 2.74, -2, one(M, 16)),
    "rank": (5.67, 4.86, 0.12, 2.87, 3, one("mate2", 23, 5)),
    "kind": (
        5.4,
        4.62,
        0,
        2.39,
        3,
        [(M, 0.62, 0, -21, None), ("mate3", -1.03, -0.58, 142, None)],
    ),
    "stranger": (4.08, 3.53, 0.29, 2.52, 1, one(Y, 26)),
    "apart": (
        13.76,
        14.7,
        0,
        2.05,
        14,
        [(Y, -5, -1, 38, None), (M, 4.9, 0, -152, None)],
    ),
    "zero": (3.3, 2.55, 0.17, 2.74, 0, one(Y, 14)),
    "reveal": (4.88, 4.65, 0, 2.04, 9, one(M, -19, 100)),
    "hundred": (2.64, 2.26, 0.04, 2.76, -2, one(Y, 4)),
    "rub": (4.05, 3.49, -0.24, 2.55, 1, one(Y, -17)),
    "twice": (4.95, 4.65, 0.05, 3.09, 0, one(M, 12, 100)),
    "white": (
        9.11,
        8.45,
        0,
        2.64,
        2,
        [
            ("mate1", -2.65, 0, 32, 12),
            (M, 0, 0, -12, 100),
            ("mate4", 2.47, 0.34, -26, 7),
        ],
    ),
}

ENTRY = {"door", "entrance", "locks", "hello"}


def doorway(room):
    # Same dimensions and woodwork as the end of p02. Only the leaf slides.
    for obj in room.children:
        if obj.name.startswith("desk and chair") and obj.location.x > 5:
            for part in obj.children:
                part.hide_render = True
    box(room, "wall extension", "e4d5bc", (11, 6, 3), (3, 0.29, 6))
    for x in (6.22, 8.93):
        box(room, "jamb", "795047", (x, 4.56, 2.3), (0.17, 0.2, 4.6))
    box(room, "lintel", "85583f", (7.57, 4.56, 4.68), (2.9, 0.25, 0.2))
    box(room, "sun", sets._daylight("fff1be", 4), (7.57, 4.65, 2.27), (2.56, 0.05, 4.54))


def slider():
    leaf = link("引き戸", None, (0, 0, 0))
    box(leaf, "door", "b47454", (0, 0, 2.27), (2.39, 0.14, 4.56))
    box(leaf, "frame", "784d43", (0, -0.09, 3.16), (1.97, 0.06, 2.23))
    box(leaf, "glass", "a8c6ce", (0, -0.13, 3.16), (1.78, 0.04, 2.02))
    box(leaf, "pull", "55393a", (-0.97, -0.14, 1.91), (0.11, 0.11, 0.57))
    return leaf


def stage(s, dest, size):
    f = s.fx
    w, v, x, z, pitch, cast = SHOTS[f]
    scene = setup("CYCLES", True)
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.cycles.samples = 2
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "BALANCED" if size[0] >= 960 else "FAST"
    scene.view_settings.exposure = -0.53
    world = scene.world.node_tree.nodes["Background"]
    evening = s.place in (HALL, DUSK)
    world.inputs[0].default_value = (*linear("f2b6ac" if evening else "fff3ea"), 1)
    span = max(w, v) * 1.12 + (4.2 if f == "reveal" else 0)
    cam = camera((x, -16, z + 16 * tan(rad(pitch))), (x, 0, z), span)
    if evening:
        evening_set(s, cam)
    else:
        key, fill, power = {
            MORNING: ("ffdfb2", "ffefef", 930),
            DESK: ("ffdfb2", "ffefef", 930),
            LESSON: ("c5dafd", "ffefdd", 604),
            NOON: ("fff9dd", "dbf5ff", 1200),
        }[s.place]
        lamp((-4, 1.6, 6.5), power, 3.5, key)
        lamp((3, -4, 5), 485, 5, fill)
        lamp((-3, -4, 3), 190, 3, "d6efff")
        room = sets.build_classroom()
        if f in ENTRY:
            doorway(room)
            room.location.x = -7.57
        elif s.place == LESSON:
            room.location.x = -5.6
        elif f in ("apart", "bounce"):
            for j in range(12):
                box(
                    room,
                    "floor",
                    "b98259",
                    (0, -5.39 - j * 0.341, -0.026),
                    (24, 0.336, 0.052),
                )
        else:
            room.location.x = (
                2.75
                if f in ("portrait", "kind", "reveal", "twice", "friends", "eyes", "tilt")
                else 0
            )
    scene.render.filepath = str(dest / "background.png")
    bpy.ops.render.render(write_still=True)
    bg = Image.new("RGB", (960, 540), "#ffca8a" if evening else "#ffeecc")
    with Image.open(scene.render.filepath) as im:
        bg.paste(im, mask=im.getchannel("A"))
    for ob in scene.objects:
        if ob.type != "CAMERA":
            ob.hide_render = True
    if evening:
        sunset_lights(s)
    elif any(k == M for k, *_ in cast):
        for light in add_beauty_lights():
            if s.place == NOON:
                light.data.energy *= 1.13
        if f in ENTRY:
            lamp((0.8, 2.2, 3.75), 827, 2.2, "ffedb9")
    else:
        for ob in scene.objects:
            if ob.type == "LIGHT":
                ob.hide_render = False
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 2 if size[0] >= 960 else 1
    scene.render.use_persistent_data = True
    actors = {k: costume(k) for k, *_ in cast}
    if f == "door":
        actors["leaf"] = slider()
    if s.place != MORNING:
        props(s, actors)
    return scene, cam, actors, bg.filter(ImageFilter.GaussianBlur(min(4.6, 16 / span)))


def walk(a, t, speed=6, amount=1):
    swing = sin(t * speed) * amount
    a.location.z += 0.048 * abs(swing)
    for side, sign in (("R", -1), ("L", 1)):
        a["leg." + side].rotation_euler.x = rad(-20 * sign * swing)
        a["arm." + side].rotation_euler.x = rad(15 * sign * swing)


def wave(a, t, k):
    arm = a["arm.L"]
    arm.rotation_euler = (rad(-13 * k), rad(-(7 + k * (117 + 12 * sin(9 * t)))), 0)


def morning(a, key, s, t, u, i):
    f = s.fx
    h = a["head"]
    if key.startswith("mate"):
        if f == "bounce":
            h.rotation_euler.x = rad(-10)
            a.rotation_euler.z = rad(11 * cos(i) + (25 - 11 * cos(i)) * ease(t / 0.67))
            h.rotation_euler.z = rad(6 * sin(i + t * 3))
        if f == "rank":
            h.rotation_euler.x = rad(6 * sin(5 * t))
        return "smile"
    if key == M:
        if f in ("entrance", "locks"):
            walk(a, t, 3.3)
            a.location.x = (0.65 - u * 1.28) if f == "entrance" else 0.37 - 0.78 * u
            a.location.y = 0.62 - 1.8 * u
            h.rotation_euler.z = rad(6 * sin(t))
            return "m_soft"
        if f == "hello":
            k = ease((t - 0.14) / 1.21)
            h.rotation_euler.z = rad(-10 + 34 * k)
            h.rotation_euler.y = rad(-5 * k + 1.2 * sin(t * 3))
            wave(a, t, ease((t - 0.85) / 0.73))
            return "m_soft"
        if f == "portrait":
            h.rotation_euler.z = rad(-11 * u)
            h.rotation_euler.y = rad(3 - 8 * ease(u))
            return "m_soft"
        if f == "kind":
            h.rotation_euler.x = rad(8 * sin(pi * ease((t - 0.51) / 1.3)))
            h.rotation_euler.z = rad(-6)
            wave(a, t, 1 - ease(u * 1.75))
        if f == "apart":
            walk(a, t)
            a.location.x -= 1.3 * u
        if f == "reveal":
            walk(a, t, 4.4, 1 - ease(u * 1.8))
            a.location.x = 0.54 * (1 - ease(u * 1.8))
            a.location.y = 0.5 - 1.15 * ease(u * 1.8)
        return "m_soft"
    if f == "rub":
        k = ease(t / 0.44) * (1 - ease((u - 0.62) / 0.29))
        a["arm.R"].rotation_euler = (rad(-133 * k), 0, rad((17 + 7 * sin(t * 16)) * k))
        if k > 0.6:
            return "blink"
    if f in ("hundred", "zero", "rub"):
        h.rotation_euler.x = rad(-9 * ease(u * 2))
        return "surprised"
    return "neutral"


def madoka_face(s, mood, t, phase):
    # Keep the smile through speech and blinks. The lunch conversation is
    # under narration, so give it its own rhythm.
    opened = s.fx in ("friends", "lunchgold") and sin(5 * t + 1) > -0.35
    for start, end, role, _ in s.captions:
        if role == GIRL and start <= t < end:
            opened = int((t - start) * FPS / 3) % 2 == 0
    if mood == "m_soft" and any(0 <= t - b - phase < 0.115 for b in s.blinks):
        mood = "m_blink"
    return mood + "_open" if opened else mood


def perform(s, actors, cam, t, u, animate):
    f = s.fx
    w, v, x, z, pitch, cast = SHOTS[f]
    width = w + (v - w) * ease(u)
    span = max(w, v) * 1.12
    dz = 0
    if f == "reveal":
        span += 4.2
        dz = -1.18 + 2.21 * ease((t - 0.36) / 3.57)
    cam.data.type = "ORTHO"
    cam.location.z = z + dz + 16 * tan(rad(pitch))
    cam.data.ortho_scale = width
    crop = 960 * width / span
    result = {
        "crop": [(960 - crop) / 2, (960 - crop) * 9 / 32 - dz * 960 / span, crop],
        "labels": [],
    }
    if f == "door":
        actors["leaf"].location = (0.12 + 2.41 * ease((t - 0.19) / 1.68), 4.57, 0)
    for i, (key, px, py, yaw, score) in enumerate(cast):
        a = actors[key]
        a.location = (px, py, 0.012 * sin(3 * t + i))
        a.rotation_euler = (0, 0, rad(yaw))
        a["head"].rotation_euler = tuple(
            map(rad, (1.8 * sin(t * 3 + i), 2 * cos(t * 2 + i), 3 * sin(t * 1.61 + i)))
        )
        if key == M:
            wind = 6 if f in ENTRY else 2.3
            for j in range(-3, 4):
                lock = a[f"flow{j}"]
                lock.rotation_euler.y = rad(
                    -wind + wind * sin(3 * t + j * 0.36) + 1.6 * sin(t * 5 + j)
                )
                lock.rotation_euler.x = rad(3 + 2 * sin(3 * t + j))
            for j in (-1, 1):
                a[f"side{j}"].rotation_euler.y = rad(2.1 * sin(3 * t + j))
        mood = (
            morning(a, key, s, t, u, i)
            if s.place == MORNING
            else act(a, key, s, t, u, i, actors)
        )
        if key == M:
            face = madoka_face(s, mood, t, 0.19 * i)
            if a["expression"] != face:
                set_face(a, face)
        elif key != P:
            speak(a, s, t, {Y: BOY, B: D}.get(key, key), mood, 0.19 * i)
        if score is None:
            continue
        # Track the floor mark instead of the animated hair. The gold never bobs.
        height = 4.02 if key == M else 2.23 if key == P else 4.06
        if s.place != MORNING:
            height = mark(f, key, height, u)
        px = 0.5 + (a.location.x - x) / width
        py = 0.5 - ((height - z - dz) * cos(rad(pitch)) + a.location.y * sin(rad(pitch))) / (
            width * 9 / 16
        )
        result["labels"].append((score, px, py, width))
    return result


PAIR = [(Y, -0.89, 0, 12, None), (B, 1.19, 0.29, -25, 25)]
SHOTS.update(
    {
        "under": (2.39, 2.09, 0.08, 0.88, -2, one(Y, 0)),
        "maximum": (4.21, 3.84, 1, 2.06, 2, one(Y, 15)),
        "devotion": (3.21, 2.99, 0.78, 2.39, 0, one(Y, -15)),
        "deny": (2.67, 3.38, -0.21, 2.37, 2, one(Y, -12)),
        "never": (4.28, 3.76, 0.39, 2.03, -3, one(Y, 25)),
        "peek": (6.36, 5.75, 0.08, 2.56, 3, PAIR),
        "pocket": (5.16, 5.71, -0.19, 2.53, 0, PAIR),
        "broken": (3.96, 2.86, -0.23, 2.37, 2, one(Y, -18)),
        "board": (
            9.77,
            8.12,
            0,
            2.86,
            5,
            [
                ("teacher", 1, 2.74, 171, 15),
                (M, -1.42, -0.64, 188, 100),
                ("mate2", 2.78, -0.56, 164, 5),
            ],
        ),
        "stare": (5.19, 3.61, -0.09, 3.04, 0, one(M, 165, 100)),
        "friends": (
            8.82,
            7.85,
            0,
            2.68,
            3,
            [
                ("mate0", -2.27, -0.26, 33, 62),
                (M, 0, 0, -12, 100),
                ("mate3", 2.28, 0.1, -36, 58),
            ],
        ),
        "lunchgold": (5.16, 4.71, 0.09, 2.71, 0, one(M, 19, 100)),
        "bite": (4.53, 3.91, 0.29, 2.01, 3, one(Y, 18)),
        "eyes": (3.53, 2.71, -0.09, 2.39, 0, one(M, -21)),
        "heart": (5.41, 5, 0.02, 2.27, 0, one(Y, 3)),
        "approach": (8.11, 5.32, 0, 2.86, 3, one(M, -12, 100)),
        "question": (3.87, 3.19, -0.16, 2.6, -4, one(M, -13)),
        "panic": (3.51, 2.8, 0.19, 2.37, 0, one(Y, 18)),
        "slip": (
            5.3,
            4.79,
            -0.08,
            2.33,
            1,
            [(Y, -0.87, 0, 26, None), (M, 1.11, -0.83, -144, None)],
        ),
        "tilt": (3.08, 2.69, -0.06, 2.72, 0, one(M, -6)),
        "insist": (4.28, 3.52, 0.33, 2.1, -2, one(Y, 9)),
        "giggle": (3.73, 3.11, -0.18, 2.56, 0, one(M, -11)),
        "return": (6.04, 7.39, 0.12, 2.51, 4, one(M, 151, 100)),
        "steady": (3.1, 3.1, 0, 3.78, 0, one(M, 168, 100)),
    }
)

PHONE = {
    "under",
    "maximum",
    "devotion",
    "deny",
    "never",
    "peek",
    "pocket",
    "stop",
    "afraid",
    "change",
}
BREAD = {"bite", "heart", "panic", "slip", "insist"}


def handset(a):
    grip = link("phone", a, (0, 0, 0))
    box(grip, "case", "69789d", (0, 0, 0), (0.36, 0.065, 0.66), 0.03)
    box(
        grip,
        "display",
        sets._daylight("9eeaff", 2),
        (0, 0.034, 0),
        (0.325, 0.008, 0.625),
    )
    box(grip, "module", "292944", (-0.079, -0.037, 0.231), (0.116, 0.028, 0.145), 0.013)
    for z in (0.204, 0.261):
        puff(grip, "lens", "53618a", (-0.079, -0.056, z), (0.042, 0.02, 0.042))
    a["phone"] = grip


def props(s, actors):
    f = s.fx
    if f in PHONE:
        handset(actors[Y])
    if f in BREAD:
        bread = link("やきそばパン", actors[Y], (0, 0, 0))
        bun(bread, 0, 0, 0)
        actors[Y]["bread"] = bread
    if f in ("under", "bite", "heart", "panic", "slip", "insist", "broken"):
        desk = link("desk", actors[Y], (0, 0, 0))
        sets._desk(desk, 0, -1.03, 0)
        desk.location.z = 0.36
        if f == "under":
            for part in desk.children[0].children:
                if part.location.y > 0.4:
                    part.location.y += 0.38
    if f == "approach":
        chair = link("chair", None, (0.63, 1.71, 0))
        box(chair, "seat", "ca8755", (0, 0, 0.83), (0.91, 0.83, 0.09))
        box(chair, "back", "d99859", (0, 0.38, 1.62), (0.91, 0.1, 0.45))
        for dx in (-0.37, 0.37):
            for dy in (-0.31, 0.31):
                box(chair, "leg", "7d7772", (dx, dy, 0.42), (0.08, 0.08, 0.83))
            box(chair, "rail", "7d7772", (dx, 0.36, 1.24), (0.08, 0.08, 0.83))
    if f == "board":
        book = actors["teacher"]["roll"]
        book.location = (0.65, 0, 1.13)
        book.rotation_euler = (0, 0, rad(90))
    if s.place == HALL:
        hall_props(f, actors)


def reach(a, side, point):
    """Aim the mitten at a prop in torso space."""
    arm = a["arm." + side]
    vec = Vector(point) - arm.location
    arm.rotation_euler = vec.to_track_quat("-Z", "Y").to_euler()
    arm.scale.z = vec.length / (0.922 if a.get("flow0") else 0.867)


def phone_pose(a, k):
    x = 0.14 + 0.33 * (1 - k)
    y = -0.5 - 0.34 * k
    z = 1.19 + 0.96 * k
    grip = a["phone"]
    grip.location = (x, y, z)
    grip.rotation_euler.x = rad(-14 - 7 * k)
    reach(a, "L", (x + 0.164, y - 0.025, z - 0.12))


def mark(f, key, height, u):
    if f == "board" and key == "teacher":
        return 4.37
    if f in ("peek", "pocket", "friends", "lunchgold", "board", "stare"):
        return height - 0.36
    if f == "approach":
        return height - 0.36 * (1 - ease(u * 4))
    return height


def act(a, key, s, t, u, i, actors):
    f = s.fx
    h = a["head"]
    if s.place == HALL:
        return hallway_action(a, key, s, t, u, actors)
    if s.place == DUSK:
        return homeward(a, key, s, t, u)
    seated = s.place in (DESK, LESSON) or f in ("friends", "lunchgold", "eyes", *BREAD)
    if seated and key != "teacher" and not (f == "slip" and key == M):
        a.location.z -= 0.36
    if key == B:
        k = ease(t / 1.07) if f == "peek" else 1 - ease((t - 0.29) / 0.95)
        a.location.x -= 0.36 * k
        h.rotation_euler.y = rad(-11 * k)
        h.rotation_euler.x = rad(17 * k)
        return "smile" if f == "peek" else "sad"
    if f in PHONE:
        k = 0.635 + 0.022 * sin(3 * t)
        if f == "under":
            k = 0
        if f == "pocket":
            k *= 1 - ease((t - 0.16) / 0.55)
        phone_pose(a, k)
        if f == "under":
            a["phone"].location = (0.07, -0.52, 1.13 + 0.028 * sin(3 * t))
            a["phone"].rotation_euler.x = rad(-21)
            reach(a, "L", (0.24, -0.54, 1.08))
        h.rotation_euler.x = rad(10 + 3 * sin(2 * t))
        if f == "deny":
            h.rotation_euler.z = rad(21 * sin(12 * t))
        if f == "pocket":
            h.rotation_euler.z = rad(34 * ease(t / 0.52))
            h.rotation_euler.x = 0
        return "surprised_closed"
    if f == "broken":
        h.rotation_euler.x = rad(13 * ease(u))
        return "sad"
    if key == "teacher":
        a["arm.R"].rotation_euler.x = rad(-125 + 9 * sin(t * 5))
        return "neutral"
    if f in ("board", "stare"):
        h.rotation_euler.z = rad(8 * sin(t * 1.2))
        return "m_soft" if key == M else "neutral"
    if f in BREAD and key == Y:
        jolt = ease((t - 0.38) / 0.38) if f == "heart" else 0
        catch = ease((t - 0.78) / 0.39) if f == "heart" else 0
        k = ease(u * 2) if f == "bite" else 1 - jolt + 0.27 * catch if f == "heart" else 0
        x = 0.19 * (jolt - catch)
        z = 1.95 + 0.399 * k + 0.022 * cos(9 * t)
        a["bread"].location = (x, -0.82, z)
        a["bread"].rotation_euler.y = rad(31 * (jolt - catch))
        for side, sg in (("L", 1), ("R", -1)):
            reach(a, side, (x + sg * 0.35, -0.8, z - 0.086 - sg * 0.13 * (jolt - catch)))
        h.rotation_euler.x = rad(2 * cos(6 * t) - 6 * jolt)
        if f == "insist":
            h.rotation_euler.z = rad(20 * cos(t * 14))
        if f == "slip":
            h.rotation_euler.y = rad(7 * sin(7 * t))
            h.rotation_euler.x = rad(-10)
        return "neutral" if f == "bite" and u < 0.53 else "surprised"
    if f == "friends":
        h.rotation_euler.z = rad(12 * sin(t * 1.7 + i))
        if key == M:
            return "m_soft"
        return "smile_open" if sin(5 * t + i) > 0.45 else "smile"
    if f == "lunchgold":
        return "m_beam" if 0.4 < u < 0.56 else "m_soft"
    if f == "eyes":
        k = ease((t - 0.25) / 1.34)
        h.rotation_euler.z = rad(-8 + 30 * k)
        return "m_soft" if k < 0.58 else "m_wonder"
    if f == "approach":
        k = ease(u * 4)
        a.location.z -= 0.36 * (1 - k)
        walk(a, t, 6, k)
        a.location.x = 0.63 - 0.82 * ease((u - 0.23) / 0.77)
        a.location.y = 1.35 - 2.64 * ease((u - 0.23) / 0.77)
        return "m_soft"
    if f in ("question", "tilt"):
        k = ease((t - 0.25) / 0.78)
        h.rotation_euler.y = rad((12 if f == "tilt" else -11) * k)
        h.rotation_euler.x = rad(2 * k)
        return "m_wonder"
    if f == "giggle":
        k = ease((t - 0.18) / 0.72) * (1 - ease((u - 0.72) / 0.26))
        reach(a, "R", (-0.58 + 0.55 * k, -0.25 - 0.53 * k, 1.27 + 1.07 * k))
        h.rotation_euler.y = rad(-5 * k)
        h.rotation_euler.x = rad(k * (4 + 2.7 * sin(12 * t)))
        return "m_beam" if k > 0.65 else "m_soft"
    if f == "return":
        walk(a, t)
        a.location.x = -1.09 + 2.34 * u
        a.location.y = 2 * u
    return "m_soft" if key == M else "smile"


SHOTS.update(
    {
        "test": (10.41, 8.61, 1.24, 2.05, 8, one(Y, 19)),
        "stack": (3.87, 3.24, 0, 1.88, 22, one(Y, -8)),
        "arrive": (8.21, 6.81, 0, 2.14, 4, one(M, -22, 100)),
        "scatter": (4.4, 5.13, 0, 0.51, 31, one(Y)),
        "stoop": (7.96, 6.89, 0, 1.66, 13, one(M)),
        "collect": (4.62, 4.18, 0, 0.07, 39, one(M)),
        "square": (3.4, 3.86, 0, 1.65, 20, one(M)),
        "offer": (4.97, 4.29, -0.14, 2.3, 3, one(M, -12)),
        "thanks": (4.63, 4.13, 0.22, 2.37, 0, one(Y, 21)),
        "fixed": (4.94, 4.94, -0.08, 3.15, 0, one(M, -8, 100)),
        "pen": (4.36, 3.68, 0.41, 0.655, 13, one(Y)),
        "retrieve": (7.36, 7.12, 0, 1.63, 9, one(M)),
        "again": (4.34, 3.83, -0.21, 2.41, 0, one(M, -8)),
        "sorry": (3.98, 4.92, 0.06, 2.39, 0, one(Y, 13)),
        "farewell": (7.8, 9.28, 0.11, 2.46, 5, one(M, 151, 100)),
        "alone": (11.48, 9.31, 0, 2.18, 7, one(Y, -47)),
        "pat": (
            7.28,
            6.24,
            0,
            1.84,
            4,
            [(P, -0.92, 0, 29, 35), (Y, 0.32, 0.24, -74, None)],
        ),
        "tail": (4.11, 4.67, 0, 1.28, 2, one(P, 9, 36)),
        "reasons": (4.62, 3.64, -0.35, 2.43, 1, one(Y, -29)),
        "stop": (7.56, 5.84, -0.29, 1.95, 6, one(Y, -28)),
        "afraid": (3.2, 2.71, 0.24, 2.56, 0, one(Y, 13)),
        "change": (4.32, 3.53, -0.32, 2.53, 0, one(Y, -19)),
        "sunset": (7.4, 11.76, 0.54, 2.31, 6, one(Y, 166)),
    }
)


def corridor():
    room = link("西日", None, (0, 0, 0))
    box(room, "floor", "b58166", (0, 0, -0.072), (34, 30, 0.12))
    for j in range(-14, 9):
        box(
            room,
            "parquet",
            "cb9667" if j % 3 else "bd8661",
            (0, j * 0.54, -0.018),
            (25, 0.536, 0.035),
        )
    box(room, "wall", "eca97d", (0, 3.21, 0.64), (26, 0.22, 1.28))
    box(room, "sill", "985749", (0, 3, 1.3), (26, 0.46, 0.12))
    box(room, "trim", "774036", (0, 3, 0.13), (26, 0.28, 0.26))
    box(room, "lintel", "ebbd95", (0, 3.2, 5.95), (26, 0.24, 1.61))
    box(
        room, "sky", sets._daylight("ffd693", 2.1), (0, 9, 4), (42, 0.16, 16)
    ).visible_shadow = False
    for j in range(-5, 6):
        x = j * 2.36
        box(room, "mullion", "91554b", (x, 3.13, 3.26), (0.14, 0.24, 3.96))
        box(room, "transom", "955f4f", (x + 1.18, 3.13, 4.13), (2.36, 0.18, 0.11))
        box(
            room,
            "roof",
            sets._daylight("d38066", 0.64),
            (x, 6.28, 0.55 + 0.31 * cos(j * 5)),
            (2.36, 1, 3.11),
        )
        for dx in (-0.68, 0, 0.68):
            box(
                room,
                "glass",
                "914e56",
                (x + dx, 5.76, 1.36 + 0.31 * cos(j * 5)),
                (0.42, 0.05, 0.47),
            )
    # Fictional illustrated club notices. No lettering or emblems.
    box(room, "column", "ffe1ac", (3.54, 3, 3.14), (3.92, 0.42, 4.03))
    box(room, "frame", "774235", (3.54, 2.75, 3.04), (3.52, 0.15, 2.32), 0.036)
    box(room, "felt", "366360", (3.54, 2.65, 3.04), (3.31, 0.07, 2.13))
    for i, c in enumerate(("eb8e78", "65989f", "f5b651")):
        x = 2.51 + i * 1.02
        z = 3.04 + 0.12 * sin(i * 19 + 1)
        box(room, "flyer", "ffe8bc", (x, 2.6, z), (0.86, 0.03, 1.41))
        box(room, "title bar", c, (x, 2.57, z + 0.44), (0.67, 0.02, 0.11))
        for j in range(3):
            box(
                room,
                "print",
                "92635b",
                (x, 2.57, z - 0.33 - 0.1 * j),
                (0.56 - 0.06 * j, 0.02, 0.036),
            )
            puff(
                room,
                "petal",
                c,
                (x + 0.135 * cos(j * 2.1), 2.57, z + 0.07 + 0.12 * sin(j * 2.1)),
                (0.27, 0.04, 0.25),
            )
        puff(room, "pushpin", "ffcd51", (x, 2.55, z + 0.63), (0.09, 0.06, 0.09))


def evening_set(s, cam):
    if s.place == HALL:
        corridor()
        lamp((-4.3, 5, 5.71), 2850, 1.1, "ffb04f")
        lamp((1, -4, 5), 368, 6, "ffdcbb")
    else:
        road = sets.street()
        lamp((-5, -0.35, 5.93), 1280, 3.8, "ff9242")
        lamp((4, -2, 5), 155, 6, "e69bd6")
        if s.fx == "sunset":
            # Look down the street between two rows of houses.
            road.rotation_euler.z = rad(90)
            far = sets.street()
            far.rotation_euler.z = rad(-90)
            for item in far.children:
                if item.name.startswith("asphalt"):
                    item.hide_render = True
            lamp((0, -2, 6), 715, 5, "ffae62")
            lamp((0, 8, 6), 850, 5, "ffb764")
            cam.data.type = "PERSP"
            cam.data.lens = 36 * 16 / cam.data.ortho_scale
            sky = sets._daylight("ffb167", 1.9)
            box(None, "horizon", sky, (0, 26, 5), (64, 0.1, 40))
            puff(
                None,
                "sun",
                sets._daylight("fff8c1", 6),
                (2.7, 20, 3.69),
                (2.85, 0.2, 2.85),
            )
            for i in range(11):
                box(
                    None,
                    "town",
                    "b27478",
                    (-10 + 2 * i, 21, 1 + sin(i * 7)),
                    (2, 2, 2.61),
                )


def sunset_lights(s):
    lamp((-4, 2.1, 4.35), 1600, 2.25, "ff9835")
    lamp((1.6, -4, 4.32), 326, 5, "ffdbc7")
    lamp((-3, -2.2, 2.74), 155, 4, "ffc484")
    lamp((3, 1, 3.44), 201, 3, "ebacc3")


def homeward(a, key, s, t, u):
    f = s.fx
    h = a["head"]
    if key == P:
        a["tail"].rotation_euler.y = rad(54 + 34 * sin(14 * t))
        h.rotation_euler = tuple(
            map(rad, (-9 + 4 * cos(7 * t), 9 * sin(4 * t), 6 * sin(3 * t)))
        )
        return
    if f == "pat":
        k = ease(t / 0.88) * (1 - ease((u - 0.76) / 0.24))
        a.rotation_euler.x = rad(7 * k)
        h.rotation_euler.x = rad(24 * k)
        a["arm.L"].rotation_euler = tuple(map(rad, (-87 * k + 4 * sin(8 * t), 0, -15)))
        return "smile"
    if f in ("alone", "reasons", "sunset", "stop"):
        k = 1 - ease((u - 0.18) / 0.32) if f == "stop" else 1
        walk(a, t, 5.25, k)
        if f == "alone":
            a.location.x = 2.45 - 5 * u
        if f == "reasons":
            a.location.x = 0.57 - 1.22 * u
            h.rotation_euler.x = rad(4 + 5 * sin(t))
        if f == "sunset":
            a.location.x = -0.57 + 0.87 * u
            a.location.y = 3 * u
            a.scale = (1 - 0.26 * u,) * 3
        if f == "stop":
            a.location.x = 0.67 - 0.79 * ease(2 * u)
    if f in PHONE:
        k = ease((u - 0.38) / 0.34) if f == "stop" else 1
        phone_pose(a, 0.64 * k)
        h.rotation_euler.x = rad(10 * k + 2 * sin(t * 3))
        if f == "change":
            h.rotation_euler.x -= rad(18 * ease((u - 0.52) / 0.36))
            return "surprised"
    return "sad" if f in ("afraid", "stop") else "neutral"


# Endpoints in floor coordinates. Both sides of the cut share the same marks.
PAPERS = [
    (-0.77, -0.76, -33),
    (-0.32, -1.28, 17),
    (0.13, -0.84, -21),
    (0.72, -1.21, 31),
]
STACK = {"test", "stack", "scatter", "stoop", "collect", "square", "offer", "thanks"}
PEN = {"pen", "retrieve", "again"}


def hall_props(f, actors):
    if f in STACK:
        for j in range(len(PAPERS)):
            sheet = link("handout", None, (0, 0, 0))
            actors[j] = sheet
            box(sheet, "paper", "fffbed", (0, 0, 0), (0.72, 0.93, 0.009), 0.002)
            box(
                sheet,
                "heading",
                "5e82a2",
                (-0.08, 0.31, 0.006),
                (0.43, 0.051, 0.002),
                0,
            )
            for i in range(6):
                box(
                    sheet,
                    "line",
                    "87929f",
                    (0, 0.19 - i * 0.092, 0.006),
                    (0.54, 0.014, 0.002),
                    0,
                )
    if f in PEN:
        pen = link("pen", None, (0, 0, 0))
        actors["pen"] = pen
        puff(pen, "body", "25588a", (0, 0, 0), (0.59, 0.085, 0.085), 0.38)
        puff(pen, "cap", "78bfdd", (0.224, 0, 0), (0.21, 0.097, 0.097), 0.34)
        box(pen, "clip", "fce9c3", (0.2, -0.05, 0.026), (0.19, 0.034, 0.029))
        puff(pen, "tip", "fff4e5", (-0.315, 0, 0), (0.1, 0.045, 0.045))
    if f in ("stoop", "collect", "retrieve"):
        a = actors[M]
        for side in ("L", "R"):
            leg = a["leg." + side]
            knee = link("knee", leg, (0, 0, -0.619))
            a["knee" + side] = knee
            for ob in leg.children:
                if ob != knee and ob.name.split(".")[0] != "leg":
                    ob.parent = knee
                    ob.location.z += 0.619
        skirt = next(ob for ob in a.children if ob.name.startswith("pleats"))
        for v in skirt.data.vertices:
            v.co.z -= 1.35
        skirt.location.z = 1.35
        a["skirt"] = skirt


def crouch(a, k):
    # Rotate thighs and shins about separate joints, keeping feet on the floor.
    thigh, shin, lean = rad(94 * k), rad(42 * k), rad(41 * k)
    a.rotation_euler.x = lean
    hip = Vector(
        (
            0,
            0.619 * sin(thigh) - 0.626 * sin(shin),
            0.619 * cos(thigh) + 0.626 * cos(shin),
        )
    )
    a.location = a.scale.x * (hip - a.rotation_euler.to_matrix() @ Vector((0, 0, 1.245)))
    a["head"].rotation_euler.x = rad(-24 * k)
    a["skirt"].rotation_euler.x = -lean - 0.62 * thigh
    for side in ("L", "R"):
        a["leg." + side].rotation_euler.x = -lean - thigh
        a["knee" + side].rotation_euler.x = thigh + shin


def touch(a, side, point, k=1):
    local = a.rotation_euler.to_matrix().transposed() @ (Vector(point) - a.location) / a.scale.x
    rest = Vector((0.57 if side == "L" else -0.57, -0.09, 1.13))
    reach(a, side, rest.lerp(local, k))


def fall(actors, t):
    for j, (x, y, angle) in enumerate(PAPERS):
        a = actors[j]
        u = max(0, min(1, (t - 0.48 - 0.09 * j) / (1.09 + 0.07 * j)))
        a.location = (
            x * ease(u),
            -0.82 + (y + 0.82) * u,
            1.87 * (1 - u * u) + 0.01 + 0.014 * j,
        )
        a.rotation_euler = tuple(
            map(
                rad,
                (
                    32 * sin(2 * pi * u + j) * sin(pi * u),
                    28 * sin(pi * u + j) * sin(pi * u),
                    angle * ease(u),
                ),
            )
        )


def gather(a, actors, f, u):
    # Pick up the top sheet first. Each successive sheet lands on the left palm.
    k = ease((u - 0.09) / 0.67) if f == "stoop" else 1
    crouch(a, k)
    if f == "collect":
        # The overhead camera otherwise loses her smile behind the sleeve.
        a["head"].rotation_euler.x -= rad(24 + 5 * ease(u))
    clock = 0 if f == "stoop" else 4 * u
    pile = Vector((0.47, -0.96, 0.49))
    for j, (x, y, angle) in enumerate(PAPERS):
        progress = clock - (3 - j)
        v = ease((progress - 0.31) / 0.66)
        p = Vector((x, y, 0.01 + 0.014 * j)).lerp(pile + Vector((0, 0, 0.015 * (3 - j))), v)
        p.z += 0.16 * sin(pi * v)
        sheet = actors[j]
        sheet.location = p
        sheet.rotation_euler = tuple(
            map(rad, (12 * sin(pi * v), -11 * sin(pi * v), angle * (1 - v)))
        )
        if 0 <= progress < 1 or (j == 0 and progress == 1):
            point = p + Vector((-0.26, 0, 0.086))
            point = Vector((0.15, -0.91, 0.73)).lerp(point, ease(progress / 0.31))
            touch(a, "R", point, k)
    touch(a, "L", (0.89, -0.88, 0.51), k)


def pass_stack(a, actors, f, t, u):
    k = ease((u - 0.09) / 0.63) if f == "offer" else ease(u * 1.9) if f == "thanks" else 0
    align = ease(u * 1.5) if f == "square" else 1
    tap = abs(sin(pi * (t - 1.01) / 0.51)) * 0.082 if f == "square" else 0
    center = Vector((0, -0.71 - 0.29 * k, 1.71 + tap + 0.22 * k))
    if f == "stack":
        center.z += 0.08 * sin(3 * t)
    for j in range(len(PAPERS)):
        sheet = actors[j]
        sheet.parent = a
        sheet.location = center + Vector((0.045 * (j - 1.5) * (1 - align), 0, j * 0.016))
        sheet.rotation_euler.z = rad((1 - align) * (j - 1.5) * 13)
    # Hold the papers by the edges, leaving space for the flared cuffs.
    grip = 0.426 if f in ("square", "offer") else 0.32
    for side, sg in (("L", 1), ("R", -1)):
        reach(a, side, center + Vector((sg * (grip + 0.06 * (1 - align)), 0, -0.058)))


def hallway_action(a, key, s, t, u, actors):
    f = s.fx
    h = a["head"]
    if f in ("arrive", "farewell"):
        walk(a, t, 5.6)
        a.location.x = (1.66 - 3.1 * u) if f == "arrive" else -1.64 + 3.65 * u
        a.location.y = (1.4 - 2.7 * u) if f == "arrive" else 3 * u
        if f == "farewell":
            turn = ease(t / 0.95) * (1 - ease((u - 0.51) / 0.31))
            h.rotation_euler.z = rad(-12 * (1 - u) - 90 * turn)
            h.rotation_euler.y = rad(-6 * turn)
            wave(a, t, ease(t / 0.63) * (1 - ease((u - 0.58) / 0.33)))
    if f == "scatter":
        fall(actors, t)
        k = ease((t - 0.35) / 0.48)
        for side, sg in (("L", 1), ("R", -1)):
            reach(a, side, (sg * (0.31 + 0.45 * k), -0.81 + 0.46 * k, 1.78 - 0.45 * k))
    elif f in ("stoop", "collect"):
        gather(a, actors, f, u)
    elif f in STACK:
        pass_stack(a, actors, f, t, u)
        h.rotation_euler.x = rad(
            4 * sin(t * 2) + (8 if f == "stack" else -4 if f == "test" else 0)
        )
    if f == "pen":
        dt = max(0, t - 0.43)
        q = min(1, dt / 0.61)
        bounce = 0.135 * abs(sin(12 * max(0, dt - 0.61))) * max(0, 1 - (dt - 0.61) * 2)
        actors["pen"].location = (
            0.43,
            -0.75 - 0.37 * q,
            1.69 * (1 - q * q) + 0.055 + bounce,
        )
        actors["pen"].rotation_euler = tuple(map(rad, (0, 298 * sin(pi * q), -24 * q)))
        reach(a, "L", (0.48 + 0.23 * q, -0.74 + 0.31 * q, 1.72 - 0.33 * q))
    elif f == "retrieve":
        k = ease(u / 0.39) * (1 - ease((u - 0.58) / 0.42))
        crouch(a, k)
        lift = ease((u - 0.54) / 0.46)
        p = Vector((0.43, -1.12, 0.055)).lerp(Vector((0.28, -0.81, 1.87)), lift)
        actors["pen"].location = p
        actors["pen"].rotation_euler.z = rad(-24 * (1 - lift))
        touch(a, "L", p + Vector((0.04, 0, 0.06)), ease(u / 0.48))
    elif f == "again":
        k = ease(t / 0.85)
        pen = actors["pen"]
        pen.parent = a
        pen.location = (0.21, -0.77 - 0.22 * k, 1.88 + 0.21 * k)
        pen.rotation_euler.y = rad(-17)
        reach(a, "L", (0.29, pen.location.y, pen.location.z - 0.053))
        h.rotation_euler.y = rad(-7 * ease((u - 0.33) / 0.44))
        return "m_beam" if 0.46 < u < 0.83 else "m_soft"
    if f == "sorry":
        h.rotation_euler.x = rad(22 * ease(t / 0.61))
    return "m_soft" if key == M else "sad" if f in ("sorry", "thanks") else "neutral"
