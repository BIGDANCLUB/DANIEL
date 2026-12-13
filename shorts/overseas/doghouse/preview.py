"""Make small review panels from the scene or from the encoded stream."""

from multiprocessing import Pool
import sys
from PIL import Image, ImageDraw
from film import WORK, render
from compose import decorate

V = WORK / "doghouse_v4"


def frame(t):
    im = render(t, 360, ss=1)
    decorate(im, t, 30)
    return im.resize((216, 384), Image.Resampling.LANCZOS)


def preview(ts, name="check", cols=6):
    ts = [round(t * 30) / 30 for t in ts]
    im = Image.new("RGB", (cols * 216, ((len(ts) + cols - 1) // cols) * 407), "#182137")
    with Pool(4) as pool:
        for i, photo in enumerate(pool.imap(frame, ts)):
            x, y = i % cols * 216, i // cols * 407
            im.paste(photo, (x, y))
            ImageDraw.Draw(im).text(
                (x + 4, y + 384), f"{ts[i]:.2f}", fill="white", font_size=16
            )
    im.save(V / (name + ".jpg"), quality=92)


if __name__ == "__main__":
    preview(
        list(map(float, sys.argv[1:]))
        or [
            0,
            1,
            1.75,
            2.2,
            2.38,
            2.56,
            2.78,
            2.98,
            3.1,
            3.23,
            3.41,
            3.57,
            3.74,
            3.9,
            4.05,
            4.25,
            4.4,
            4.58,
            4.8,
            5,
            5.5,
            6,
            7,
            8,
        ]
    )
