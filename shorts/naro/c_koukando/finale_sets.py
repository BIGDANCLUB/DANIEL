"""校庭の遠景、食べ物と体育館。背景用に撮ったセットは人物撮影時には隠す。"""

from dataclasses import replace
from functools import lru_cache
from math import cos, pi, sin
from math import radians as rad
from random import Random

import bpy
from chars import SPECS, box, build_character, linear, link, puff
from make_sheet import camera, lamp, setup
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

from committee import lighting
from compose import gradient, label
from festival_faces import KUJO
from festival_sets import beam, gym
from madoka import M, corridor, handset, reach
from parts import ease
from parts.p05 import HALL, SHOW, WING
from parts.p07 import BACK, BENCH, YARD
from school import B, Y


def stage(s, dest, size, plan):
    w, z, x, cast = plan
    scene = setup("CYCLES", True)
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.cycles.samples = 2
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "FAST" if size[0] < 960 else "BALANCED"
    scene.view_settings.exposure = -0.53
    world = scene.world.node_tree.nodes["Background"]
    tint = {SHOW: "adacec", WING: "9584b9", HALL: "ffd1be"}.get(s.place, "fff3ea")
    world.inputs[0].default_value = (*linear(tint), 1)
    cam = camera((x, -16, z), (x, 0, z), 1.08 * w)
    f = s.fx
    if s.place in (SHOW, WING, HALL):
        if s.place == HALL:
            corridor()
            lamp((-2, 2.4, 3.1), 920, 3, "ff9a40")
            lamp((1, -4, 5), 420, 5, "ffe0cc")
        else:
            gym(replace(s, fx="assembly" if len(cast) > 3 else f))
        scene.render.filepath = str(dest / "gym.png")
        bpy.ops.render.render(write_still=True)
        bg = Image.new("RGB", (960, 540), "#171533" if s.place != HALL else "#ffc88b")
        with Image.open(scene.render.filepath) as im:
            bg.paste(im, mask=im.getchannel("A"))
        for ob in scene.objects:
            if ob.type != "CAMERA":
                ob.hide_render = True
        bg = bg.filter(ImageFilter.GaussianBlur(1.3 if w > 10 else 4.6))
    else:
        bg = yard(s)
        if f in ("morning7", "crowd7", "erase"):
            plate = bg

            def bg(t, u, track):
                left, top, span = track["crop"]
                im = plate.resize(
                    size, box=(left, top, left + span, top + span * 9 / 16)
                )
                pen = ImageDraw.Draw(im, "RGBA")
                for mark in track["marks"].values():
                    x, y = mark["feet"]
                    x *= size[0]
                    y *= size[1]
                    r = (y - mark["top"][1] * size[1]) / 3.556
                    pen.ellipse(
                        (x - 0.58 * r, y - 0.095 * r, x + 0.87 * r, y + 0.044 * r),
                        (81, 47, 74, 76),
                    )
                return im

    madoka_wing = f in ("applause", "seeking", "found")
    if s.place in (SHOW, WING):
        if madoka_wing:
            # 客席からの暖色の返りを顔に入れ、縁は投影の青のままにする。
            lamp((-3, -4, 5), 388, 5, "ffdfcb")
            lamp((0, -3, 1.6), 47, 4, "ffb2a6")
        else:
            lamp((-3, -4, 5), 407, 5, "fff2ee")
        lamp((3, -4, 4), 263, 4, "bdceff")
        lamp((-2, 2, 5), 910, 3, "b9a9ff")
        lamp((4, 2, 4), 492, 3, "ffe9d7")
    else:
        lighting(s, 0)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 1 if size[0] < 960 else 2
    scene.render.use_persistent_data = True
    actors = {}
    for k, *_ in cast:
        spec = SPECS[k]
        if madoka_wing and k == M:
            spec = dict(spec, hair="cda791")
        actors[k] = build_character(spec, style="C")
    if f == "stairs":
        staircase(actors[Y])
    if s.place in (YARD, BENCH, BACK):
        props(actors, s)
    return scene, cam, actors, bg


RUN, RISE = 0.65, 0.27
STEPS = 8


def tread(j):
    return Vector(((STEPS / 2 - j) * RUN, 0, j * RISE))


def staircase(a):
    for j in range(-5, STEPS + 6):
        p = tread(j)
        box(None, "段", "ae6646", p + Vector((0, 0, -2.05)), (RUN, 2.5, 4))
        box(None, "踏面", "e5a567", p + Vector((0, 0, -0.035)), (RUN, 2.54, 0.07))
        if j % 2 == 0:
            beam(None, p + Vector((0, 1, 0)), p + Vector((0, 1, 1.43)), 0.063, "713d38")
    lift = Vector((0, 1, 1.43))
    beam(None, tread(-5) + lift, tread(STEPS + 5) + lift, 0.12, "833933")

    # 靴底を基準にして靴一式を移動し、ズボンは膝で曲げられるようにする。
    for side in ("L", "R"):
        leg = a["leg." + side]
        shoe = link("靴底", leg, (0, 0, 0))
        for ob in list(leg.children):
            if ob.name.startswith("trousers"):
                ob.hide_render = True
            elif ob != shoe:
                ob.parent = shoe
                ob.location.z += leg.location.z
        leg["shoe"] = shoe
        for part in ("thigh", "shin"):
            leg[part] = puff(
                leg, part, SPECS[Y]["bottom"], (0, 0, 0), (0.31, 0.33, 1), 0.54
            )


def climb(a, cam, u):
    step = STEPS * u
    j = int(step)
    phase = step - j
    lean = rad(16)
    hip = tread(step - 0.36)
    hip.z += 1.12 + 0.08 * sin(pi * phase)
    a.rotation_euler.x = lean
    a.location = hip - a.rotation_euler.to_matrix() @ Vector(
        (0, 0, a["leg.L"].location.z)
    )
    a["head"].rotation_euler.x -= rad(23)

    for i, side in enumerate(("L", "R")):
        leg = a["leg." + side]
        leg.rotation_euler.x = -lean
        # 支持足は一段に固定。遊脚は段鼻を越えてから次の段に下ろす。
        foot = tread(j)
        if j % 2 != i:
            foot = tread(j - 1).lerp(tread(j + 1), ease((phase - 0.17) / 0.82))
            foot.z += 0.42 * sin(pi * phase)
        sole = Vector((0, foot.x - hip.x + 0.066, foot.z - hip.z))
        leg["shoe"].location = sole
        ankle = sole + Vector((0, 0, 0.16))
        forward = Vector((0, ankle.z, -ankle.y)).normalized()
        knee = ankle / 2 + forward * max(0, 0.55**2 - ankle.length_squared / 4) ** 0.5
        for part, start, end in (("thigh", Vector(), knee), ("shin", knee, ankle)):
            piece = leg[part]
            piece.location = (start + end) / 2
            piece.rotation_euler = (end - start).to_track_quat("Z", "Y").to_euler()
            piece.scale.z = (end - start).length + 0.18
        a["arm." + side].rotation_euler.x = rad(-17 + 48 * cos(pi * (step + i)))

    centre = tread(step)
    centre.x *= 0.51
    centre.z += 1.7
    cam.location = centre + Vector((0, -16, 2.4))
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()


@lru_cache(maxsize=3)
def campus(place):
    rng = Random(71)
    im = gradient((1920, 1080), (71, 174, 245), (255, 255, 235)).copy()
    pen = ImageDraw.Draw(im)
    for i in range(80):
        x = rng.randrange(1920)
        y = 90 + 45 * sin(0.008 * x) + rng.randint(0, 48)
        pen.ellipse((x - 94, y, x + 80, y + 56), "#fffdf3")
    rear = place == BACK
    pen.rectangle((0, 172, 1920, 790), "#f3dbbe")
    for j in range(3):
        y = j * 186 + 184
        pen.rectangle((0, y, 1920, y + 24), "#bb957f")
        for x in range(-47, 1920, 146):
            pen.rectangle((x, y + 40, x + 124, y + 154), "#f9f8db")
            pen.rectangle((x + 6, y + 45, x + 118, y + 149), "#6393ad")
            pen.polygon(
                [(x + 6, y + 45), (x + 105, y + 45), (x + 6, y + 149)], "#a0d4de"
            )
            pen.line((x + 61, y + 45, x + 61, y + 149), "#fffbe9", 5)
    pen.rectangle((0, 754, 1920, 1080), "#e8c08f")
    for x in [30, 120, 1760, 1860] + ([450, 620, 1230, 1560] if place == BENCH else []):
        pen.rectangle((x, 392, x + 51, 795), "#815639")
        for i in range(85):
            xx = x + rng.randrange(-159, 166)
            y = rng.randrange(202, 579)
            pen.ellipse(
                (xx - 77, y - 55, xx + 101, y + 79),
                rng.choice(["#64a068", "#a5cc68", "#88b854", "#4d9166"]),
            )
    if rear:
        pen.rectangle((426, 96, 1440, 777), "#eccead")
        for x in range(428, 1440, 326):
            pen.rectangle((x, 112, x + 37, 772), "#c49473")
        for y in (275, 297, 319, 341, 363):
            pen.rectangle((840, y, 1044, y + 16), "#765152")
        pen.rectangle((1180, 368, 1382, 772), "#658891")
        pen.rectangle((1192, 388, 1372, 548), "#abcbd2")
        return im
    colors = ["#ee5659", "#39a89d", "#f5a534", "#e686bc"]
    for j, name in enumerate(("やきそば", "クレープ", "たこやき")):
        x = 346 + 616 * j
        c = colors[j]
        pen.rectangle((x - 267, 375, x + 267, 747), "#723e3b")
        pen.rectangle((x - 250, 385, x + 250, 690), "#ffcc8a")
        for i in range(14):
            xx = x - 220 + 33 * i
            pen.rounded_rectangle(
                (xx, 568 + rng.randrange(32), xx + 29, 646), 11, rng.choice(colors)
            )
        pen.rectangle((x - 277, 637, x + 277, 768), c)
        pen.rectangle((x - 279, 625, x + 279, 652), "#ffe6bf")
        pen.polygon([(x - 296, 419), (x - 231, 288), (x + 231, 288), (x + 296, 419)], c)
        for i in range(12):
            xx = x - 296 + i * 49
            pen.rounded_rectangle(
                (xx, 406, xx + 50, 466), 16, c if i % 2 else "#fff6de"
            )
        label(pen, x, 349, name, 83, "white", 4, "#93403b")
        for sign in (-1, 1):
            for k in range(7):
                xx = x + sign * 231 + 22 * sin(k * 2 * pi / 7)
                yy = 375 + 22 * cos(k * 2 * pi / 7)
                pen.ellipse(
                    (xx - 16, yy - 16, xx + 16, yy + 16), ("#ffb8ce", "#fff4ba")[k % 2]
                )
    for x in (80, 635, 1266, 1827):
        for i in range(4):
            xx = x + 57 * sin(5 * i)
            y = 180 + 82 * cos(5 * i)
            pen.line((xx, y, x, 582), "white", 3)
            pen.ellipse((xx - 41, y - 60, xx + 41, y + 49), colors[i])
            pen.ellipse((xx - 25, y - 42, xx - 7, y - 13), "#ffecca")
    for i in range(34):
        x = rng.randrange(1920)
        y = rng.randrange(585, 722)
        c = rng.choice(["#474767", "#78545c", "#3e485b", "#a86053"])
        pen.rounded_rectangle((x - 39, y, x + 39, y + 164), 25, c)
        pen.ellipse((x - 48, y - 65, x + 48, y + 24), c)
    return im


def yard(s):
    place = YARD if s.fx == "real" else s.place
    bg = campus(place)
    if s.fx in ("morning7", "crowd7", "erase"):
        plate = Image.new("RGB", (960, 540), "#e8c08f")
        plate.paste(bg.resize((960, 428)), (0, 0))
        return plate.filter(ImageFilter.GaussianBlur(1.05))
    if s.fx in ("blind", "without", "notice7", "alone", "half7"):
        # A wide plate keeps stall names above the crowd.
        return bg.resize((960, 540)).filter(ImageFilter.GaussianBlur(1.05))
    n = int(s.name[-2:])
    span = 690 + 211 * (n % 3)
    left = (413 * n) % (1920 - span)
    y = (247 * n) % 406
    return bg.resize((960, 540), box=(left, y, left + span, y + span * 9 / 16)).filter(
        ImageFilter.GaussianBlur(10 if place == YARD else 7)
    )


def props(actors, s):
    f = s.fx
    if f in ("closed", "wait7"):
        handset(actors[Y])
    if M in actors and s.place == YARD:
        a = actors[M]
        for j in (-1, 1):
            box(
                a,
                "肩ひも",
                "46aea8",
                (0.245 * j, -0.252, 1.935),
                (0.094, 0.062, 0.503),
                0.02,
                -j * 11,
            )
        box(a, "エプロン", "46aea8", (0, -0.335, 1.484), (0.841, 0.091, 0.913), 0.045)
        box(a, "縁", "d9ffef", (0, -0.388, 1.883), (0.816, 0.021, 0.052))
        box(a, "ポケット", "9fe3cf", (0, -0.401, 1.437), (0.489, 0.024, 0.257), 0.018)
        puff(a, "飾り", "faca56", (0, -0.426, 1.46), (0.105, 0.051, 0.105))
    if KUJO in actors:
        a = actors[KUJO]
        head = a["face_mesh"].parent
        for j in (-1, 1):
            puff(
                head,
                "耳",
                "fd756b" if f in ("flush7", "ear", "without") else "ffccac",
                (0.692 * j, -0.179, -0.243),
                (0.197, 0.174, 0.237),
            )
    if s.place != BENCH or f == "real":
        return
    seated = f in ("alone", "like", "face7", "share", "half7")
    if seated:
        # 靴は元のメッシュを残し、ひざの下へ移す。
        for key, a in actors.items():
            if key == Y or f == "half7":
                for side in ("R", "L"):
                    leg = a["leg." + side]
                    for o in leg.children:
                        if o.name.startswith("trousers"):
                            o.hide_render = True
                        else:
                            o.location.y -= 0.518
                            o.location.z += 0.54
                    color = SPECS[key]["bottom"]
                    puff(leg, "ひざ", color, (0, -0.26, 0), (0.313, 0.814, 0.31), 0.51)
                    puff(
                        leg,
                        "すね",
                        color,
                        (0, -0.518, -0.261),
                        (0.298, 0.33, 0.628),
                        0.41,
                    )
    for i in range(3):
        box(
            None,
            "背もたれ",
            "b07149",
            (0, 0.545, 1.11 + 0.238 * i),
            (5.82, 0.11, 0.201),
            0.032,
        )
        box(
            None,
            "座面",
            "da9155",
            (0, 0.32 - 0.32 * i, 0.525 if seated else 0.779),
            (5.82, 0.307, 0.109),
            0.023,
        )
    for j in (-1, 1):
        box(
            None,
            "脚",
            "3d6568",
            (j * 2.45, 0.13, 0.27 if seated else 0.395),
            (0.164, 0.68, 0.54 if seated else 0.797),
        )
        box(None, "枠", "3d6568", (j * 2.45, 0.625, 1.04), (0.134, 0.14, 1.49))
    for key, a in actors.items():
        if key != B and f not in ("bite", "half7"):
            continue
        tray = link("やきそば", a, (0, 0, 0))
        a["tray"] = tray
        box(tray, "パック", "fef4e8", (0, 0, 0), (0.842, 0.523, 0.151), 0.041)
        box(tray, "ふち", "fffcf7", (0, 0, 0.066), (0.892, 0.566, 0.061), 0.026)
        for i in range(16):
            puff(
                tray,
                "麺",
                "b56625" if i % 2 else "d88c38",
                ((i - 7.5) * 0.046, 0.024 * sin(i), 0.093),
                (0.116, 0.371, 0.152 + 0.054 * sin(i)),
                tilt=i * 29,
            )
        for i in range(23):
            puff(
                tray,
                "具",
                ("61974b", "9ac364", "e25344")[i % 3],
                (0.298 * sin(i * 8), 0.148 * cos(i * 4), 0.177),
                (0.086, 0.062, 0.038),
                tilt=i * 37,
            )
        sticks = link("箸", a, (0, 0, 0))
        a["sticks"] = sticks
        for j in (-1, 1):
            beam(
                sticks,
                (-0.352, 0, 0.23 + 0.041 * j),
                (0.184, 0, -0.03 + 0.013 * j),
                0.028,
                "f8d496",
            )
        for i in range(3):
            puff(
                sticks,
                "麺",
                "da8b43",
                (0.175 + 0.028 * i, 0, -0.113),
                (0.029, 0.027, 0.207 + 0.051 * sin(i)),
                tilt=6 * i,
            )


def meal(a, key, f, t, u):
    offer = ease((u - 0.08) / 0.77) if f == "share" else 0
    k = 0.5 + 0.5 * cos(t * 4) if f in ("bite", "half7", "noodles", "daichi") else 0.18
    x = 0.073 - 0.85 * offer
    z = 1.79 - 0.24 * offer + 0.06 * k
    a["tray"].location = (x, -0.71, z)
    a["tray"].rotation_euler.x = rad(14)
    reach(a, "L", (x + 0.35, -0.684, z - 0.027))
    a["sticks"].location = (-0.33 + 0.13 * k, -0.69, 1.98 + 0.41 * k)
    reach(a, "R", (-0.53 + 0.13 * k, -0.685, 2.08 + 0.41 * k))
