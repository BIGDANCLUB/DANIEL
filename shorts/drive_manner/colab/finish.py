"""Bake the type locally. Composite by source time and encode without a second frame set."""

import argparse
import json
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "overlays"
SLOTS = json.loads((ROOT / "audio/timing.json").read_text())
WHITE = "#ffffff"
GOLD = "#ffda16"


def bake():
    ART.mkdir(exist_ok=True)
    bold = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
    rounded = str(ROOT.parent / "fonts/MPLUSRounded1c-ExtraBold.ttf")

    def line(pic, text, highlight, center, size, title=False):
        font = ImageFont.truetype(bold if title else rounded, size * 3)
        # Draw at twice master resolution, then compress only when necessary.
        border = 0 if title else 21
        thick = 0 if title else 3
        x0, y0, x1, y1 = font.getbbox(text)
        pad = border + thick + 4
        mask = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad))
        d = ImageDraw.Draw(mask)
        xy = (pad - x0, pad - y0)
        if border:
            d.text(
                xy,
                text,
                font=font,
                stroke_width=border + thick,
                stroke_fill="black",
                fill="black",
            )
        off = text.find(highlight) if highlight else -1
        for i, c in enumerate(text):
            col = GOLD if off >= 0 and off <= i < off + len(highlight) else WHITE
            d.text(
                (xy[0] + font.getlength(text[:i]), xy[1]),
                c,
                font=font,
                fill=col,
                stroke_width=thick,
                stroke_fill=col,
            )
        w = min(int(mask.width / 2), 1017 if title else 1060)
        h = int(mask.height / 2)
        mask = mask.resize((w, h), Image.Resampling.LANCZOS)
        pic.alpha_composite(mask, ((1080 - w) // 2, round(center * 1.5 - h / 2)))

    title = Image.new("RGBA", (1080, 458), "black")
    ImageDraw.Draw(title).rectangle((0, 450, 1079, 457), fill=GOLD)
    line(title, "傷を嫌って", "", 112, 87, True)
    line(title, "２台分とめる男", "２台分", 219, 87, True)
    title.save(ART / "title.png")
    for i, s in enumerate(SLOTS):
        p = Image.new("RGBA", (1080, 360))
        for j, t in enumerate(s["caption"].split("／")):
            line(p, t, s["highlight"], 370 - 300 + j * 67, 60)
        p.save(ART / f"talk{i:02}.png")
    for i, text in enumerate(["駐車２台分", "プリン０個"]):
        p = Image.new("RGBA", (832, 186), "#fff9ee" if not i else "#dc181d")
        d = ImageDraw.Draw(p)
        col = "#db181d" if not i else WHITE
        d.rectangle((7, 7, 824, 178), outline=col, width=7)
        font = ImageFont.truetype(bold, 128)
        l, t, r, b = font.getbbox(text)
        d.text((416 - (l + r) / 2, 93 - (t + b) / 2), text, font=font, fill=col)
        p.rotate(
            5 if not i else -4, resample=Image.Resampling.BICUBIC, expand=True
        ).save(ART / f"score{i}.png")


@lru_cache(maxsize=64)
def art(name, width):
    im = Image.open(ART / (name + ".png")).convert("RGBA")
    if width != 1080:
        im = im.resize(
            tuple(round(x * width / 1080) for x in im.size), Image.Resampling.LANCZOS
        )
    return im


def overlay(im, frame):
    # frame is the one-based frame number in the master, even in half-rate proofs.
    im = im.convert("RGB")
    t = (frame - 1) / 30

    def put(name, x, y):
        label = art(name, im.width)
        im.paste(label, (round(x * im.width / 1080), round(y * im.width / 1080)), label)

    put("title", 0, 0)
    for i, row in enumerate(SLOTS):
        if row["start"] <= t < row["end"]:
            put(f"talk{i:02}", 0, 450)
            break
    if t >= 47.28:
        put("score0", 66, 1383)
    if t >= 48.54:
        put("score1", 168, 1604)
    return im


def encode(folder, path, step):
    w, h = (540, 960) if step == 2 else (1080, 1920)
    path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{w}x{h}",
        "-framerate",
        str(30 // step),
        "-i",
        "pipe:0",
        "-i",
        str(ROOT / "audio/mix.wav"),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        "-metadata",
        "comment=VOICEVOX:四国めたん / VOICEVOX:青山龍星 / VOICEVOX:雀松朱司",
        "-t",
        "50",
        str(path),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
        try:
            for f in range(1, 1501, step):
                with Image.open(folder / f"{f:04d}.png") as src:
                    if src.size != (w, h):
                        raise ValueError((f, src.size))
                    p.stdin.write(overlay(src, f).tobytes())
                if f % 150 == 1:
                    print("合成", f, flush=True)
        finally:
            p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bake", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--frames", type=Path)
    ap.add_argument("--output", type=Path)
    a = ap.parse_args()
    if a.bake:
        bake()
    if a.frames:
        encode(a.frames, a.output, 2 if a.preview else 1)
