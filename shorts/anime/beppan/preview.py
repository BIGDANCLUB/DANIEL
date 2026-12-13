"""python3 preview.py [番号（1から） | 場面名 | faces | sheet]。引数なしで全件。"""

import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import film

OUT = Path(film.HERE) / "check"
SCENES = list(film.TL.frames())
CAST = (
    "lead",
    "senior",
    "junior",
    "partner",
    "guard",
    "masked",
    "wife",
    "child",
    "plain",
    "trader",
    "local",
    "soldier",
)


def grid(names, cols, w, filename):
    h = w * 16 // 9
    dx, dy = w + 8, h + 28
    sheet = Image.new("RGB", (dx * cols + 8, dy * ((len(names) + cols - 1) // cols) + 8), "#101419")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        path = OUT / (name + ".png")
        if not path.exists():
            continue
        x, y = i % cols * dx + 8, i // cols * dy + 8
        with Image.open(path) as frame:
            sheet.paste(frame.convert("RGB").resize((w, h), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 4, y + h + 4), name, fill="#ead9bb")
    sheet.save(OUT / filename)


def main(args):
    OUT.mkdir(exist_ok=True)
    for arg in args:
        if arg == "faces":
            for k in CAST:
                for full in (False, True):
                    film.portrait(k, full)
                    film.render(OUT, checks=True)
        elif arg != "sheet":
            film.build(SCENES[int(arg) - 1] if arg.isdigit() else arg)
            film.render(OUT, checks=True)
    if "sheet" in args or "faces" in args:
        grid([f"{k}_{v}_a" for k in CAST for v in ("face", "full")], 6, 324, "people.png")
    if args != ["faces"]:
        grid([f"{s}_{v}" for s in SCENES for v in "abc"], 9, 216, "sheet.png")


if __name__ == "__main__":
    main(sys.argv[1:] or [*SCENES, "faces"])
