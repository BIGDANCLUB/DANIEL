"""python3 preview.py [場面番号 ... | faces | sheet]。sheet は一覧の再作成のみ。"""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
import film

OUT = Path(film.HERE) / "check"
CAST = ("herbal", "chief", "lady", "guard")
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
            film.build(SCENES[int(i) - 1])
            film.render(OUT, checks=True)

    if "faces" in args or "sheet" in args:
        sheet([f"{k}_{v}_a" for k in CAST for v in ("face", "full")], "portraits.png", 4, 432)
    if any(i != "faces" for i in args):
        sheet([f"{name}_{v}" for name in SCENES for v in "abc"], "sheet.png", 6, 234)


if __name__ == "__main__":
    main(sys.argv[1:] or [*range(1, len(SCENES) + 1), "faces"])
