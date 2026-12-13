"""Preflight the new sequence and the opening before starting the full render."""

from finish_hm import *
from math import ceil


def frame(i):
    c = draw(i / 30, 540)
    captions(c, i, 30)
    return c.image.resize((243, 432), Image.Resampling.LANCZOS)


def preview(ids, path, cols):
    im = Image.new("RGB", (243 * cols, 460 * ceil(len(ids) / cols)), "#14213a")
    ink = ImageDraw.Draw(im)
    with get_context("fork").Pool(4) as pool:
        for j, tile in enumerate(pool.imap(frame, ids)):
            x, y = j % cols * 243, j // cols * 460
            im.paste(tile, (x, y))
            ink.text(
                (x + 7, y + 434),
                f"{ids[j]/30:.2f}s   {cue(ids[j]/30)[0]}",
                font_size=17,
            )
    im.save(path, quality=94)


if __name__ == "__main__":
    preview(
        range(ceil(st("emerge") * 30), ceil(st("spin") * 30), 15),
        OUT / "hm_wheel_sheet.jpg",
        5,
    )
    preview([0, 67, 94, 135, 164, 180, 1518, 1540], FINAL / "opening.jpg", 4)
