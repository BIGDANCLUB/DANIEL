"""python3 preview.py [場面番号 ... | faces | sheet]。sheet は一覧の再作成のみ。"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
import film

OUT = Path(film.HERE) / "check"
CAST = ("herbal", "chief", "lady", "guard", "rival", "maid", "porter", "thief")
# 冒頭・中間・末尾だけでは抜ける滴下、さじの動きと銀の黒変。
INSERTS = {"s11_poison": (65, 73), "s12_taster": (9, 22, 37, 43), "s15_silver": (124, 139, 148)}
SCENES = list(film.TL.frames())


def sheet(names, dest, columns, width):
    """場面は左から冒頭・中間・末尾の3枚、人物は顔と全身の2枚を並べる。"""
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
    canvas.save(OUT / dest)


def main(args):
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

    if "faces" in args or "sheet" in args:
        sheet([f"{k}_{v}_a" for k in CAST for v in ("face", "full")], "portraits.png", 4, 432)
    if "sheet" in args or any(str(i) in ("11", "12", "15") for i in args):
        names = []
        for scene, keys in INSERTS.items():
            if scene == "s11_poison":
                keys = ("a", *keys, "c")
            elif scene == "s15_silver":
                keys = (*keys, "c")
            names.extend(f"{scene}_{key}" for key in keys)
        sheet(names, "dining.png", 4, 324)
    if any(i != "faces" for i in args):
        sheet([f"{name}_{v}" for name in SCENES for v in "abc"], "sheet.png", 6, 234)


if __name__ == "__main__":
    main(sys.argv[1:] or [*range(1, len(SCENES) + 1), "faces"])
