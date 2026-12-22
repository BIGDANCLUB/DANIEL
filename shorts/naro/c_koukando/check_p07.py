"""第7章の本番サイズの抜き取りと、完成した試写の時刻・画面を検査する。"""

import argparse
import json
import subprocess

from PIL import Image, ImageDraw

from compose import HD, SMALL, caption, frame_path, label, picture
from parts import OUT
from timeline import load_shots

QA = OUT / "qa_p07"
FACES = [
    ("apron", "朝のあいさつ"),
    ("seeking", "客席をさがす"),
    ("found", "見つけた"),
    ("tilt", "首をかしげる"),
    ("applause", "目に映る星"),
    ("teardrop", "涙がたまる"),
    ("closer", "一歩近づく"),
    ("forever", "ずっと、そうだよ。"),
    ("relieved", "ほっとする"),
    ("gone", "青ざめる"),
    ("struck", "はっとする"),
    ("bite", "ひとくち"),
    ("still7", "決心"),
    ("confess", "告白"),
    ("doubt", "ぼうぜん"),
    ("happy", "楽しい"),
    ("spit", "吹き出す"),
    ("absurd", "あきれる"),
    ("daichi", "にっと笑う"),
    ("ear", "赤い耳"),
]


def sample(s, k=0.76):
    return round(s.frames * k)


def raw(s, k=0.76):
    path = frame_path(s, sample(s, k), False)
    if json.loads(path.with_suffix(".json").read_text())["timing"] != s.timing:
        raise ValueError(path)
    with Image.open(path) as im:
        return im.convert("RGB")


def stills(shots):
    for s in shots:
        for _, _, _, words in s.captions:
            for small in (True, False):
                sub = caption(words, "white", small)
                a, b, c, d = sub.getbbox()
                assert 0 < a < c < sub.width and 0 < b < d < sub.height, s.name
        for k in (0.22, 0.76):
            n = sample(s, k)
            path = OUT / "stills" / f"{s.name}_{n:04}.png"
            if s.actor:
                raw(s, k)
            with Image.open(path) as im:
                assert im.size == HD, path
                im.verify()
            with Image.open(path) as im:
                yield f"{s.name}   {s.fx}    #{n}", im.copy()


def sheet(entries, cols, rows, width, title, filename):
    margin = 18
    h = width * 9 // 16
    bg = Image.new(
        "RGB", (cols * (width + margin) + margin, 96 + (h + 65) * rows), "#161630"
    )
    d = ImageDraw.Draw(bg)
    label(d, margin, 44, title, 36, "#fff1c8", anchor="lm")
    for i, (text, im) in enumerate(entries):
        x = margin + (i % cols) * (margin + width)
        y = 88 + (i // cols) * (h + 65)
        bg.paste(im.resize((width, h), Image.Resampling.LANCZOS), (x, y))
        label(d, x + 6, y + h + 25, text, 25, "#f2eafa", anchor="lm")
    bg.save(filename, compress_level=3)


def faces(table):
    for f, title in FACES:
        s = table[f]
        k = 0.22 if f in ("spit", "doubt", "applause") else 0.76
        yield f"{s.name[-3:]}　{title}", raw(s, k)


def pairs(table):
    prev = {p: load_shots(p) for p in ("p01", "p05", "p06")}
    for p, i, f, text in (
        ("p05", 11, "tilt", "まどか　驚き"),
        ("p06", 2, "found", "まどか　笑顔"),
        ("p05", 3, "happy", "あなた　笑顔"),
        ("p06", 46, "confess", "あなた　まなざし"),
        ("p01", 3, "crack", "ひび"),
        ("p01", 4, "doubt", "え……こわれた？"),
        ("p01", 5, "infinity", "光の輪"),
        ("p01", 6, "smile", "やっと気づいた？"),
        ("p06", 36, "last7", "花火を見上げる二人"),
    ):
        old, new = prev[p][i - 1], table[f]
        if p == "p01" or i == 36:
            for s in (old, new):
                k = 0.22 if i == 36 else 0.76
                yield f"{s.name}　{text}", picture(s, sample(s, k))
        else:
            yield f"{old.name}　{text}", raw(old, 0.55)
            yield f"{new.name}　{text}", raw(new)


def flow(shots):
    movie = OUT / "p07_preview.mp4"
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", str(movie)]
        )
    )
    v, a = info["streams"]
    count = 0
    targets = {}
    for s in shots:
        for k in (0.12, 0.5, 0.88):
            targets[count + round((s.frames // 2 - 1) * k)] = s.name
        count += s.frames // 2
    targets[count - 1] = "END"
    assert (v["width"], v["height"]) == SMALL and v["r_frame_rate"] == "12/1"
    assert (
        int(v["nb_frames"]) == count
        and a["sample_rate"] == "48000"
        and a["channels"] == 2
    )
    assert all(abs(float(x["duration"]) - count / 12) < 0.025 for x in (v, a))
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(movie),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n in range(count):
            data = proc.stdout.read(480 * 270 * 3)
            if n in targets:
                yield (
                    f"{targets[n]}    {n / 12:.2f}s",
                    Image.frombytes("RGB", SMALL, data),
                )
    assert proc.returncode == 0
    print(count, "frames", len(targets), "samples", v["duration"], a["duration"])


def grid(entries, name, cols):
    for i, (text, im) in enumerate(entries):
        if not i % (cols * 6):
            page = Image.new("RGB", (cols * 320, 1200), "#201a33")
        x, y = i % cols * 320, (i // cols % 6) * 200
        page.paste(im.resize((320, 180)), (x, y))
        ImageDraw.Draw(page).text((x + 6, y + 181), text, "#fff2dd")
        if (i + 1) % (cols * 6) == 0:
            page.save(QA / f"{name}{i // (cols * 6)}.jpg", quality=93)
    if (i + 1) % (cols * 6):
        page.save(QA / f"{name}{i // (cols * 6)}.jpg", quality=93)
    print(name, i + 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    QA.mkdir(exist_ok=True)
    shots = load_shots("p07")
    table = {s.fx: s for s in shots}
    grid(stills(shots), "stills", 6)
    sheet(
        faces(table),
        4,
        5,
        512,
        "第7章　数字が消えた日　　　表情",
        OUT / "p07_face_check.png",
    )
    sheet(
        pairs(table),
        2,
        9,
        672,
        "第1・5・6章　　　　　　　　　　　　　　第7章",
        OUT / "p07_look_compare.png",
    )
    if args.preview:
        grid(flow(shots), "flow", 6)
