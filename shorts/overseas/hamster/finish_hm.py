"""Resumable native-resolution frames, visual checks, and two deliveries."""

import argparse, json, time, subprocess
from multiprocessing import get_context
from PIL import ImageFont
from acting_hm import *
from captions import check

FPS = 30
COUNT = round(D * FPS)
FRAMES = WORK.parent / "frames_hm_final"
FRAMES.mkdir(exist_ok=True)
FINAL = WORK.parent / "hamster_final"
FINAL.mkdir(exist_ok=True)


def render(i):
    t = i / FPS
    c = draw(t, 1080)
    index = captions(c, i, FPS)
    path = FRAMES / f"{i:05d}.png"
    rectangles = []
    for label in c.report:
        label["risks"] += check(label["peak"], rectangles)
        rectangles.append((label["text"], label["peak"]))
    path.with_suffix(".part.png").write_bytes(png(c.image))
    path.with_suffix(".part.png").replace(path)
    path.with_suffix(".part.json").write_text(json.dumps([index, c.keep, c.report]))
    path.with_suffix(".part.json").replace(path.with_suffix(".json"))
    return i


def png(im):
    import io

    stream = io.BytesIO()
    im.save(stream, format="PNG", compress_level=1)
    return stream.getvalue()


def sample(key, f=0.54):
    if f == 0.54:
        f = {
            "friend": 0.88,
            "alone": 0.094,
            "measure": 0.86,
            "fall": 0.58,
            "swap": 0.815,
            "shadow": 0.843,
            "cheeks": 0.592,
            "shop": 0.245,
            "roll": 0.239,
            "over": 0.83,
            "free": 0.32,
        }.get(key, f)
    return round(15 * (st(key) + (end(key) - st(key)) * f)) * 2


def grid(indices, prefix, cols=5, rows=4, width=270, before=False, folder=WORK):
    unit = width * (2 if before else 1)
    h = round(width * 16 / 9)
    for page, start in enumerate(range(0, len(indices), cols * rows), 1):
        entries = indices[start : start + cols * rows]
        canvas = Image.new(
            "RGB",
            (unit * cols, (h + 30) * ((len(entries) + cols - 1) // cols)),
            "#172239",
        )
        d = ImageDraw.Draw(canvas)
        for j, i in enumerate(entries):
            x, y = j % cols * unit, j // cols * (h + 30)
            if before:
                with Image.open(WORK / "frames_540" / f"{i//2:05d}.png") as im:
                    canvas.paste(
                        im.resize((width, h), Image.Resampling.LANCZOS), (x, y)
                    )
            with Image.open(FRAMES / f"{i:05d}.png") as im:
                canvas.paste(
                    im.resize((width, h), Image.Resampling.LANCZOS),
                    (x + unit - width, y),
                )
            d.text(
                (x + 6, y + h + 3),
                f"{i//1800:02}:{i//30%60:02}.{i%30:02}   {cue(i/FPS)[0]}"
                + ("    BEFORE     /     FINAL" if before else ""),
                font_size=min(17, width // 11),
                fill="white",
            )
            d.line((x, y, x, y + h + 30), fill="#182339", width=2)
        canvas.save(folder / f"{prefix}_{page:02d}.jpg", quality=94, subsampling=0)


def preview():
    grid([sample(k) for k in NAMES], "recompose", 3, 3, 252, True)
    for f, name in [(0.13, "early"), (0.88, "late")]:
        grid([sample(k, f) for k in NAMES], name, 7, 4, 191, folder=FINAL)


def frames(args):
    wanted = set(range(COUNT))
    if args.preview:
        wanted = {sample(k, f) for k in NAMES for f in (0.13, 0.54, 0.88)}
    if args.scenes:
        wanted = {i for i in wanted if cue(i / FPS)[0] in args.scenes}
    if args.range:
        wanted = set(range(*args.range))
    jobs = [
        i
        for i in sorted(wanted)
        if not args.resume
        or not all((FRAMES / f"{i:05d}.{ext}").exists() for ext in ["json", "png"])
    ]
    start = time.time()
    with get_context("fork").Pool(args.jobs) as pool:
        for n, i in enumerate(pool.imap_unordered(render, jobs), 1):
            if n % 60 == 0 or n == len(jobs) or n == 1:
                print(n, len(jobs), i, round(time.time() - start, 2), flush=True)
    if args.preview and not args.scenes:
        preview()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--preview", action="store_true")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--scenes", nargs="+")
    p.add_argument("--range", nargs=2, type=int)
    p.add_argument("--jobs", type=int, default=4)
    frames(p.parse_args())
