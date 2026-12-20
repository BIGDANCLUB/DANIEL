"""python3 shorts/naro/design/make_sheet_v4.py [--only taste_v4] [--force] [--fast]"""

import argparse
import tempfile
from math import radians
from pathlib import Path

import make_sheet_v3 as v3
from make_sheet import HERE, camera, cast, label, render, setup
from PIL import Image, ImageDraw

from sets import build_classroom

OUT = HERE / "v4"
MODEL = "madoka_c4"
NAMES = (
    "taste_v4",
    "before_after",
    "madoka_v4_full",
    "madoka_v4_turn",
    "madoka_v4_faces",
    "hook_v4",
    "cast_v4",
)


def full(scene, path):
    v3.daylight(scene)
    camera((0, -10, 2.67), (0, 0, 1.74), 51, False)
    room = build_classroom()
    room.rotation_euler.z = radians(12)
    room.location = (1.064, 0.55, 0)
    girl = cast(MODEL, "C", (0, 0, 0), 22, "smile")
    girl["head"].rotation_euler = (radians(-2), radians(-3), radians(-9))
    return v3.develop(render(scene, path))


def frame(name, path, fast):
    scene = setup("CYCLES", True)
    scene.cycles.samples = 2 if fast else 10 if name.startswith("taste") else 6
    if name == "taste_v4":
        return v3.close(scene, path, 0, model=MODEL)
    if name == "taste_C1":
        return v3.close(scene, path, 0)
    if name == "madoka_v4_full":
        return full(scene, path)
    if name == "madoka_v4_faces":
        return v3.faces(scene, path, model=MODEL)
    if name == "hook_v4":
        return v3.hook(scene, path, model=MODEL, breeze=0.67)
    return v3.lineup(scene, path, name, model=MODEL)


def comparison(folder, path, fast):
    # 左右同じ範囲を等倍で切り出す。単独実行時も旧版のファイルは書き換えない。
    sheet = Image.new("RGB", (1920, 1080))
    draw = ImageDraw.Draw(sheet)
    old = v3.OUT / "fast" if fast else v3.OUT
    for x, caption, source in [(0, "前", old / "taste_C1.png"), (960, "後", folder / "taste_v4.png")]:
        if source.exists():
            with Image.open(source) as img:
                tile = img.crop((390, 0, 1350, 1080))
        else:
            tile = frame(source.stem, path, fast).crop((390, 0, 1350, 1080))
        sheet.paste(tile, (x, 0))
        draw.rounded_rectangle((x + 42, 44, x + 164, 109), 32, "#fffbf3")
        label(draw, x + 103, 74, caption, 36, "#393847")
    draw.rectangle((957, 0, 962, 1079), "#fffbf3")
    return sheet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=NAMES)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--fast", action="store_true", help="Cycles 2 samples, write to v4/fast")
    args = parser.parse_args()
    folder = OUT / "fast" if args.fast else OUT
    folder.mkdir(exist_ok=True, parents=True)
    for name in [args.only] if args.only else NAMES:
        dest = folder / (name + ".png")
        if dest.exists() and not args.force:
            print("skip", dest.name)
            continue
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            path = Path(tmp) / "frame.png"
            if name == "before_after":
                img = comparison(folder, path, args.fast)
            else:
                img = frame(name, path, args.fast)
            img.save(path)
            path.replace(dest)
        print("saved", dest.name, flush=True)


if __name__ == "__main__":
    main()
