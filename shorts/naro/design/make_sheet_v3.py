"""python3 shorts/naro/design/make_sheet_v3.py [--only taste_C1] [--force] [--fast]"""

import argparse
import tempfile
from math import radians
from pathlib import Path
from time import perf_counter

import bpy
import numpy as np
from make_sheet import (
    HERE,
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
from make_sheet_v2 import composite, sparkle
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from chars import FACES, SPECS, linear
from sets import build_classroom

OUT = HERE / "v3"
MODELS = ["madoka_c1", "madoka_c2", "madoka_c3"]
NAMES = [
    "taste_C1",
    "taste_C2",
    "taste_C3",
    "madoka_v3_compare",
    "madoka_C1_faces",
    "madoka_C1_turn",
    "cast_v3",
    "hook_v3",
]


def daylight(scene):
    scene.view_settings.exposure = -0.59
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*linear("fff6eb"), 1)
    bg.inputs[1].default_value = 0.49
    lamp((-4, -4, 6), 465, 5, "ffefdc")
    lamp((3, -4, 2), 193, 5, "f9eced")
    lamp((-3, 3.5, 5), 861, 3, "ffe5bf")
    lamp((4, 2, 4), 432, 3, "ffe6d2")
    sun = bpy.data.lights.new("afternoon", "SUN")
    sun.energy = 2.56
    sun.angle = radians(7)
    sun.color = linear("ffe3bc")
    ob = bpy.data.objects.new("afternoon", sun)
    bpy.context.collection.objects.link(ob)
    ob.rotation_euler = (radians(-61), 0, radians(24))


def develop(img):
    img = img.convert("RGB")
    halo = img.point(lambda v: max(0, v - 147)).filter(ImageFilter.GaussianBlur(21))
    img = ImageChops.screen(img, halo.point(lambda v: v * 0.498))
    img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(1.37)), 0.3)
    return Image.blend(img, Image.new("RGB", img.size, "#dab5a2"), 0.058)


def classroom(scene, path):
    room = build_classroom()
    room.rotation_euler.z = radians(17)
    room.location.x = 2.26
    # ピントの外にある教室は半解像度で撮る。人物と合わせる前にぼかす。
    samples = scene.cycles.samples
    scene.cycles.samples = min(4, samples)
    scene.render.resolution_percentage = 50
    bg = render(scene, path).convert("RGB").resize((1920, 1080), Image.Resampling.BICUBIC)
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    for ob in room.children_recursive:
        ob.hide_render = True
    return bg


def close(scene, path, index, *, model=None):
    daylight(scene)
    camera((0, -6, 2.965), (0.22, 0, 2.509), 45, False)
    bg = classroom(scene, path).filter(ImageFilter.GaussianBlur(7))
    m = cast(model or MODELS[index], "C", (0, 0, 0), 48, "smile")
    m["head"].rotation_euler = (radians(-5), radians(-4), radians(-26))
    m["arm.L"].rotation_euler.x = radians(-17)
    m["arm.L"].rotation_euler.y = radians(-28)
    m["arm.R"].rotation_euler.x = radians(1)
    return develop(composite(bg, render(scene, path)))


def lineup(scene, path, name, *, model=MODELS[0]):
    daylight(scene)
    turn = name.endswith("turn")
    compare = name.endswith("compare")
    people = MODELS if compare else [model] * 4 if turn else ["you_c", model, "daichi_c", "kujo_c"]
    labels = (
        ["C1", "C2", "C3"]
        if compare
        else ["正面", "ななめ", "横", "後ろ"]
        if turn
        else [SPECS[k]["name"] for k in people]
    )
    width = 8.09
    if turn:
        camera((0, -15, 1.781), (0, 0, 1.673), width)
    else:
        camera((0, -15, 3.29), (0, 0, 1.663), 36 * 15 / width, False)
        room = build_classroom()
        room.rotation_euler.z = radians(5)
        room.location.y = 0.55
    count = len(people)
    for i, k in enumerate(people):
        angle = [0, 44, 90, 180][i] if turn else [10, 0, -10][i] if compare else [17, -2, -7, -19][i]
        actor = cast(
            k,
            "C",
            ((i - (count - 1) / 2) * width / count, 0, 0),
            angle,
            "smile" if k.startswith("madoka") else "neutral",
        )
        if compare:
            actor["head"].rotation_euler.y = radians(-3)
    frame = render(scene, path)
    if turn:
        img = composite(Image.new("RGB", frame.size, "#eee8e0"), frame)
    else:
        img = develop(frame)
    d = ImageDraw.Draw(img)
    for i, caption in enumerate(labels):
        x = round(1920 * (i + 0.5) / count)
        d.rounded_rectangle((x - 114, 986, x + 114, 1046), 30, "#fffbf3")
        label(d, x, 1013, caption, 30, "#393847")
    return img


def faces(scene, path, *, model=MODELS[0]):
    daylight(scene)
    scene.render.resolution_y = 464
    camera((0, -15, 2.822), (0, 0, 2.687), 7.74)
    people = [cast(model, "C", ((i - 1.5) * 1.935, 0, 0)) for i in range(4)]
    sheet = Image.new("RGB", (1920, 1080), "#fffcf5")
    d = ImageDraw.Draw(sheet)
    for row in range(2):
        for i, actor in enumerate(people):
            set_face(actor, FACES[row * 4 + i])
        frame = render(scene, path)
        for i in range(4):
            x, y = 480 * i + 10, row * 540 + 9
            d.rounded_rectangle((x, y, x + 459, y + 463), 23, "#e6e5df")
            tile = frame.crop((480 * i + 10, 0, 480 * i + 470, 464))
            sheet.paste(tile, (x, y), tile)
            label(d, x + 230, y + 492, FACES[row * 4 + i], 28, "#484454")
    return sheet


def wind(group, drift, depth):
    """屋上の静止画用。根元を固定し、毛先に近いほど風で持ち上げる。"""
    for strand in group.children:
        verts = strand.data.vertices
        coords = np.empty(3 * len(verts), dtype=np.float32)
        verts.foreach_get("co", coords)
        xyz = coords.reshape(-1, 3)
        t = np.clip((-xyz[:, 2] - strand.location.z - 0.42) / 1.54, 0, 1)
        xyz[:, 0] -= drift * t ** 1.55
        xyz[:, 1] += depth * t
        xyz[:, 2] += 0.42 * drift * t ** 2
        verts.foreach_set("co", coords)
        strand.data.update()


def hook(scene, path, *, model=MODELS[0], breeze=1.0):
    scene.view_settings.exposure = -0.55
    cam = camera((0, -4.55, 2.27), (0, 0, 2.917), 36, False)
    lamp((-3, -5, 4), 386, 5, "ffe5e2")
    lamp((4, -3, 3), 192, 4, "ffd5c1")
    lamp((4, 3, 4.4), 1560, 2.3, "ffb763")
    lamp((-3, 2, 5.2), 713, 3, "ffcba2")
    fence()
    cast("you_c", "C", (2.16, 3.7, 0), -22, "surprised")
    sky = sunny_sky((1132, 442))
    sky = Image.blend(sky, sky.convert("L").convert("RGB"), 0.32)
    bg = composite(sky, render(scene, path)).filter(ImageFilter.GaussianBlur(4))
    for ob in list(scene.objects):
        if ob.type not in ("CAMERA", "LIGHT"):
            ob.hide_render = True
    girl = cast(model, "C", (-0.784, 0, 0), 58, "smile")
    girl["head"].rotation_euler = (radians(2), radians(-5), radians(-39))
    girl["arm.R"].rotation_euler.x = radians(8)

    for k in range(-3, 4):
        wind(girl[f"flow{k}"], (1.06 - 0.062 * k) * breeze, 0.27 * breeze)
    wind(girl["side-1"], 0.59 * breeze, -0.22 * breeze)
    gold_number(cam)
    img = composite(bg, render(scene, path))
    y, x = np.ogrid[:1080, :1920]
    glow = np.exp(-np.hypot(x - 1132, y - 442) / 247) * 161
    img.paste("#ffdc98", (0, 0, *img.size), Image.fromarray(glow.astype("uint8")))
    sparkle(img, [(283, 138, 27), (815, 91, 21), (799, 211, 14), (355, 239, 11)])
    return develop(img)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=NAMES)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--fast", action="store_true", help="Cycles 2 samples, write to v3/fast")
    args = parser.parse_args()
    folder = OUT / "fast" if args.fast else OUT
    folder.mkdir(exist_ok=True, parents=True)
    for name in [args.only] if args.only else NAMES:
        dest = folder / (name + ".png")
        if dest.exists() and not args.force:
            print("skip", dest.name)
            continue
        start = perf_counter()
        scene = setup("CYCLES", True)
        scene.cycles.samples = 2 if args.fast else 10 if name.startswith("taste") else 6
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            path = Path(tmp) / "frame.png"
            if name.startswith("taste"):
                img = close(scene, path, NAMES.index(name))
            elif name.endswith("faces"):
                img = faces(scene, path)
            elif name == "hook_v3":
                img = hook(scene, path)
            else:
                img = lineup(scene, path, name)
            img.save(path)
            path.replace(dest)
        print(f"{name} total {perf_counter() - start:.2f}s", flush=True)


if __name__ == "__main__":
    main()
