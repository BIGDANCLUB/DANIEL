"""python3 shorts/naro/design/make_sheet.py [--only sheet_A] [--force]"""

import argparse
import sys
import tempfile
from math import cos, pi, radians, sin
from pathlib import Path
from time import perf_counter

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONT = HERE.parents[1] / "fonts/MPLUSRounded1c-ExtraBold.ttf"
sys.path.insert(0, str(HERE.parent))
from chars import (
    CAST,
    FACES,
    SPECS,
    box,
    build_character,
    linear,
    link,
    material,
    pose,
    set_face,
)


def camera(pos, target, width, ortho=True):
    data = bpy.data.cameras.new("Camera")
    obj = link("Camera", None, pos, data)
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        data.type = "ORTHO"
        data.ortho_scale = width
    else:
        data.lens = width
    bpy.context.scene.camera = obj
    return obj


def lamp(pos, power, size, color="ffffff", target=(0, 0, 1.7)):
    data = bpy.data.lights.new("softbox", "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    data.color = linear(color)
    obj = link("light", None, pos, data)
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return obj


def setup(engine, hook=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    r = scene.render
    r.engine = engine
    r.resolution_x = 1920
    r.resolution_y = 1080
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.compression = 15
    r.film_transparent = True
    r.threads_mode = "FIXED"
    r.threads = 4
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.49 if not hook else -0.2
    scene.cycles.samples = 5 if hook else 4
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.use_adaptive_sampling = False
    scene.eevee.taa_render_samples = 6
    world = bpy.data.worlds.new("sky")
    scene.world = world
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*linear("ffc5da" if hook else "eef2ff"), 1)
    bg.inputs[1].default_value = 0.47 if hook else 0.6
    if not hook:
        lamp((-3, -5, 7), 495, 5, "fff0df")
        lamp((4, -4, 4), 225, 5, "e2f0ff")
        lamp((1, 3, 6), 535, 4, "fff2ce")
    return scene


def render(scene, path):
    scene.render.filepath = str(path)
    start = perf_counter()
    bpy.ops.render.render(write_still=True)
    print(f"render {perf_counter() - start:.2f}s", flush=True)
    with Image.open(path) as im:
        return im.convert("RGBA")


def cast(person, style, pos, yaw=0, expression="neutral", action="stand", *, legacy=True):
    obj = build_character(SPECS[person], style, legacy=legacy)
    obj.location = pos
    obj.rotation_euler.z = radians(yaw)
    if expression != "neutral":
        set_face(obj, expression)
    pose(obj, action)
    return obj


def group(style, turn=False):
    camera((0, -16, 3.27), (0, 0, 1.64), 7.8)
    floor = material("9abdbc")
    shader = floor.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = (*linear("e0faf5"), 1)
    shader.inputs["Emission Strength"].default_value = 0.78
    box(None, "floor", floor, (0, 0, -0.055), (200, 200, 0.11), 0)
    for i, person in enumerate(CAST):
        yaw = ([0, 40, 90, 180] if turn else [13, -10, -11, -16])[i]
        cast("madoka" if turn else person, style, ((i - 1.5) * 1.894, 0, 0), yaw)


INK = "#324362"
ROSE = "#d1506c"


def label(draw, x, y, text, size, fill=INK, anchor="mm"):
    draw.text((x, y), text, font=ImageFont.truetype(str(FONT), size), fill=fill, anchor=anchor)


def header(image, style, title):
    d = ImageDraw.Draw(image)
    color = "#337484" if style == "A" else "#9064a4"
    d.rounded_rectangle((48, 28, 281, 89), 31, fill=color)
    label(d, 164, 56, style + ("　かっちり" if style == "A" else "　ぷにっと"), 32, "white")
    label(d, 309, 55, title, 37, anchor="lm")
    label(d, 1865, 56, "なろう系もしも", 30, color, "rm")
    return image


def lineup(scene, path, style, turn):
    group(style, turn)
    image = render(scene, path).convert("RGB")
    d = ImageDraw.Draw(image)
    names = ["正面", "ななめ", "横", "後ろ"] if turn else [SPECS[key]["name"] for key in CAST]
    for i, name in enumerate(names):
        x = round(960 + (i - 1.5) * 1.894 * 1920 / 7.8)
        color = ROSE if not turn and i == 1 else INK
        label(d, x, 1007, name, 36, color)
        d.rounded_rectangle((x - 22, 1045, x + 22, 1051), 3, color)
    return header(image, style, "白雪まどか　／　四方向" if turn else "キャラクター")


def expressions(scene, path, style, person):
    image = Image.new("RGB", (1920, 1080), "#fffaf4")
    d = ImageDraw.Draw(image)
    scene.render.resolution_y = 466
    camera((0, -15, 2.65), (0, 0, 2.55), 6.48)
    actors = [cast(person, style, ((i - 1) * 2.16 + 0.067, 0, 0)) for i in range(3)]
    for row in range(2):
        for i, actor in enumerate(actors):
            set_face(actor, FACES[3 * row + i])
        faces = render(scene, path)
        for i in range(3):
            n = 3 * row + i
            x, y = i * 620 + 40, 110 + row * 486
            d.rounded_rectangle((x, y, x + 599, y + 465), 30, "#ffe5df" if person == "madoka" else "#e0ecf6")
            part = faces.crop((i * 640 + 20, 0, i * 640 + 620, 466))
            image.paste(part, (x, y), part)
            text = ["通常", "笑顔", "驚き", "照れ", "悲しみ", "怒り"][n]
            label(d, x + 20, y + 32, text, 26, ROSE if person == "madoka" else INK, "lm")
    return header(image, style, SPECS[person]["name"] + "　／　表情")


def fence():
    # 菱形の網と支柱を屋上の縁に沿わせる
    iron = "524967"
    rail = link("fence", None, (0, 4.8, 0))
    rail.rotation_euler.z = radians(-12)
    for z in [0.4, 3.69]:
        box(rail, "bar", iron, (0, 0, z), (15, 0.085, 0.084), 0.015)
    box(rail, "parapet", "86768a", (0, 0, 0.16), (15, 0.41, 0.45), 0.042)
    for i in range(-3, 4):
        x = 2.28 * i + 1.08
        box(rail, "post", iron, (x, 0, 2), (0.09, 0.12, 3.58), 0.02)
        for z in [0.54, 3.52, 3.79]:
            box(rail, "cap", "756580", (x, 0, z), (0.126, 0.16, 0.093), 0.015)
    net = bpy.data.curves.new("wire", "CURVE")
    net.dimensions = "3D"
    net.bevel_depth = 0.005
    net.bevel_resolution = 0
    net.materials.append(material("77647c"))
    for sg in [-1, 1]:
        for i in range(-25, 26):
            x = i * 0.411
            wire = net.splines.new("POLY")
            wire.points.add(1)
            wire.points[0].co = (x, 0, 0.42, 1)
            wire.points[1].co = (x + sg * 2.64, 0, 3.69, 1)
    link("mesh", rail, (0, 0, 0), net)
    box(None, "roof", "8a7885", (0, 0, -0.056), (18, 13, 0.11))


def sunny_sky(sun=(1695, 520)):
    import random

    import numpy as np

    rand = random.Random(748)
    # 夕空、雲のちぎれた帯、遠景の校舎
    y, x = np.mgrid[:1080, :1920]
    stops = [
        (0, (91, 68, 154)),
        (317, (211, 112, 166)),
        (580, (255, 156, 105)),
        (804, (255, 223, 145)),
        (1080, (254, 173, 125)),
    ]
    sky = np.stack([np.interp(y, [z for z, c in stops], [c[i] for z, c in stops]) for i in range(3)], axis=-1)
    dist = ((x - sun[0]) ** 2 + (y - sun[1]) ** 2) ** 0.5
    sky += np.exp(-dist[:, :, None] / 252) * [115, 123, 54]
    sky[dist < 92] = (255, 255, 215)
    image = Image.fromarray(np.uint8(np.minimum(sky, 255)))
    d = ImageDraw.Draw(image, "RGBA")
    for i in range(27):
        a = rand.randrange(-150, 1980)
        b = rand.randrange(80, 650)
        length = rand.randint(120, 640)
        h = rand.randint(8, 46)
        for j in range(9):
            left = a + j * length / 12
            top = b - h * rand.uniform(0.1, 1)
            d.ellipse((left, top, left + length * 0.34, b), (255, 186, 152, 68))
        d.ellipse((a - 36, b - 7, a + length * 1.12, b + 1), (255, 219, 129, 139))
    for i in range(2):
        a = 0
        while a < 1920:
            w = rand.randint(38, 155)
            b = rand.randint(646, 852) + i * 116
            color = ["#d58183", "#a1647a"][i]
            d.rectangle((a, b, a + w, 1080), color)
            d.rectangle((a + 8, b - 17, a + w * 0.42, b), color)
            for xx in range(a + 8, a + w - 6, 18):
                for yy in range(b + 12, 1080, 25):
                    if rand.random() > 0.67:
                        d.rectangle((xx, yy, xx + 7, yy + 12), "#ffd38b")
            a += w
    return image.filter(ImageFilter.GaussianBlur(3))


def gold_number(cam):
    font = bpy.data.fonts.load(str(FONT))
    for i, (col, strength, depth, rim) in enumerate(
        [("ce5217", 0.42, 0.055, 0.038), ("ffb613", 1.35, 0.029, 0.024), ("fff3ac", 2.15, 0.016, 0.005)]
    ):
        data = bpy.data.curves.new("score", "FONT")
        data.body = "100"
        data.font = font
        data.size = 0.646
        data.align_x = "CENTER"
        data.align_y = "CENTER"
        data.extrude = depth
        data.bevel_depth = rim
        data.bevel_resolution = 4
        obj = link("score", cam, (-0.89, 0.936, -4.54 + 0.053 * i), data)
        obj.rotation_euler.z = radians(4)
        mat = material(col).copy()
        bs = mat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Color"].default_value = (*linear(col), 1)
        bs.inputs["Emission Strength"].default_value = strength
        data.materials.append(mat)
        obj.visible_shadow = False


def rooftop(scene, path, style):
    cam = camera((0, -4.5, 2.01), (0, 0, 2.56), 36, False)
    girl = cast("madoka", style, (-0.76, 0, 0), 67)
    girl["head"].rotation_euler = (radians(4), radians(-5), radians(-73))
    for i in range(-3, 4):
        girl["flow" + str(i)].rotation_euler = (radians(12), radians(17 - 2 * i), 0)
    for i in [-1, 1]:
        girl["side" + str(i)].rotation_euler.y = radians(15 if i < 0 else -3)
    cast("you", style, (1.72, 2.45, 0), -23, "surprised", "surprised")
    fence()
    lamp((-3, -5, 4), 425, 5, "ffe0cf")
    lamp((4, -3, 3), 245, 4, "ffc4b3")
    lamp((4, 3, 4.6), 1270, 2.6, "ff973a")
    lamp((-3, 2, 5.2), 655, 3, "ffbb93")
    gold_number(cam)
    frame = render(scene, path)
    image = Image.alpha_composite(sunny_sky().convert("RGBA"), frame).convert("RGB")
    # 金字のハイライトからにじみを作る
    mask = Image.new("L", image.size)
    bounds = (140, 0, 1030, 265)
    mask.paste(image.crop(bounds).convert("L").point(lambda v: 255 if v > 241 else 0), bounds)
    for radius in [52, 17]:
        image.paste(
            "#ffdb61",
            (0, 0, 1920, 1080),
            mask.filter(ImageFilter.GaussianBlur(radius)).point(
                lambda v: min(126, v * 1.45) if v < 110 else (255 - v) * 0.62
            ),
        )
    twinkle = Image.new("L", image.size)
    pen = ImageDraw.Draw(twinkle)
    for x, y, r in [
        (294, 143, 31),
        (823, 87, 26),
        (789, 220, 14),
        (342, 235, 15),
        (880, 165, 11),
        (235, 176, 9),
    ]:
        pen.polygon(
            [
                (
                    x + r * sin(a * pi / 4) * (0.24 if a % 2 else 0.71),
                    y + r * cos(a * pi / 4) * (0.24 if a % 2 else 1),
                )
                for a in range(8)
            ],
            255,
        )
    image.paste("#ffcf43", (0, 0, 1920, 1080), twinkle.filter(ImageFilter.GaussianBlur(7)))
    image.paste("#fffee5", (0, 0, 1920, 1080), twinkle.filter(ImageFilter.GaussianBlur(0.7)))
    return image


NAMES = [
    f"{subject}_{style}"
    for style in ("A", "B")
    for subject in ("sheet", "turn_madoka", "faces_madoka", "faces_you", "hook_test")
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=NAMES)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--engine", choices=("CYCLES", "BLENDER_EEVEE"), default="CYCLES")
    args = parser.parse_args()
    for name in [args.only] if args.only else NAMES:
        dest = HERE / (name + ".png")
        if dest.exists() and not args.force:
            print("skip", dest.name)
            continue
        start = perf_counter()
        kind, style = name.rsplit("_", 1)
        scene = setup(args.engine, kind == "hook_test")
        with tempfile.TemporaryDirectory(dir=HERE) as temp:
            path = Path(temp) / "render.png"
            if kind.startswith("faces_"):
                image = expressions(scene, path, style, kind[6:])
            elif kind == "hook_test":
                image = rooftop(scene, path, style)
            else:
                image = lineup(scene, path, style, kind == "turn_madoka")
            image.save(path)
            path.replace(dest)
        print(f"{name} total {perf_counter() - start:.2f}s", flush=True)


if __name__ == "__main__":
    main()
