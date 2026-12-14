"""Atomic frame/metadata pairs, saved without lossy compression."""

from PIL import Image
from PIL import ImageDraw
from kid import FRAMES, HERE, KID_STYLE, W, font
from bedroom import render
from props import overlay
import json
from timeline import N, captions, keys, shot, starts
from shots import scene
import argparse, multiprocessing as mp, time, hashlib


def paths(f):
    return FRAMES / f"{f:05}.png", W / "log" / f"{f:05}.json"


def digest():
    return hashlib.sha256(
        (HERE / "timing.json").read_bytes() + KID_STYLE.encode()
    ).hexdigest()


def draw(f, width):
    s, cam = scene(f)
    img = render(s, cam, width, width * 16 // 9)
    if width > 1080:
        img = img.resize((1080, 1920), Image.Resampling.LANCZOS)
    overlay(img, s, cam)
    meta = captions(img, s, cam, f)
    return img, meta


def store(f):
    img, meta = draw(f, 1260)
    path, log = paths(f)
    temp = path.with_suffix(".part")
    img.save(temp, "PNG", compress_level=1)
    temp.replace(path)
    tmp = log.with_suffix(".part")
    tmp.write_text(json.dumps(meta))
    tmp.replace(log)
    return f


def preview(f):
    img, meta = draw(f, 270)
    d = ImageDraw.Draw(img)
    d.text(
        (10, 6),
        "%04d   %s" % (f, meta["scene"]),
        font=font(5),
        fill="#ffcc79",
        stroke_width=2,
        stroke_fill="#11162b",
    )
    return img, meta


def risks(meta):
    return [
        (meta["frame"], l["text"], l["risks"]) for l in meta["labels"] if l["risks"]
    ]


def test(frames, pool):
    for j in range(0, len(frames), 20):
        im = Image.new("RGB", (1350, 1920))
        for i, (img, m) in enumerate(pool.imap(preview, frames[j : j + 20])):
            im.paste(img, (270 * (i % 5), 480 * (i // 5)))
            if risks(m):
                print(*risks(m))
        im.save(W / f"p{j//20}.jpg", quality=92)


def protects(f):
    s, c = scene(f)
    img = Image.new("RGB", (54, 96))
    overlay(img, s, c)
    return captions(img, s, c, f)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--resume", action="store_true")
    p.add_argument("--preview", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--scenes", nargs="+", choices=keys)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--first", type=int, default=0)
    p.add_argument("--end", type=int, default=N)
    a = p.parse_args()
    FRAMES.mkdir(exist_ok=True)
    (W / "log").mkdir(exist_ok=True)
    frames = [
        f for f in range(a.first, a.end) if not a.scenes or shot(f)[0] in a.scenes
    ]
    with mp.Pool(a.jobs) as pool:
        if a.preview:
            test([f for f in frames if f % 15 == 7 or f in starts], pool)
        elif a.check:
            data = list(pool.imap(protects, frames))
            (W / "bounds.json").write_text(json.dumps(data))
            print([r for m in data for r in risks(m)])
        else:
            tag = FRAMES / "version"
            if tag.exists() and tag.read_text() != digest():
                raise ValueError(
                    "Archive frames_bf and fort/log before switching cast or timing"
                )
            tag.write_text(digest())
            if a.resume:
                frames = [f for f in frames if not all(p.is_file() for p in paths(f))]
            st = time.time()
            print("render", len(frames), flush=True)
            for n, f in enumerate(pool.imap_unordered(store, frames), 1):
                if n % 40 == 0 or n == len(frames):
                    print(n, f, shot(f)[0], round(time.time() - st, 2), flush=True)
