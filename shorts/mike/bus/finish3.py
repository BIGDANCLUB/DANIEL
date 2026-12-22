"""Postprocess the 24fps lighting tests. Input files stay intact for before/after comparisons."""

from reel import *
from overlay import captions, font, process
from stability import stabilize
from PIL import Image, ImageDraw
import numpy as np
import time

COMPARE = DIR / "compare"
COMPARE.mkdir(exist_ok=True, parents=True)


def read(n, k):
    with Image.open(source(n, k)) as im:
        assert im.size == (720, 1280)
        return np.asarray(im)


def still(n, j):
    return W / f"look3_{n}_{j+1:02}.jpg"


def finish(n):
    keys, run = indices(n)
    if not all(source(n, k).exists() for k in keys + run):
        return False
    fixed = {}
    if run:
        frames = [read(n, k) for k in run]
        tic = time.perf_counter()
        stable, stats = stabilize(frames)
        cost = time.perf_counter() - tic
        fixed = dict(zip(run, stable))
        c = Image.new("RGB", (6 * 276, 2 * 528), "#121925")
        d = ImageDraw.Draw(c)
        for i, k in enumerate(run):
            for row, a in enumerate((frames[i], stable[i])):
                pic = Image.fromarray(process(a, k / FPS, False, False))
                if row:
                    pic.save(COMPARE / f"{n}_{k:04}.jpg", quality=96, subsampling=0)
                x, y = i * 276, row * 528
                c.paste(pic.resize((274, 487), Image.Resampling.LANCZOS), (x, y))
                d.text(
                    (x + 8, y + 492),
                    f'{n}   {k}    {"filtered" if row else "original"}',
                    font=font(17),
                    fill="#91e0ce" if row else "white",
                )
        c.save(COMPARE / f"{n}_pairs.jpg", quality=95, subsampling=0)
        (COMPARE / f"{n}.json").write_text(
            json.dumps(dict(frames=run, seconds=cost, stats=stats), indent=2)
        )
        print(n, np.round(np.mean(stats, 0), 3), flush=True)
    for j, k in enumerate(keys):
        a = fixed[k] if k in fixed else read(n, k)
        pic = Image.fromarray(process(a, k / FPS, False, False))
        pic.save(still(n, j), quality=96, subsampling=0)
    return True


def gestures():
    out = Image.new("RGB", (3 * 423, len(GESTURES) * 802), "#121b2b")
    d = ImageDraw.Draw(out)
    for y, n in enumerate(GESTURES):
        for x, k in enumerate(details(n)):
            if not source(n, k).exists():
                return
            a = Image.fromarray(process(read(n, k), k / FPS, False, True))
            out.paste(a.resize((421, 748), Image.Resampling.LANCZOS), (x * 423, y * 802))
            d.text(
                (x * 423 + 14, y * 802 + 756),
                f"{n}    {k} / {k/FPS:.2f}s",
                fill="#dbedfa",
                font=font(24),
            )
    out.save(W / "gesture3.jpg", quality=96, subsampling=0)


def sheet():
    gestures()
    w, h = 301, 586
    stride = w * 3 + 20
    sheet = Image.new("RGB", (3 * stride + 20, math.ceil(len(CHANGED) / 3) * h + 26), "#101622")
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(CHANGED):
        start, end = SHOTS[n]
        for j, k in enumerate(indices(n)[0]):
            x, y = i % 3 * stride + 20 + w * j, 18 + i // 3 * h
            p = still(n, j)
            if not p.exists():
                continue
            with Image.open(p) as im:
                a = captions(np.asarray(im), k / FPS, n, (k / FPS - start) / (end - start))
            sheet.paste(Image.fromarray(a).resize((299, 532), Image.Resampling.LANCZOS), (x, y))
            d.text(
                (x + 2, y + 538),
                f"{n}   {j+1}/3",
                font=font(20),
                fill="#ffe19d" if j == 0 else "#d7e2ef",
            )
            d.text((x + 208, y + 539), f"{k/FPS:.2f}s", font=font(18), fill="#a6becd")
    sheet.save(W / "contact3.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    for n in CHANGED if len(sys.argv) == 1 else sys.argv[1:]:
        if n == "sheet":
            continue
        if not finish(n):
            print("Waiting for", n)
    if len(sys.argv) == 1 or "sheet" in sys.argv:
        sheet()
