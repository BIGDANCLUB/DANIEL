"""python3 shorts/naro/design/make_sheet_v2.py [--only madoka_M1_close] [--force] [--fast]"""

import argparse
import random
import tempfile
from functools import partial
from math import cos, pi, radians, sin
from pathlib import Path
from time import perf_counter

import bpy
import numpy as np
from make_sheet import (
    HERE,
    INK,
    camera,
    cast,
    fence,
    gold_number,
    label,
    lamp,
    render,
    set_face,
    setup,
    sunny_sky,
)
from PIL import Image, ImageDraw, ImageFilter

from chars import CAST, FACES, SPECS, add_beauty_lights

cast_v2 = partial(cast, legacy=False)
OUT = HERE / "v2"
MODELS = ["madoka_M1", "madoka_M2", "madoka_M3"]
NAMES = [
    "madoka_compare",
    *(m + "_close" for m in MODELS),
    "madoka_M1_turn",
    "madoka_M1_faces",
    "cast_v2",
    "hook_v2",
]
COLORS = ["#bf4160", "#416a9e", "#9b496e"]


def studio(hook, quality, portrait):
    scene = setup("CYCLES", True)
    scene.cycles.samples = quality
    scene.view_settings.exposure = -0.48 if hook else -0.61
    bg = scene.world.node_tree.nodes["Background"]
    if not hook:
        bg.inputs[0].default_value = (1, 0.89, 0.94, 1)
        bg.inputs[1].default_value = 0.57
        if portrait:
            add_beauty_lights((0, 0, 2.41))
        else:
            lamp((-3, -6, 6), 680, 6, "fff3eb")
            lamp((4, -5, 3), 370, 6, "fff2ff")
            lamp((0, 4, 6), 875, 5, "ffe8d3")
    return scene


def gradient(top, bottom):
    line = Image.new("RGB", (1, 2))
    line.putdata([top, bottom])
    return line.resize((1920, 1080), Image.Resampling.BILINEAR)


def composite(bg, fg):
    bg.paste(fg, (0, 0), fg.getchannel("A"))
    return bg


def sparkle(img, items):
    mask = Image.new("L", img.size)
    d = ImageDraw.Draw(mask)
    for x, y, r in items:
        d.polygon(
            [
                (x + 0.66 * r * k * sin(a * pi / 4), y + r * k * cos(a * pi / 4))
                for a, k in enumerate([1, 0.21] * 4)
            ],
            255,
        )
    for color, r in [("#fff7ac", 6), ("#fffff6", 0.8)]:
        img.paste(color, (0, 0, *img.size), mask.filter(ImageFilter.GaussianBlur(r)))


def bokeh(index):
    palette = [
        ((141, 108, 170), (255, 179, 168)),
        ((69, 107, 168), (139, 226, 235)),
        ((92, 147, 156), (249, 182, 146)),
    ]
    bg = gradient(*palette[index])
    rng = random.Random(122)
    for blur, count in [(88, 22), (9, 45), (2, 78)]:
        layer = Image.new("RGBA", bg.size)
        pen = ImageDraw.Draw(layer)
        for _ in range(count):
            r = (
                rng.uniform(30, 390)
                if blur == 88
                else rng.uniform(4, 96)
                if blur == 9
                else rng.uniform(2, 24)
            )
            x, y = rng.randrange(1920), rng.randrange(1080)
            color = rng.choice([(255, 229, 193), (255, 245, 254), (255, 194, 208), (213, 242, 255)])
            pen.ellipse(
                (x - r, y - r, x + r, y + r),
                (*color, rng.randint(27, 114)),
                (*color, 118),
                width=3,
            )
        bg = Image.alpha_composite(
            bg.convert("RGBA"),
            layer.convert("RGBa").filter(ImageFilter.GaussianBlur(blur)).convert("RGBA"),
        ).convert("RGB")
    sparkle(
        bg,
        [
            (x, y, r)
            for x, y, r in [
                (152, 372, 32),
                (197, 318, 12),
                (443, 876, 24),
                (1593, 724, 41),
                (1654, 767, 13),
                (1749, 225, 19),
            ]
        ],
    )
    return bg


def close(scene, path, index):
    girl = cast_v2(MODELS[index].lower(), "B", (0, 0, 0), -25)
    girl["head"].rotation_euler = (radians(-3), radians([6, -5, 5][index]), radians(17))
    girl["side-1"].rotation_euler.y = radians(7)
    girl["side1"].rotation_euler.y = radians(-9)
    for i in range(-3, 4):
        girl[f"flow{i}"].rotation_euler.y = radians(-4 - 2 * i)
    camera((0, -5.6, 2.16), (0, 0, 2.682), 58, False)
    frame = render(scene, path)
    return composite(bokeh(index), frame)


def lineup(scene, path, name):
    compare = name == "madoka_compare"
    turn = name.endswith("turn")
    people = (
        [m.lower() for m in MODELS]
        if compare
        else ["madoka_m1"] * 4
        if turn
        else [CAST[0], "madoka_m1", *CAST[2:]]
    )
    names = (
        ["M1　王道", "M2　清楚", "M3　華やか"]
        if compare
        else ["正面", "ななめ", "横", "後ろ"]
        if turn
        else [SPECS[p]["name"] for p in people]
    )
    width = 8.56 if not compare else 8.17
    camera((0, -17, 2.95), (0, 0, 1.704), width)
    img = gradient((230, 231, 250), (255, 250, 243))
    draw = ImageDraw.Draw(img)
    count = len(people)
    for i, person in enumerate(people):
        yaw = -13 if compare else [0, 42, 90, 180][i] if turn else [13, -9, -9, -15][i]
        actor = cast_v2(person, "B", ((i - (count - 1) / 2) * width / count, 0, 0), yaw)
        if compare:
            actor["head"].rotation_euler.z = radians(8)
            actor["head"].rotation_euler.y = radians(3)
        x = round((i + 0.5) * 1920 / count)
        y = round(540 + 1.704 * 1920 / width)
        shadow = Image.new("L", img.size)
        ImageDraw.Draw(shadow).ellipse((x - 159, y - 18, x + 159, y + 18), 77)
        img.paste("#73608e", (0, 0, *img.size), shadow.filter(ImageFilter.GaussianBlur(15)))
        color = COLORS[i] if compare else INK
        label(draw, x, 1007, names[i], 40 if compare else 35, color)
        draw.rounded_rectangle((x - 26, 1046, x + 26, 1052), 3, color)
    label(
        draw,
        52,
        48,
        "白雪まどか" if compare else "M1　王道" if turn else "ぷにっと",
        31,
        INK,
        "lm",
    )
    return composite(img, render(scene, path))


def faces(scene, path):
    scene.render.resolution_y = 471
    camera((0, -15, 2.89), (0, 0, 2.824), 7.96)
    people = [cast_v2("madoka_m1", "B", ((i - 1.5) * 1.99, 0, 0)) for i in range(4)]
    image = Image.new("RGB", (1920, 1080), "#fffafa")
    d = ImageDraw.Draw(image)
    names = ["通常", "笑顔", "驚き", "照れ", "悲しみ", "怒り", "ウインク", "うるうる"]
    for row in range(2):
        for i, actor in enumerate(people):
            set_face(actor, FACES[row * 4 + i])
        frame = render(scene, path)
        for i in range(4):
            x, y = 480 * i + 10, 540 * row + 10
            d.rounded_rectangle((x, y, x + 459, y + 470), 29, "#f6e3eb")
            composite_part = frame.crop((480 * i + 10, 0, 480 * i + 470, 471))
            image.paste(composite_part, (x, y), composite_part)
            label(d, x + 230, y + 497, names[row * 4 + i], 28, COLORS[0])
    return image


def wind(lock, pitch, tilt):
    """このカット用の風。束を回し、頭皮側だけ元の位置に戻す。"""
    lock.rotation_euler = (radians(pitch), radians(tilt), 0)
    rotation = np.array(lock.rotation_euler.to_matrix())

    def bend(ob, offset):
        verts = ob.data.vertices
        xyz = np.empty(len(verts) * 3, dtype=np.float32)
        verts.foreach_get("co", xyz)
        xyz = xyz.reshape(-1, 3)
        t = np.clip((-xyz[:, 2] - offset[2] - 0.43) / 1.21, 0, 1)[:, None]
        weight = t * t * (3 - 2 * t)
        xyz[:] += ((xyz + offset) @ rotation - (xyz + offset)) * (1 - weight)
        verts.foreach_set("co", xyz.ravel())
        ob.data.update()
        for child in ob.children:
            bend(child, offset + np.array(child.location))

    bend(lock, np.zeros(3))


def rooftop(scene, path):
    cam = camera((0, -4.5, 2.29), (0, 0, 2.922), 36, False)
    cam.rotation_euler.rotate_axis("Z", radians(-3))
    lamp((-3, -5, 4), 404, 5, "ffe0e0")
    lamp((4, -3, 3), 221, 4, "ffc3b6")
    lamp((4, 3, 4.4), 1510, 2.3, "ff9d40")
    lamp((-3, 2, 5.2), 687, 3, "ffb48c")
    fence()
    cast_v2("you", "B", (2.014, 3.31, 0), -22, "surprised", "surprised")
    bg = composite(sunny_sky((1132, 423)), render(scene, path)).filter(ImageFilter.GaussianBlur(3.25))
    for ob in list(bpy.context.scene.objects):
        if ob.type not in ("CAMERA", "LIGHT"):
            ob.hide_render = True
    girl = cast_v2("madoka_m1", "B", (-0.73, 0, 0), 78)
    girl["head"].rotation_euler = (radians(7), radians(-4), radians(-64))
    for i in range(-3, 4):
        wind(girl[f"flow{i}"], 10, 32 - 2.2 * i)
    for sign in (-1, 1):
        wind(girl[f"side{sign}"], 0, 29 if sign < 0 else -6)
    gold_number(cam)
    img = composite(bg, render(scene, path))
    y, x = np.ogrid[:1080, :1920]
    glow = np.exp(-np.hypot(x - 1132, y - 423) / 264) * 171
    img.paste("#ffdd9e", (0, 0, *img.size), Image.fromarray(glow.astype("uint8")))
    mask = Image.new("L", img.size)
    area = (168, 0, 966, 254)
    mask.paste(img.crop(area).convert("L").point(lambda v: 255 if v > 231 else 0), area)
    for r in [59, 16]:
        img.paste(
            "#ffcd5b",
            (0, 0, *img.size),
            mask.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(130, v * 1.55, (255 - v) * 0.54)),
        )
    sparkle(
        img,
        [
            (303, 145, 32),
            (823, 87, 26),
            (771, 221, 14),
            (342, 235, 15),
            (880, 165, 11),
            (235, 176, 9),
        ],
    )
    rng = random.Random(674)
    for blur, count in [(2, 41), (11, 18)]:
        dust = Image.new("L", img.size)
        d = ImageDraw.Draw(dust)
        for _ in range(count):
            x, y = rng.randrange(1920), rng.randrange(1080)
            if 251 < x < 958 and 245 < y < 965:
                continue
            r = rng.uniform(0.7, 3) * blur
            d.ellipse((x - r, y - r, x + r, y + r), rng.randint(84, 213))
        img.paste("#fff6ae", (0, 0, *img.size), dust.filter(ImageFilter.GaussianBlur(blur)))
    return img


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=NAMES)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--fast", action="store_true", help="Cycles 2 samples, write to v2/fast")
    args = parser.parse_args()
    folder = OUT / "fast" if args.fast else OUT
    folder.mkdir(parents=True, exist_ok=True)
    for name in [args.only] if args.only else NAMES:
        dest = folder / (name + ".png")
        if dest.exists() and not args.force:
            print("skip", dest.name)
            continue
        start = perf_counter()
        scene = studio(
            name == "hook_v2",
            2 if args.fast else 9 if name.endswith("close") else 6,
            name.endswith("close"),
        )
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            path = Path(tmp) / "frame.png"
            if name.endswith("close"):
                img = close(scene, path, MODELS.index(name[:-6]))
            elif name.endswith("faces"):
                img = faces(scene, path)
            elif name == "hook_v2":
                img = rooftop(scene, path)
            else:
                img = lineup(scene, path, name)
            img.save(path)
            path.replace(dest)
        print(f"{name} total {perf_counter() - start:.2f}s", flush=True)


if __name__ == "__main__":
    main()
