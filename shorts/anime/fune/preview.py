"""python3 preview.py [場面番号 | 場面名 | ship | sheet]。省略時は全場面と三方向図。"""

import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import film

OUT = film.HERE / "check"
SCENES = list(film.TL.frames())
ANGLES = {
    "side": film.view((1.48, 0, 11.6), 54, 0, 4, 72),
    "front": film.view((0, 0, 11), 34, 90, 5, 65),
    "quarter": film.view((1, 0, 10.5), 42, 62, 33, 58),
}


def grid(names, cols, w, filename):
    h = w * 16 // 9
    dx, dy = w + 8, h + 30
    sheet = Image.new("RGB", (cols * dx + 8, dy * ((len(names) + cols - 1) // cols) + 8), "#101820")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        path = OUT / (name + ".png")
        if path.exists():
            x, y = i % cols * dx + 8, i // cols * dy + 8
            with Image.open(path) as src:
                sheet.paste(src.resize((w, h), Image.Resampling.LANCZOS), (x, y))
            draw.text((x + 4, y + h + 6), name, fill="#f3deb9")
    sheet.save(OUT / filename)


def main(args):
    OUT.mkdir(exist_ok=True)
    for arg in args:
        if arg == "ship":
            for name, angle in ANGLES.items():
                film.build("s14_flag", angle)
                film.render(OUT, checks=True, portrait=name)
        elif arg != "sheet":
            film.build(SCENES[int(arg) - 1] if arg.isdigit() else arg)
            film.render(OUT, checks=True)
    if "sheet" in args or "ship" in args:
        grid(ANGLES, 3, 540, "ship.png")
    if args != ["ship"]:
        grid([name + "_" + v for name in SCENES for v in "abc"], 12, 180, "sheet.png")


if __name__ == "__main__":
    main(sys.argv[1:] or [*SCENES, "ship"])
