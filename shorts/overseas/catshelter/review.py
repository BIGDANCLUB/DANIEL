"""Decode the delivery itself. The extra numbers in the margin are review timecodes."""

from cat import OUT

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

import itertools
import json
import subprocess

from birds import CREAM, TEAL, title
from PIL import Image, ImageDraw

from film import COUNT, FRAMES, SCENES, START, W, beat
from record import check as blind_check
from script import LINES, words


def select():
    a = [min(COUNT - 1, round(j * 7.5)) for j in range(33)]
    b = [min(COUNT - 1, round(COUNT + j * 7.5)) for j in range(-16, 0)] + a[:9]

    def choose(shots):
        frames = []
        for name, f in shots:
            j = SCENES.index(name)
            frames.append(round(START[j] * (1 - f) + START[j + 1] * f))
        return frames

    spots = choose(
        [
            ("plain", 0.07),
            ("plain", 0.49),
            ("storm", 0.08),
            ("storm", 0.252),
            ("thaw", 0.21),
            ("thaw", 0.84),
            ("wind", 0.23),
            ("wind", 0.91),
            ("pull", 0.906),
            ("reveal", 0.673),
            ("replay", 0.55),
            ("open", 0.09),
        ]
    )
    side = choose(
        [
            ("return", 0.21),
            ("return", 0.72),
            ("eyes", 0.82),
            ("pass", 0.364),
            ("pass", 0.709),
            ("door", 0.71),
            ("cold", 0.59),
            ("warm", 0.62),
            ("burrow", 0.31),
            ("straw", 0.23),
            ("flood", 0.67),
            ("under", 0.58),
            ("spill", 0.568),
            ("dry", 0.65),
            ("porch", 0.91),
            ("why", 0.13),
            ("gap", 0.47),
            ("gap", 0.89),
            ("sniff", 0.06),
            ("sniff", 0.72),
            ("enter", 0.39),
            ("enter", 0.84),
            ("spot", 0.84),
            ("lesson", 0.88),
        ]
    )
    tasks = {"opening": a, "loop": b, "spot": spots, "side": side}
    for j in range(0, COUNT, 600):
        tasks[f"final_sheet_{1+j//600:02d}"] = list(range(j, min(j + 600, COUNT), 30))
    return tasks


def decode(tasks, video="CS-005.mp4"):
    want = sorted({i for lst in tasks.values() for i in lst})
    filt = "select=" + "+".join("eq(n\\," + str(i) + ")" for i in want)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "3",
        "-i",
        str(OUT / video),
        "-an",
        "-vf",
        filt,
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    pics = {}
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for i in want:
            raw = proc.stdout.read(1080 * 1920 * 3)
            assert len(raw) == 1080 * 1920 * 3
            im = Image.frombytes("RGB", (1080, 1920), raw)
            pics[i] = im.resize((288, 512), Image.Resampling.LANCZOS)
            if i in tasks.get("side", ()):
                r = json.loads((FRAMES / f"{i:06}.json").read_text())
                x, y, b, d = r["heads"][-1]
                span = min(1080, round(max(b - x, d - y) * 1.28))
                left = max(0, min(1080 - span, round((x + b - span) / 2)))
                top = max(0, min(1920 - span, round((y + d - span) / 2)))
                pics["side", i] = im.crop((left, top, left + span, top + span)).resize(
                    (336, 336), Image.Resampling.LANCZOS
                )
        assert proc.stdout.read() == b"" and not proc.wait()
    return pics


def sheet(name, frames, pics):
    if name == "side":
        board = Image.new("RGB", (6 * 344, 4 * 376), CREAM)
        d = ImageDraw.Draw(board)
        for j, i in enumerate(frames):
            x, y = j % 6 * 344, j // 6 * 376
            board.paste(pics["side", i], (x + 4, y + 35))
            title(
                d,
                x + 10,
                y + 17,
                19,
                f"{i/30:.2f}s     {SCENES[beat(i)[0]].upper()}",
                TEAL,
                "lm",
            )
        board.save(OUT / "cs_side_sheet.jpg", quality=95, subsampling=0)
        return
    cols = {"opening": 6, "loop": 5, "spot": 4}.get(name, 5)
    cols = min(cols, len(frames))
    b = Image.new(
        "RGB", (cols * 292, ((len(frames) + cols - 1) // cols) * 548), "#fef6e4"
    )
    d = ImageDraw.Draw(b)
    for j, i in enumerate(frames):
        x = 292 * (j % cols) + 2
        y = 548 * (j // cols)
        b.paste(pics[i], (x, y + 33))
        stamp = (
            f"{i/30:6.2f}s" if name != "loop" or i <= 60 else f"{(i-COUNT)/30:+.2f}s"
        )
        title(d, x + 4, y + 16, 19, stamp, TEAL, "lm")
        title(d, x + 282, y + 16, 17, SCENES[beat(i)[0]].upper(), "#45374a", "rm")
    full = name if name.startswith("final") else name + "_sheet"
    b.save(OUT / ("cs_" + full + ".jpg"), quality=94, subsampling=0)


# Pairs are indexed by frame number, including the fractional-second samples.
FIX_SECONDS = (0, 6.8, 14.5, 16, 17, 18.4, 20, 22, 25, 32, 34, 63, 91, 94, 118, 133)


def compare(frames, current, reference, label_old, sheet_name):
    old = decode({"compare": frames}, reference)
    pw, ph = 608, 570
    board = Image.new("RGB", (4 * pw, ((len(frames) + 3) // 4) * ph), CREAM)
    d = ImageDraw.Draw(board)
    for j, i in enumerate(frames):
        x, y = pw * (j % 4) + 14, ph * (j // 4) + 10
        for k, (pics, label, ink) in enumerate(
            ((old, label_old, "#5b5167"), (current, "FLASH", TEAL))
        ):
            xx = x + 292 * k
            d.rectangle((xx, y, xx + 287, y + 35), fill=ink)
            title(d, xx + 12, y + 17, 20, label, CREAM, "lm")
            title(d, xx + 272, y + 17, 19, f"{i/30:.2f}s", CREAM, "rm")
            board.paste(pics[i], (xx, y + 36))
    board.save(OUT / sheet_name, quality=95, subsampling=0)


def main():
    tasks = select()
    fix = [round(t * 30) for t in FIX_SECONDS]
    pics = decode(dict(tasks, compare=fix))
    compare(fix, pics, "CS-005_v1.mp4", "V1", "cs_fix_sheet.jpg")
    compare(fix, pics, "CS-005_lite.mp4", "LITE", "cs_voice_sheet.jpg")
    for name, frames in tasks.items():
        sheet(name, frames, pics)
    print("decoded", len(pics), "frames", [(name, len(a)) for name, a in tasks.items()])
    text = " ".join(l["text"] for l in LINES)
    assert all(l["facts"] and l["meaning"] and l["ja"] for l in LINES)
    assert all(1 <= int(n) <= 18 for l in LINES for n in l["facts"].split(","))
    differences = {}
    for name in ["master_asr", "literal_asr"]:
        heard = (W / ("voice/" + name + ".txt")).read_text()
        differences[name] = blind_check(text, heard)
        assert not differences[name], differences
    assert any(
        words((W / "voice" / (name + ".txt")).read_text()) == words(text)
        for name in differences
    )
    import re

    for name in differences:
        heard = (W / ("voice/" + name + ".txt")).read_text()
        assert words(re.sub(r"\bon to\b", "onto", heard)) == words(
            re.sub(r"\bon to\b", "onto", text)
        )
    longest = max((b - a) / 30 for a, b in itertools.pairwise(START))
    assert longest < 4
    review = {
        "counts": {k: len(v) for k, v in tasks.items()},
        "narration_differences": differences,
        "max_shot_seconds": longest,
        "comparison_seconds": FIX_SECONDS,
    }
    (W / "review.json").write_text(json.dumps(review, indent=2))
    print(review)


if __name__ == "__main__":
    main()
