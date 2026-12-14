"""python3 preview.py [1..16 | 場面名 | mimic | sheet]。省略時は全部。"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import film

OUT = Path(film.HERE) / "check"
SCENES = list(film.TL.frames())


def grid(names, cols, w, filename):
    h = w * 16 // 9
    dx, dy = w + 8, h + 30
    sheet = Image.new("RGB", (dx * cols + 8, dy * ((len(names) + cols - 1) // cols) + 8), "#101419")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        path = OUT / (name + ".png")
        if not path.exists():
            continue
        x, y = i % cols * dx + 8, i // cols * dy + 8
        with Image.open(path) as frame:
            sheet.paste(frame.convert("RGB").resize((w, h), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 4, y + h + 6), name.removesuffix("_a") if cols == 2 else name, fill="#ead9bb")
    sheet.save(OUT / filename)


def main(args):
    OUT.mkdir(exist_ok=True)
    for arg in args:
        if arg == "mimic":
            for opened in (False, True):
                film.portrait(opened)
                film.render(OUT, checks=True)
        elif arg != "sheet":
            film.build(SCENES[int(arg) - 1] if arg.isdigit() else arg)
            film.render(OUT, checks=True)
    if "sheet" in args or "mimic" in args:
        grid(["closed_a", "open_a"], 2, 540, "mimic.png")
    if args != ["mimic"]:
        grid([s + "_" + v for s in SCENES for v in "abc"], 12, 180, "sheet.png")


if __name__ == "__main__":
    main(sys.argv[1:] or [*SCENES, "mimic"])
