"""python3 preview.py [場面番号 ... | faces | sheet]。sheet は一覧の再作成のみ。"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
import film

OUT = Path(film.HERE) / "check"
CAST = ("herbal", "chief", "lady", "guard", "rival", "maid", "porter", "thief")
# 3コマだけでは抜ける動き。追加場面は sheet の上段で大きく見せる。
DETAILS = {"s09b_fire": (24, 60, 71, 91), "s10b_lot": (27, 92, 101, 114)}
DINING = {"s11_poison": (65, 73), "s12_taster": (9, 22, 37, 43), "s15_silver": (124, 139, 148)}
INSERTS = {**DETAILS, **DINING}
SCENES = list(film.TL.frames())


def grid(names, columns, width):
    from PIL import Image, ImageDraw

    height = width * 16 // 9
    rows = (len(names) + columns - 1) // columns
    dx, dy = width + 8, height + 32
    canvas = Image.new("RGB", (dx * columns + 8, dy * rows + 8), "#152334")
    draw = ImageDraw.Draw(canvas)
    for i, name in enumerate(names):
        path = OUT / (name + ".png")
        if not path.exists():
            continue
        x, y = i % columns * dx + 8, i // columns * dy + 8
        with Image.open(path) as frame:
            canvas.paste(frame.resize((width, height), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 3, y + height + 4), name, fill="#f6e7c6")
    return canvas


def scene_sheet():
    from PIL import Image

    details = grid([f"{s}_{f}" for s, frames in DETAILS.items() for f in frames], 4, 355)
    scenes = grid([f"{s}_{v}" for s in SCENES for v in "abc"], 6, 234)
    canvas = Image.new("RGB", (scenes.width, details.height + scenes.height))
    canvas.paste(details, (0, 0))
    canvas.paste(scenes, (0, details.height))
    canvas.save(OUT / "sheet.png")


def main(args):
    rendered = set()
    for i in args:
        if i == "faces":
            for kind in CAST:
                for full in (False, True):
                    film.portrait(kind, full)
                    film.render(OUT, checks=True)
        elif i != "sheet":
            name = SCENES[int(i) - 1]
            film.build(name)
            film.render(OUT, checks=True, inserts=INSERTS.get(name, ()))
            rendered.add(name)

    if "faces" in args or "sheet" in args:
        grid([f"{k}_{v}_a" for k in CAST for v in ("face", "full")], 4, 432).save(OUT / "portraits.png")
    if "sheet" in args or rendered.intersection(DINING):
        names = []
        for scene, keys in DINING.items():
            if scene == "s11_poison":
                keys = ("a", *keys, "c")
            elif scene == "s15_silver":
                keys = (*keys, "c")
            names.extend(f"{scene}_{key}" for key in keys)
        grid(names, 4, 324).save(OUT / "dining.png")
    if any(i != "faces" for i in args):
        scene_sheet()


if __name__ == "__main__":
    main(sys.argv[1:] or [*range(1, len(SCENES) + 1), "faces"])
