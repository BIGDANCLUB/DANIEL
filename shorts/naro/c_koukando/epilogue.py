"""後日談の演技。教室と屋上は第7章の正投影、冒頭は第1章のレンズ。"""

import json
from dataclasses import replace
from math import cos, pi, sin, tan
from math import radians as rad

import bpy
from chars import SPECS, _sculpt, box, link, puff

import finale_faces
from festival import NAMES, B, F, M, T, X, Y
from festival_faces import base
from finale import one, pair
from madoka import reach
from parts import BOY, DAY, MOM, ease
from parts.p01 import SHOTS
from parts.p08 import HOME

PLAN = {
    "good": one(Y, "smile", 19, 4.5, 2.53),
    "glance": one(MOM, "soft", -27, 5.55, 2.8),
    "extra": (1.85, 1.66, 0, []),
    "mother": one(MOM, "soft", -12, 4.2, 3.09),
    "how": one(Y, "shy", 7, 3.62, 2.76),
    "written": one(MOM, "beam", -6, 3.87, 3.13),
    "always": one(Y, "smile", 16, 5.32, 2.35),
}


def mom(a):
    from chars import material

    skin = "eeb599"
    for ob in a.children_recursive:
        if ob.name.startswith(("blouse", "sleeve")):
            ob.data.materials[0] = material("e6d3a6")
        elif ob.type == "MESH" and ob.name.startswith(("neck", "hand")):
            ob.data.materials[0] = material(skin)
    h = a["head"]
    hair = "493036"  # 第1〜2章の母と同じこげ茶（sets.mother）
    for ob in h.children:
        if ob.name.startswith("head"):
            ob.hide_render = True
        if ob.name.startswith(("hair", "bun")):
            ob.data.materials[0] = material(hair)
    p = link("母", h, (0, -0.139, 0.651))
    p.scale = (0.86, 1, 1.07)
    spec = dict(SPECS[Y], skin=skin, hair=hair, haircut="long")
    a["spec"] = json.dumps(spec)
    a["style"] = "C"
    _sculpt(a, p, spec)
    shader = a["face_mesh"].active_material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Strength"].default_value = 0.13
    for j in (-1, 1):
        puff(
            p,
            "こめかみ",
            hair,
            (j * 0.558, -0.33, 0.17),
            (0.23, 0.29, 0.81),
            tilt=-j * 18,
        )
        box(
            a,
            "肩ひも",
            "dc7967",
            (j * 0.296, -0.289, 2.206),
            (0.126, 0.105, 0.48),
            0.04,
            j * 14,
        )
    puff(p, "前髪", hair, (-0.21, -0.481, 0.327), (0.902, 0.326, 0.384), tilt=-24)
    puff(p, "前髪", hair, (0.387, -0.45, 0.306), (0.644, 0.319, 0.366), tilt=39)
    box(a, "胸当て", "dc7967", (0, -0.318, 1.823), (0.844, 0.13, 0.57), 0.06)
    box(a, "縁", "ffac8c", (0, -0.38, 2.07), (0.796, 0.026, 0.044))


def egg(p, x, y, z, burn=False):
    root = link("卵焼き", p, (x, y, z))
    box(root, "たまご", "ffbd31", (0, 0, 0), (0.293, 0.202, 0.174), 0.049)
    for i, c in enumerate(("fff28a", "e79119", "ffda44")):
        puff(
            root,
            "巻き目",
            c,
            (0, -0.1 - 0.004 * i, 0),
            (0.245 - 0.06 * i, 0.012, 0.133 - 0.034 * i),
            0.7,
        )
    if burn:
        for i in range(23):
            puff(
                root,
                "焦げ",
                ("7a361d", "b55915", "de8419")[i % 3],
                (
                    0.098 + 0.023 * sin(i * 7) - 0.063 * (i % 5) / 5,
                    -0.03 + 0.049 * cos(i * 2),
                    0.087,
                ),
                (0.034 + 0.025 * sin(i) ** 2, 0.037, 0.006 + 0.002 * (i % 2)),
            )
    return root


def breakfast():
    plate = link("朝食", None, (0, -0.7, 1.48))
    plate.rotation_euler.x = rad(22)
    puff(plate, "皿", "95e0ea", (0, 0, 0), (1.44, 1, 0.137))
    puff(plate, "白磁", "fffdfa", (0, 0, 0.022), (1.33, 0.93, 0.139))
    for i in range(2):
        egg(plate, -0.34 + 0.32 * i, 0, 0.17)
    extra = egg(plate, 0.31, 0, 0.17)
    for j in (-1, 1):
        box(
            extra,
            "菜箸",
            "9f4932",
            (0.155 * j, 0, 0.54),
            (0.028, 0.028, 1.12),
            0.009,
            j * 3,
        )
    return extra


def stage(s, dest, size):
    from film import prepare

    if s.place != HOME:
        return school_roof(s, dest, size)
    scene, cam, a, bg = prepare(
        replace(s, place=DAY, actor=MOM if s.actor == MOM else BOY), dest, size
    )
    if s.actor == MOM:
        mom(a)
    if s.fx in ("again", "empty"):
        return scene, cam, a, bg
    if s.fx == "extra":
        a.hide_render = True
        for o in a.children_recursive:
            o.hide_render = True
        cast = {"extra": breakfast()}
    else:
        cast = {MOM if s.actor == MOM else Y: a}
    return ready(scene, cam, cast, bg)


def ready(scene, cam, cast, bg):
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = (
        "FAST" if scene.render.resolution_x < 960 else "BALANCED"
    )
    for k, a in cast.items():
        if k != Y and not (k.startswith("mate") and len(cast) >= 10):
            continue
        for lock in a["head"].children_recursive:
            if lock.name.startswith("fringe"):
                for v in lock.data.vertices:
                    v.co.z += 0.13 * ease((-v.co.z - 0.29) / 0.48)
    cam.data.type = "ORTHO"
    cam.rotation_euler = (pi / 2, 0, 0)
    return scene, cam, cast, bg


def perform(s, actors, cam, t, u, animate):
    f = s.fx
    if f == "secret":
        u = min(1, t / (s.captions[0][1] + 0.49))
    if f == "howmany" or (f == "secret" and u == 1):
        t, u = 2.65, 1
    if f == "ice" and t > 0.5:
        t, u = 0.5, 0.2
    if f in ("again", "empty"):
        return animate(SHOTS[9 if f == "again" else 11], actors, cam, t, u)
    w, z, x, cast = PLAN[f]
    r = ease(u)
    w *= 1 - 0.067 * r
    track = {"crop": [23 + 29 * u, 18, 877]}
    if (f == "ice" and t >= 0.5) or (f in ("secret", "howmany") and u == 1):
        track["held"] = True
    if f == "extra":
        extra = actors["extra"]
        extra.location.z = 0.17 + 0.53 * (1 - ease((u - 0.08) * 2.1))
        for o in extra.children:
            if o.name.startswith("菜箸"):
                o.location.z = 0.54 + 1.1 * ease((u - 0.59) * 2.7)
    if s.place != HOME:
        w, z, x = direct(actors, f, t, u, track, w, z, x)
    cam.data.ortho_scale = w
    cam.location = (x, -16, z)
    if cast is ROOM:
        cam.rotation_euler.x = rad(82)
        cam.location.z = 3.08 + 16 * 0.14054
    if f == "tumble":
        cam.rotation_euler.x = rad(76)
        cam.location.z += 16 * tan(rad(14))
    for i, (key, px, angle, mood) in enumerate(cast):
        a = actors[key]
        phase = t * 2.7 + i
        a.location = (px, 0, 0.012 * sin(phase))
        a.rotation_euler = (0, 0, rad(angle))
        h = a["head"]
        h.rotation_euler = tuple(
            map(
                rad,
                (1.45 * sin(phase), 1.6 * cos(0.73 * phase), 2.4 * sin(0.84 * phase)),
            )
        )
        who = NAMES.get(key, key)
        opened = any(
            start <= t < end and role == who and int((t - start) * 8) % 2 == 0
            for start, end, role, _ in s.captions
        )
        blink = any(0 <= t - b - 0.13 * i < 0.11 for b in s.blinks)
        if f in ("secret", "howmany") and u == 1:
            opened = blink = False
        if s.place != HOME:
            action(s, actors, key, mood, t, u, i, opened, blink)
        elif key == MOM:
            if f == "glance":
                h.rotation_euler.z += rad(23 * ease(u * 2.6))
                h.rotation_euler.x += rad(9 * (1 - ease(u * 3)))
            else:
                h.rotation_euler.y += rad(-6 * ease(u * 2))
            mother_face(a, mood, opened, blink)
        else:
            if f == "how":
                h.rotation_euler.y += rad(8 * ease(u * 2))
                reach(a, "R", (-0.59, -0.24, 2.42))
            if f == "always":
                h.rotation_euler.x += rad(7 * sin(pi * u))
            finale_faces.apply(a, Y, mood, opened, blink)
    return track


def texture(a, name, draw):
    import numpy as np

    node = a["face_mesh"].active_material.node_tree.nodes["portrait"]
    tex = bpy.data.images.get(name)
    if tex is None:
        im = draw().convert("RGBA")
        tex = bpy.data.images.new(name, *im.size)
        tex.pixels.foreach_set((np.asarray(im, dtype=np.float32)[::-1] / 255).ravel())
    if node.image != tex:
        node.image = tex


def mother_face(a, mood, opened, blink):
    def draw():
        from chars import _chic_portrait

        style = "m_blink" if blink else "m_" + mood
        return _chic_portrait(
            json.loads(a["spec"]), style + ("_open" if opened else "")
        )

    texture(a, f"mother.{mood}.{opened}.{blink}", draw)


def startled(a, key, wide):
    """ピシッ以降。上がった丸い眉と、白目の中に小さく残る各人の虹彩。"""

    def draw():
        from chars import _arc, mix
        from PIL import Image, ImageDraw

        spec = SPECS[key]
        im = Image.new("RGB", (1600, 1600), "#" + spec.get("skin", "ffdbc1"))
        d = ImageDraw.Draw(im)
        ink = "#35232e"
        for sign in (-1, 1):
            x = 800 + sign * 254
            d.line(
                _arc((x - sign * 109, 881), (x, 779), (x + sign * 116, 903)),
                ink,
                15,
                joint="curve",
            )
            eye = (x - 160, 913, x + 160, 1191)
            d.ellipse(eye, "#fffdf9", ink, 8)
            d.arc(eye, 190, 350, ink, 17)
            if spec["haircut"] == "long":
                d.polygon(
                    [
                        (x + sign * dx, y)
                        for dx, y in ((122, 984), (188, 952), (145, 1012))
                    ],
                    ink,
                )
            x -= sign * 13
            d.ellipse((x - 66, 981, x + 66, 1125), "#" + spec["eyes"], ink, 9)
            d.ellipse(
                (x - 47, 1071, x + 47, 1115), "#" + mix(spec["eyes"], "ffdf98", 0.56)
            )
            d.ellipse((x - 34, 1010, x + 34, 1093), "#21192a")
            d.ellipse((x - 45, 1000, x - 8, 1037), "white")
            d.ellipse((x + 24, 1075, x + 40, 1091), "#fffce3")
        w, h = (119, 110) if wide else (88, 78)
        d.ellipse((800 - w, 1290 - h, 800 + w, 1290 + h), "#70253d", ink, 10)
        d.ellipse((800 - w * 0.68, 1290 + h * 0.2, 800 + w * 0.68, 1280 + h), "#ff8c92")
        return im

    texture(a, f"startled.{key}.{wide}", draw)


# 手前の二人の間からも、奥の列の反応が見えるように。
ROOM = [
    (Y, -0.99, 19, "smile"),
    (M, 0.89, -19, "bloom"),
    (B, -3.39, 24, "smile"),
    (F, 3.04, -39, "laugh"),
    (X, 4.87, 37, "smile"),
    ("mate2", -5.1, 42, "laugh"),
    ("mate3", -2.21, -32, "smile"),
    ("mate4", -0.13, 34, "laugh"),
    ("mate5", 2.04, 29, "smile"),
    ("mate6", 4, -22, "wonder"),
]
PLAN.update(
    {
        "approach": (13, 2.77, 0, ROOM),
        "quiet": one(Y, "surprise", 24, 4.41, 2.55),
        "invite": one(M, "bloom", -11, 3.92, 2.7),
        "ice": (12.36, 2.8, 0, ROOM),
        "eh": one(F, "wonder", 18, 3.93, 2.6),
        "snow": pair((X, "wonder"), ("mate3", "wonder"), 5.55, 2.57, 0.94, 16),
        "tumble": one(B, "spit", -24, 7.1, 1.57, 0.55),
        "when": one(B, "spit", -12, 4.1, 2.65),
        "betray": one(B, "despair", 5, 5.35, 2.45),
        "blind": one(Y, "shy", 17, 3.84, 2.71),
        "minus": pair((Y, "smile"), (B, "despair"), 6.43, 2.27, 1.25, 19),
        "thumb": one(B, "grin", -13, 4.23, 2.63),
        "enter": pair((Y, "neutral"), (T, "soft"), 8.6, 2.15, 1.29, 23),
        "praise": one(T, "soft", -15, 5.21, 2.91),
        "recall": pair((Y, "smile"), (T, "soft"), 6.35, 2.55, 1.24, 23),
        "chime": one(T, "soft", -7, 4.17, 3.12),
        "lost": one(Y, "surprise", 6, 4.7, 2.47),
        "giggle": one(M, "laugh", -17, 3.85, 2.74),
    }
)


def school_roof(s, dest, size):
    import sets
    from chars import build_character, linear
    from make_sheet import camera, lamp, setup
    from PIL import Image, ImageFilter

    from committee import lighting
    from parts.p08 import SKY
    from school import costume

    f = s.fx
    w, z, _, cast = PLAN[f]
    roof = s.place == SKY
    scene = setup("CYCLES", True)
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.cycles.samples = 2
    scene.view_settings.exposure = -0.53
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
        *linear("fff3ea"),
        1,
    )
    offset = (
        0
        if roof or cast is ROOM
        else 4.98
        if T in [c[0] for c in cast]
        else -3.9
        if cast[0][0] in (M, F, B)
        else 0.7
    )
    cam = camera((offset, -16, z), (offset, 0, z), w * 1.1)
    if cast is ROOM:
        cam.rotation_euler.x = rad(82)
        cam.location.z = 3.08 + 16 * 0.14054
    if f == "tumble":
        cam.rotation_euler.x = rad(76)
        cam.location.z = 1.4 + 16 * tan(rad(14))
        cam.data.ortho_scale = 8.6
    if roof:
        bg = roof_background(scene, cam, dest, size, s, w)
    else:
        sets.build_classroom()
        lamp((-4, 1.6, 6.5), 948, 3.5, "ffdeaa")
        lamp((3, -4, 5), 493, 5, "ffefee")
        lamp((-3, -4, 3), 181, 3, "d6efff")
        scene.render.filepath = str(dest / "room.png")
        bpy.ops.render.render(write_still=True)
        bg = Image.new("RGB", (960, 540), "#c5eafc")
        with Image.open(scene.render.filepath) as im:
            bg.paste(im, mask=im.getchannel("A"))
        bg = bg.filter(ImageFilter.GaussianBlur(1.8 if cast is ROOM else 4))
        for ob in scene.objects:
            if ob.type != "CAMERA":
                ob.hide_render = True
    lighting(s, 0)
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 1 if size[0] < 960 else 2
    scene.render.use_persistent_data = True
    actors = {
        k: costume(k) if k == T else build_character(SPECS[k], style="C")
        for k, *_ in cast
    }
    if roof:
        props(s, actors)
    elif f == "tumble":
        falling_seat(scene, actors[B])
    elif cast is ROOM or f in ("enter", "quiet", "lost"):
        for j, (_, px, *_) in enumerate(cast):
            if j == 1:
                continue
            if j >= 6:
                desk = link("奥の席", None, (px, 2.12, 0.94 + 0.14 * sin(7 * j)))
                desk.scale = (0.8,) * 3
                sets._desk(desk, 0, 0, rad((j - 7) * 8))

                continue
            if cast is ROOM:
                k = cast[j][0]
                a = actors[k]
                for side in ("R", "L"):
                    leg = a["leg." + side]
                    for ob in leg.children:
                        if ob.name.startswith(("leg", "trousers")):
                            ob.hide_render = True
                        else:
                            ob.location.y -= 0.452
                            ob.location.z += 0.41
                    color = SPECS[k]["bottom"]
                    puff(leg, "膝", color, (0, -0.25, 0), (0.298, 0.681, 0.28), 0.56)
                    puff(
                        leg,
                        "すね",
                        color,
                        (0, -0.452, -0.262),
                        (0.259, 0.292, 0.635),
                        0.54,
                    )
            desk = link("机", None, (px, -0.88, 0))
            sets._desk(desk, 0, 0, rad((j - 2) * 3))
    elif f == "thumb":
        hand = link("拳", actors[B], (-0.71, -0.72, 2.25))
        actors[B]["fist"] = hand
        skin = SPECS[B]["skin"]
        puff(hand, "親指", skin, (-0.046, 0, 0.161), (0.137, 0.155, 0.328), tilt=-14)
        for j in range(3):
            puff(
                hand,
                "指",
                skin,
                (0.043, -0.069, 0.088 - j * 0.084),
                (0.258, 0.154, 0.105),
                0.58,
            )
    return ready(scene, cam, actors, bg)


LANDING_X = 1.7


def falling_seat(scene, a):
    import sets

    # 手前の床板だけは人物と一緒に撮り、腰・手・靴の下に影を落とす。
    for ob in scene.objects:
        if ob.name.startswith("plank") and ob.location.y < 1.3:
            ob.hide_render = False
        if ob.name.startswith("underfloor"):
            ob.location.y = -6.8
            ob.hide_render = False
    group = link("大地の席", None, (0, -0.89, 0))
    sets._desk(group, 0, 0, 0)
    desk = group.children[0]
    pivot = link("椅子の左脚", group, (-0.393, 0.89, 0))
    a["chair"] = pivot
    for part in desk.children:
        if part.name.startswith(("seat", "back", "chair leg", "rail", "bolt")):
            part.parent = pivot
            part.location -= pivot.location
    desk.location.x = -0.53
    desk.rotation_euler.z = rad(-16)
    cloth = SPECS[B]["bottom"]
    puff(a, "腰", cloth, (0, 0, 1.245), (0.69, 0.48, 0.41), 0.64)
    for side in ("R", "L"):
        leg = a["leg." + side]
        knee = link("膝", leg, (0, 0, -0.54))
        a["knee." + side] = knee
        for ob in leg.children:
            if ob == knee:
                continue
            if ob.name.startswith("trousers"):
                ob.hide_render = True
            else:
                ob.parent = knee
                ob.location -= knee.location
        puff(leg, "太もも", cloth, (0, 0, -0.25), (0.32, 0.35, 0.78), 0.53)
        puff(knee, "すね", cloth, (0, 0, -0.21), (0.29, 0.32, 0.67), 0.52)


def tumble(a, t):
    from mathutils import Vector

    # 座面から横へ飛び出し、1秒の打音で腰を床に置く。反動は上体と脚だけ。
    slide = ease((t - 0.26) / 0.74)
    drop = min(1, max(0, (t - 0.55) / 0.45)) ** 2
    kick = sin(pi * slide)
    settle = ease((t - 1) / 0.36)
    hips = Vector((LANDING_X * slide, 0, 1.08 + 0.19 * kick - 0.88 * drop))
    lean = 23 * slide + 9 * kick - 16 * settle
    a.rotation_euler = (rad(-lean), 0, rad(-24 - 14 * slide))
    a.location = hips - a.rotation_euler.to_matrix() @ Vector((0, 0, 1.245 * a.scale.z))
    a["head"].rotation_euler.x += rad(-12 + lean * 0.55 + 11 * (drop - settle))
    a["head"].rotation_euler.y += rad(13 * kick - 6 * settle)
    a["chair"].rotation_euler.y = rad(-26 * sin(pi * ease((t - 0.34) / 0.8)))
    for j, side in [(-1, "R"), (1, "L")]:
        leg = a["leg." + side]
        thigh = 83 + 21 * slide + 13 * kick + j * 5 * kick
        leg.rotation_euler = (rad(lean - thigh), 0, rad(j * (6 + 11 * slide)))
        a["knee." + side].rotation_euler.x = rad(
            thigh - 70 * slide - (23 + j * 9) * kick - 6 * settle
        )
        flail = sin(pi * ease((t - 0.18) / 0.91))
        reach(
            a,
            side,
            (
                j * (0.74 + 0.32 * flail),
                -0.41 + 0.52 * slide,
                1.42 + (1.28 + j * 0.19) * flail - 0.24 * drop - 0.051 * settle,
            ),
        )


def direct(actors, f, t, u, track, w, z, x):
    if f == "ice":
        w *= 1 + 0.086 * (1 - ease(t * 5))
    if f == "tumble":
        follow = ease((t - 0.47) * 1.7)
        z += 0.14 * sin(pi * ease((t - 0.26) / 0.74)) - 0.45 * follow
        x += 0.39 * follow
        # 背景の床と手前の板を同じ倍率で追う。
        scale = 960 / 8.6
        track["crop"] = [
            480 + (x - 0.55 - w / 2) * scale,
            270 + ((1.4 - z) * cos(rad(14)) - w * 9 / 32) * scale,
            w * scale,
        ]
        track["impact"] = [
            0.5 + (LANDING_X - x) / w,
            0.5 + z * cos(rad(14)) * 16 / (9 * w),
        ]
    if f == "when":
        z -= 0.45
    if f == "betray":
        w -= 0.65 * ease(t * 3)
    if f == "quiet":
        z -= 0.4
    if f == "lost":
        z -= 0.37
    if f in ROOF_PLAN:
        return roof_camera(actors, f, t, u, track, w, z, x)
    return w, z, x


def action(s, actors, k, mood, t, u, i, opened, blink):
    from keepsake_faces import express
    from madoka import walk, wave
    from parts.p08 import SKY

    f = s.fx
    a = actors[k]
    h = a["head"]
    if s.place == SKY:
        return rooftop(s, actors, k, mood, t, u, i, opened, blink)
    if PLAN[f][-1] is ROOM:
        if i >= 6:
            a.location.y = 2.9
            a.scale = (0.78,) * 3
            a.location.z += 1.03 + 0.14 * sin(7 * i)
        elif k != M:
            a.location.z -= 0.39
        if f == "ice":
            r = ease((t - 0.026 * i) * 5)
            if i >= 2:
                a.rotation_euler.z = rad(
                    PLAN[f][-1][i][2] * (1 - r)
                    + (-1 if a.location.x > 0 else 1) * (15 + i % 4 * 6) * r
                )
                h.rotation_euler.y = rad((i % 3 - 1) * 9 * r)
                if i in (3, 5, 8):
                    reach(a, "R", (-0.54, -0.41, 1.4 + 0.84 * r))
            a.location.z -= 0.012 * sin(t * 2.7 + i)
            blink = False
            h.rotation_euler.x = h.rotation_euler.z = 0
            # さそった本人のまどかだけは、おどろかない。
            if t >= 0.21 and k != M:
                return startled(a, k, True)
        elif k == M:
            walk(a, t, 7, 1 - ease((u - 0.65) * 3))
            a.location.x += 0.55 * (1 - u)
            a.location.y += 2 * (1 - u)
            a.location.z += 0.54 * (1 - u)
            a.scale = (1 - 0.22 * (1 - u),) * 3
        else:
            h.rotation_euler.z += rad(8 * sin(t * 3 + i))
            h.rotation_euler.y += rad(6 * cos(t * 3 + i))
            if i in (2, 4, 6):
                reach(a, "L", (0.38, -0.49, 2 + 0.17 * sin(t * 5)))
            opened = i % 3 == 1 and sin(t * 5) > 0
    if f in ("quiet", "lost"):
        a.location.z -= 0.39
    if f == "invite":
        wave(a, t, 0.82 * (1 - ease(u * 2)))
        h.rotation_euler.y -= rad(7 * ease(u * 2))
    if f in ("eh", "snow", "when"):
        recoil = ease(t * 5) * (1 - 0.46 * ease((t - 0.24) * 2.4))
        side = 1 if i or f == "when" else -1
        a.rotation_euler.x = rad(-16 * recoil)
        a.rotation_euler.y = rad(side * 8 * recoil)
        a.location.x -= side * 0.18 * recoil
        a.location.z += 0.14 * recoil - (0.48 if f == "when" else 0)
        h.rotation_euler.x += rad(10 * recoil)
        h.rotation_euler.y += rad(side * 4 * recoil)
        for j, arm in [(-1, "R"), (1, "L")]:
            reach(a, arm, (j * 0.8, -0.57, 2.05 + (0.5 + j * side * 0.08) * recoil))
        return startled(a, k, opened or t < 0.32)
    if f == "tumble":
        tumble(a, t)
        return startled(a, k, t < 1.25)
    if f in ("betray", "minus") and k == B:
        a.location.z += 0.071 * sin(t * 15)
        h.rotation_euler.x -= rad(9)
        wave(a, t, 0.79)
        reach(a, "R", (-0.83, -0.22, 2.65))
    if f == "thumb":
        z = 2.24 - 0.92 * (1 - ease((u - 0.09) * 3.7))
        a["fist"].location.z = z
        reach(a, "R", (-0.71, -0.72, z))
        h.rotation_euler.y -= rad(6 * ease(u * 2))
    if k == T:
        if f == "enter":
            walk(a, t, 6, 1 - ease(u * 1.4))
            a.location.x += 1.66 * (1 - ease(u * 1.35))
        if f == "praise":
            h.rotation_euler.x += rad(11 * sin(pi * ease((u - 0.38) * 2.35)))
        if f == "recall":
            h.rotation_euler.x += rad(8 * ease((u - 0.5) * 3))
        if f == "chime":
            opened = 0.34 < t < 2.74 and cos((t - 0.71) * 23) > 0.03
        for j, side in [(-1, "R"), (1, "L")]:
            reach(a, side, (j * 0.49, -0.76, 1.86))
    if f == "giggle":
        reach(a, "R", (-0.13, -0.681, 2.31 + 0.05 * sin(12 * t)))
        a.location.z += 0.034 * sin(t * 13)
        h.rotation_euler.y += rad(8)
    if k == M:
        express(a["face_mesh"], NAMES[M], mood, opened, blink)
    elif k == B or k == T:

        def draw():
            if k == T:
                from PIL import ImageDraw

                im = base(T, "m_blink" if blink else "m_soft").copy()
                d = ImageDraw.Draw(im)
                d.rectangle((677, 1240, 923, 1360), "#ffdbc1")
                if opened:
                    d.ellipse((741, 1250, 859, 1332), "#77333c")
                else:
                    d.line((738, 1280, 800, 1288, 862, 1280), "#763b42", 11)
                return im
            if mood == "grin":
                return finale_faces.grin(opened, blink)
            if mood == "despair":
                from PIL import ImageDraw

                im = base(B, "m_blink").copy()
                pen = ImageDraw.Draw(im)
                for x in (513, 1087):
                    pen.rounded_rectangle((x - 25, 1098, x + 25, 1340), 22, "#85daf7")
                    pen.line((x - 9, 1120, x - 9, 1302), "white", 7)
                pen.ellipse((664, 1234, 936, 1432 if opened else 1370), "#622535")
                pen.ellipse((735, 1313, 865, 1354), "#fc8b93")
                return im
            return base(
                k,
                ("m_blink" if blink else "m_wonder" if mood == "spit" else "m_soft")
                + ("_open" if opened else ""),
            )

        texture(a, f"ep.{k}.{mood}.{opened}.{blink}", draw)
    else:
        finale_faces.apply(a, k, mood, opened, blink)


ROOF_PLAN = {}


def seated(width, height, angle=19, gap=0.91):
    return pair((Y, "smile"), (M, "bloom"), width, height, gap, angle)


ROOF_PLAN.update(
    {
        "lunch": seated(9.37, 1.84, 8),
        "charm": (1.65, 1.12, 2.145, []),
        "burnt": (1.71, 1.26, 0, []),
        "practice": one(M, "avert", -15, 4.43, 2.07),
        "taste": one(Y, "smile", 8, 4.7, 2),
        "yummy": seated(5.88, 1.98),
        "really": one(M, "wonder", -19, 3.88, 2.21),
        "cannot": one(Y, "smile", 21, 4.04, 2.14),
        "decide": seated(5.68, 2.13, 28),
        "stare": one(M, "wonder", -5, 3.86, 2.23, -0.12),
        "rosy": one(Y, "shy", 8, 3.43, 2.27, 0.17),
        "true": one(M, "laugh", -19, 4.13, 2.17),
        "know": seated(7.23, 1.84, 14),
        "ask": one(Y, "smile", 16, 3.83, 2.23),
        "simple": one(M, "soft", -12, 4.64, 2.05),
        "wind": seated(10.32, 2.36, 5),
        "hey": one(M, "soft", -24, 4.22, 2.11),
        "cheating": seated(5.52, 2.13, 17),
        "cough": one(Y, "cough", 6, 4.93, 2.06),
        "someday": seated(6.53, 1.87, 22),
        "download": (1.69, 1.31, 0, []),
        "odd": one(M, "wonder", -11, 4.73, 2.03),
        "pale": one(Y, "pale", 13, 3.76, 2.24),
        "display": seated(6.79, 1.92, 17),
        "huh": one(M, "dots", -6, 3.81, 2.24),
        "above": one(M, "awe", -22, 4.64, 2.08),
        "scarlet": one(M, "red", 3, 3.65, 2.27, 0),
        "panic": one(Y, "panic", 13, 4.59, 2.11),
        "hide": one(M, "red", -16, 4.85, 2.04),
        "peek": one(M, "red", -3, 3.55, 2.27, 0.06),
        "secret": one(M, "secret", -7, 3.78, 2.23, -0.09),
        "howmany": one(M, "secret", -7, 3.78, 2.23, -0.09),
        "another": seated(7.38, 2.24, 21),
        "ring": (1.96, 0.07, 0, []),
    }
)
PLAN.update(ROOF_PLAN)


def roof_background(scene, cam, dest, size, s, w):
    from make_sheet import fence, lamp
    from PIL import Image, ImageFilter

    from epilogue_fx import blue

    f = s.fx
    if f == "ring":
        return Image.new("RGB", (960, 540), "white")
    fence()
    lamp((-3, -5, 5), 510, 5, "fff4df")
    lamp((4, 2, 5), 730, 3, "cceeff")
    cam.data.ortho_scale = max(5.8, w * 1.2)
    cam.location.x = 0.9 if PLAN[f][2] < 0 else -1.15
    cam.location.z = 2.63 if w < 6 else 2.16
    box(None, "屋上", "c8d1cb", (0, 4, -0.41), (22, 1, 0.85))
    scene.render.filepath = str(dest / "fence.png")
    bpy.ops.render.render(write_still=True)
    with Image.open(scene.render.filepath) as im:
        fence_layer = im.convert("RGBA").filter(
            ImageFilter.GaussianBlur(1.4 if w > 7 else 7 if w < 4 else 4)
        )
    for ob in scene.objects:
        if ob.type != "CAMERA":
            ob.hide_render = True

    def view(t, u, track):
        shift = track.get("sky", 0)
        bg = blue(size, track["drift"], shift)
        left, top, span = track["crop"]
        rail = fence_layer.resize(
            size, box=(left, top, left + span, top + span * 9 / 16)
        )
        bg.paste(rail, (0, round(shift * size[1])), rail)
        return bg

    return view


def lunchbox(p, girl):
    b = link("弁当箱", p, (0, -0.69, 1.7))
    b.rotation_euler.x = rad(16)
    box(
        b,
        "塗り",
        "bd4f54" if girl else "2a6075",
        (0, 0, 0),
        (0.991, 0.588, 0.22),
        0.066,
    )
    box(
        b,
        "縁",
        "ffb787" if girl else "8dded2",
        (0, 0, 0.091),
        (0.996, 0.59, 0.056),
        0.026,
    )
    puff(b, "ご飯", "fff8e5", (-0.218, 0, 0.122), (0.45, 0.519, 0.189), 0.35)
    puff(b, "梅", "b93a42", (-0.22, 0, 0.213), (0.138, 0.128, 0.092))
    for i in range(17):
        puff(
            b,
            "ごま",
            "684534",
            (-0.226 + 0.171 * cos(i * 2.2), 0.16 * sin(i * 3.61), 0.21),
            (0.018, 0.027, 0.012),
        )
    for i in range(5):
        puff(b, "菜", "65a544", (0.12 + 0.06 * i, 0.124, 0.183), (0.193, 0.228, 0.14))
    puff(b, "トマト", "e93532", (0.134, 0.136, 0.232), (0.178, 0.175, 0.159))
    egg(b, 0.257, -0.113, 0.196, girl)
    return b


def props(s, actors):
    from make_sheet import lamp

    from festival_sets import beam
    from finale_sets import props as bench
    from keepsake_models import prop
    from madoka import handset
    from parts.p07 import BENCH

    f = s.fx
    if f == "burnt":
        for j in (-1, 1):
            puff(
                None,
                "指",
                SPECS[M]["skin"],
                (j * 0.499, -0.74, 1.16),
                (0.223, 0.25, 0.179),
            )
        tray = lunchbox(None, True)
        tray.location.z = 1.16
        tray.rotation_euler.x = rad(38)
    if f == "download":
        root = link("スマホ", None, (0, 0, 1.31))
        handset(root)
        actors["mobile"] = root["phone"]
        root.rotation_euler.z = pi
    if f in ("lunch", "charm", "know", "wind", "another", "ring"):
        star = actors["star"] = prop("worn")
        if f != "ring":
            bag = prop("bag")
            bag.location = (2.29, 0, 0.986)
            star.parent = bag
            beam(bag, (-0.26, -0.164, 0.445), (-0.212, -0.355, 0.324), 0.026, "b4865d")
    if f in ("huh", "above", "scarlet", "hide", "peek", "secret", "howmany", "another"):
        actors["glow"] = lamp((-0.72, -1.6, 4.12), 45, 1.6, "ffcb65", (0, 0, 2.12))
    if f in ("lunch", "know", "wind", "another", "charm"):
        bench({Y: actors[Y]} if Y in actors else {}, replace(s, place=BENCH, fx="like"))
        if M in actors:
            a = actors[M]
            for side in ("R", "L"):
                leg = a["leg." + side]
                for o in leg.children:
                    if o.name.startswith("leg"):
                        o.hide_render = True
                    else:
                        o.location.y -= 0.48
                        o.location.z += 0.54
                puff(
                    leg,
                    "膝",
                    SPECS[M]["skin"],
                    (0, -0.415, -0.081),
                    (0.23, 0.385, 0.343),
                )
            for o in a.children:
                if o.name.startswith("pleats"):
                    for v in o.data.vertices:
                        r = ease((1.35 - v.co.z) / 0.44)
                        v.co.y -= 0.27 * r
                        v.co.z += 0.29 * r
            box(
                a,
                "スカートの裾",
                SPECS[M]["bottom"],
                (0, -0.29, 1.18),
                (0.81, 0.71, 0.268),
                0.115,
            )
    if f in ("odd", "display"):
        handset(actors[M])
    if f in ("hide", "peek", "secret"):
        a = actors[M]
        for j in (-1, 1):
            palm = link("手のひら", a, (0, 0, 0))
            a[f"palm{j}"] = palm
            skin = SPECS[M]["skin"]
            puff(palm, "手のひら", skin, (0, 0, 0), (0.401, 0.188, 0.342))
            for i in range(4):
                a[f"finger{j}.{i}"] = puff(
                    palm,
                    "指",
                    skin,
                    ((i - 1.5) * 0.092 * j, 0, 0.238),
                    (0.109, 0.126, 0.389 - 0.052 * abs(i - 1)),
                    0.64,
                )
    if f in (
        "lunch",
        "practice",
        "taste",
        "yummy",
        "know",
        "wind",
        "cheating",
        "someday",
        "another",
    ):
        for k in (Y, M):
            if k not in actors:
                continue
            a = actors[k]
            lunchbox(a, k == M)
            sticks = link("はし", a, (0, 0, 0))
            a["sticks"] = sticks
            for j in (-1, 1):
                beam(
                    sticks,
                    (-0.72, 0, 0.234 + 0.052 * j),
                    (0, 0, 0.045 * j),
                    0.027,
                    "7d4034",
                )
            if k == Y and f in ("taste", "cheating"):
                a["bite"] = egg(sticks, 0, 0, 0, True)


def roof_camera(actors, f, t, u, track, w, z, x):
    if f == "stare":
        w -= 0.33 * ease(u)
        z += 0.047 * ease(u)
    if f == "howmany":
        w = PLAN[f][0] * 0.933
    if f == "another":
        r = ease((u - 0.18) / 0.8)
        z += 5.1 * r
        track["sky"] = 1.19 * r
    if f == "wind":
        w += 1.65 * ease(u)
        z += 0.36 * ease(u)
    track["drift"] = 0.33 if f == "howmany" else 0.27 + 0.06 * u
    if f in ("secret", "howmany"):
        track["crop"] = [23 + 29 * (1 if f == "howmany" else u), 18, 877]
    if "star" in actors:
        star = actors["star"]
        angle = rad(
            23 * sin(8 * t) * (0.95 * max(0, 1 - u) ** 3 if f == "ring" else 0.27)
        )
        star.rotation_euler.y = angle
        star.location = (
            (-0.22 if f != "ring" else 0) - 0.23 * sin(angle),
            -0.362,
            (0.353 if f != "ring" else 0.23) - 0.23 * cos(angle),
        )
    if f == "download":
        mobile = actors["mobile"]
        mobile.rotation_euler.y = rad(10 + 3 * sin(t * 33) * max(0, 1 - t))
        display = next(o for o in mobile.children if o.name.startswith("display"))
        display.active_material.node_tree.nodes["Principled BSDF"].inputs[
            "Emission Strength"
        ].default_value = 0.08 + 2 * ease((t - 0.25) * 8)
    if "glow" in actors:
        actors["glow"].data.energy = 44 * (ease(t * 2) if f == "huh" else 1)
    return w, z, x


def rooftop(s, actors, k, mood, t, u, i, opened, blink):
    from madoka import phone_pose

    f = s.fx
    a = actors[k]
    h = a["head"]
    a.location.z -= 0.54
    if k == M:
        for j in range(-3, 4):
            lock = a[f"flow{j}"]
            lock.rotation_euler.y = rad(
                (9 if f == "wind" else 5)
                + 5 * sin(4 * t + j * 0.38)
                + 2 * sin(7 * t + j)
            )
            lock.rotation_euler.x = rad(2 + 2 * sin(3 * t + j))
        for j in [-1, 1]:
            a[f"side{j}"].rotation_euler.y = rad(2 + 2.5 * sin(4 * t + j))
        if f in ("really", "hey", "cheating", "true", "odd"):
            h.rotation_euler.y -= rad((11 if f != "true" else -7) * ease(u * 2.2))
        if f in ("practice", "lunch"):
            h.rotation_euler.x += rad(7 * (1 - u))
        if f in ("odd", "display"):
            phone_pose(a, 0.85 + 0.053 * sin(4 * t))
            h.rotation_euler.x += rad(
                9 - (13 * ease((u - 0.54) * 2.2) if f == "display" else 0)
            )
        if f == "stare":
            h.rotation_euler.y += rad(5 * ease(u * 2))
            blink = False
        if f in ("huh", "above", "scarlet", "peek"):
            h.rotation_euler.x -= rad(8)
            blink = False
        if f == "scarlet":
            a.location.z += 0.051 * sin(pi * ease((t - 0.26) * 4))
            if t < 0.28:
                mood = "awe"
        if f == "howmany":
            h.rotation_euler.y -= rad(9)
        if "palm1" in a:
            cover = (
                ease(u * 2.32)
                if f == "hide"
                else 1 - ease(u * 2.46)
                if f == "secret"
                else 1
            )
            gap = ease((u - 0.19) * 3) if f == "peek" else 1 if f == "secret" else 0
            for j, side in ((1, "L"), (-1, "R")):
                palm = a[f"palm{j}"]
                palm.location = (j * (0.47 - 0.27 * cover), -0.771, 1.25 + 1.12 * cover)
                palm.rotation_euler.y = rad(j * (6 - 9 * gap))
                reach(a, side, palm.location)
                for n in range(4):
                    finger = a[f"finger{j}.{n}"]
                    direction = j * (1 if n >= 2 else -1)
                    finger.location.x = j * (n - 1.5) * 0.092 + direction * 0.079 * gap
                    finger.rotation_euler.y = rad(direction * gap * 26)
            if f == "hide":
                blink = u > 0.3
            if f == "peek":
                blink = 0.23 < u < 0.35
            if f == "secret":
                h.rotation_euler.y -= rad(9 * ease(u * 2))
                blink = 0.27 < u < 0.38
    else:
        if f in ("panic", "cough", "someday"):
            h.rotation_euler.x += rad(
                (12 if f == "cough" else 6) * sin(t * 18) * max(0, 1 - 1.3 * u)
            )
            if f == "panic":
                for j, side in ((1, "L"), (-1, "R")):
                    reach(a, side, (0.83 * j, -0.53, 2.21 + 0.18 * sin(t * 13 + j)))
            if f == "cough":
                reach(a, "L", (0.13, -0.696, 2.34))
        if f == "rosy":
            h.rotation_euler.x += rad(5 * ease(u * 2))
        if f == "someday":
            mood = "shy"
        if f == "display":
            mood = "pale"
    if "sticks" in a:
        reach(a, "L", (0.431, -0.68, 1.675))
        r = (
            ease((u - 0.08) * 2.17)
            if f == "taste"
            else ease((u - 0.52) * 2.3)
            if f == "cheating"
            else 0
        )
        if k == M:
            r = 0
        if "bite" in a:
            a["bite"].scale = (0.7 * (1 - ease((r - 0.85) * 7)),) * 3
            opened = 0.57 < r < 0.995 or (r > 0.995 and sin(12 * t) > 0.47)
        a["sticks"].rotation_euler.y = rad(-29 * r)
        a["sticks"].location = (-0.21 + 0.21 * r, -0.708, 2 + 0.39 * r)
        reach(a, "R", (-0.63 + 0.17 * r, -0.711, 2.14 + 0.17 * r))
    roof_face(a, k, mood, opened, blink, f, u)


def roof_face(a, k, mood, opened, blink, f, u):
    from chars import _arc
    from PIL import Image, ImageDraw, ImageFilter

    from keepsake_faces import artwork6

    if k == Y and mood not in ("shy", "pale", "panic", "cough"):
        return finale_faces.apply(a, k, mood, opened, blink)
    gold = f in ("above", "scarlet", "peek", "secret", "howmany", "another")
    blush = (
        round(5 * ease(u * 1.5))
        if f == "rosy"
        else 5
        if mood == "red" or f == "panic"
        else 2
        if mood in ("secret", "shy")
        else 0
    )

    if f == "peek":
        blush = 2 + round(3 * ease((u - 0.46) * 4))

    def draw():
        if k == Y:
            im = artwork6(
                BOY,
                "shy" if mood == "shy" else "surprise",
                opened or mood == "cough",
                blink,
            )
            eyes = base(
                Y,
                "m_blink"
                if blink or mood == "cough"
                else "m_soft"
                if mood == "shy"
                else "m_wonder",
            )
            im.paste(eyes.crop((300, 810, 1300, 1220)), (300, 810))
        else:
            im = artwork6(
                NAMES[M],
                {"secret": "bloom", "red": "wide"}.get(mood, mood),
                opened,
                blink,
            )
        if mood == "pale":
            mask = Image.new("L", im.size)
            ImageDraw.Draw(mask).rectangle((0, 0, 1600, 1090), 154)
            im.paste("#6c9bca", mask=mask.filter(ImageFilter.GaussianBlur(81)))
        if blush:
            mask = Image.new("L", im.size)
            for x in (484, 1116):
                ImageDraw.Draw(mask).ellipse(
                    (x - 208, 1168, x + 208, 1340), min(250, blush * 49)
                )
            im.paste("#ff3c59", mask=mask.filter(ImageFilter.GaussianBlur(57)))
        d = ImageDraw.Draw(im)
        if gold and not blink:
            for x in (552, 1048):
                for dx, y, r in ((24, 1084, 24), (-24, 1122, 10)):
                    d.ellipse((x + dx - r, y - r, x + dx + r, y + r), "#ffcb42")
                    d.ellipse(
                        (
                            x + dx - r * 0.58,
                            y - r * 0.61,
                            x + dx + r * 0.58,
                            y + r * 0.54,
                        ),
                        "#fffdd8",
                    )
        if mood == "secret" and not opened:
            d.rectangle((680, 1243, 920, 1381), "#ffe1ce")
            d.line(_arc((702, 1271), (818, 1383), (906, 1254)), "#763942", 13)
        return im

    texture(a, f"roof.{k}.{mood}.{opened}.{blink}.{gold}.{blush}", draw)
