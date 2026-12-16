"""python3 preview.py [場面番号 | 場面名 | board | sheet]。引数なしで全場面の見本と三方向図。"""

import sys

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import film

OUT = film.HERE / "check"
SCENES = list(film.TL.frames())
VIEWS = ["top", "side", "bottom"]


def grid(names, cols, w, filename, crop=False):
    h = w * 16 // 9 if not crop else 420
    dx, dy = w + 8, h + 30
    sheet = Image.new("RGB", (cols * dx + 8, dy * ((len(names) + cols - 1) // cols) + 8), "#101820")
    draw = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        path = OUT / (name + ".png")
        if path.exists():
            x, y = i % cols * dx + 8, i // cols * dy + 8
            with Image.open(path) as src:
                im = src.resize((w, w * 16 // 9), Image.Resampling.LANCZOS)
                top = (im.height - h) // 2
                sheet.paste(im.crop((0, top, w, top + h)), (x, y))
            draw.text((x + 4, y + h + 6), name, fill="#f3deb9")
    sheet.save(OUT / filename)


def main(args):
    OUT.mkdir(exist_ok=True)
    for arg in args:
        if arg == "board":
            for angle in VIEWS:
                film.build("s13_done", angle)
                film.render(OUT, checks=True, portrait=angle)
        elif arg != "sheet":
            name = SCENES[int(arg) - 1] if arg.isdigit() else arg
            film.build(name)
            times = (55.5, 57.0, 58.0, 58.9) if name == "s13_done" else ()
            film.render(OUT, checks=True, times=times)
    if "sheet" in args or "board" in args:
        grid(VIEWS, 3, 540, "board.png", True)
    if args != ["board"]:
        grid([name + "_" + v for name in SCENES for v in "abc"], 6, 180, "sheet.png")


if __name__ == "__main__":
    main(sys.argv[1:] or [*SCENES, "board"])
