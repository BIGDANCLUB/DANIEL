"""Decode the delivery itself. The extra numbers in the margin are review timecodes."""

from bunny import OUT

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

import itertools
import json
import subprocess

from birds import CREAM, TEAL, title
from PIL import Image, ImageDraw

from film import COUNT, FRAMES, SCENES, START, W, beat
from transcript import validate


def select():
    a = [min(COUNT - 1, round(j * 7.5)) for j in range(33)]
    b = [min(COUNT - 1, round(COUNT + j * 7.5)) for j in range(-16, 0)] + a[:9]

    def choose(shots):
        frames = []
        for name, f in shots:
            j = SCENES.index(name)
            frames.append(round(START[j] * (1 - f) + START[j + 1] * f))
        return frames

    alone = choose(
        [
            ("home", 0.81),
            ("solid", 0.9),
            ("small", 0.89),
            ("room", 0.86),
            ("hay", 0.8),
            ("box", 0.81),
            ("prey", 0.74),
            ("doors", 0.67),
            ("summer", 0.31),
            ("inside", 0.86),
            ("perfect", 0.76),
            ("count", 0.69),
        ]
    )
    side = choose(
        [
            ("rest", 0.59),
            ("solid", 0.42),
            ("wall", 0.83),
            ("open", 0.71),
            ("run", 0.21),
            ("run", 0.82),
            ("twist", 0.51),
            ("chew", 0.29),
            ("teeth", 0.59),
            ("grind", 0.67),
            ("hay", 0.51),
            ("trail", 0.91),
            ("snack", 0.62),
            ("corner", 0.56),
            ("nose", 0.65),
            ("flat", 0.78),
            ("risk", 0.63),
            ("water", 0.76),
            ("pens", 0.78),
            ("groom", 0.57),
            ("flop", 0.9),
            ("friend", 0.39),
            ("half", 0.87),
            ("checkhay", 0.31),
        ]
    )
    tasks = {"opening": a, "loop": b, "alone": alone, "side": side}
    for j in range(0, COUNT, 600):
        tasks[f"final_sheet_{1+j//600:02d}"] = list(range(j, min(j + 600, COUNT), 30))
    return tasks


def decode(tasks, video="RB-006.mp4"):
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
        board.save(OUT / "rb_side_sheet.jpg", quality=95, subsampling=0)
        return
    cols = {"opening": 6, "loop": 5, "alone": 4}.get(name, 5)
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
    b.save(OUT / ("rb_" + full + ".jpg"), quality=94, subsampling=0)


def main():
    tasks = select()
    pics = decode(tasks)
    for name, frames in tasks.items():
        sheet(name, frames, pics)
    validate()
    longest = max((b - a) / 30 for a, b in itertools.pairwise(START))
    assert longest <= 4
    result = {
        "counts": {k: len(v) for k, v in tasks.items()},
        "frames": tasks,
        "max_shot_seconds": longest,
    }
    (W / "review.json").write_text(json.dumps(result, indent=2))
    print(result["counts"], longest)


if __name__ == "__main__":
    main()
