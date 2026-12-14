"""Decode the delivery itself. The extra numbers in the margin are review timecodes."""

from film_bh import *
import subprocess
from record_bh import check as blind_check
from script import compare


def select():
    a = [min(COUNT - 1, round(j * 7.5)) for j in range(33)]
    b = [min(COUNT - 1, round(COUNT + j * 7.5)) for j in range(-16, 0)] + a[:9]
    pegs = [
        (name, f)
        for name, f in [
            ("box", 0.11),
            ("box", 0.812),
            ("hang", 0.878),
            ("pair", 0.331),
            ("land", 0.729),
            ("in", 0.269),
            ("out", 0.681),
            ("shrink", 0.67),
            ("rain", 0.45),
            ("roof", 0.51),
            ("sun", 0.26),
            ("hinge", 0.31),
            ("perfect", 0.55),
            ("move", 0.28),
            ("metal", 0.24),
            ("return", 0.921),
            ("block", 0.42),
            ("reveal", 0.821),
        ]
    ]
    p = [
        round(START[SCENES.index(name)] * (1 - f) + START[SCENES.index(name) + 1] * f)
        for name, f in pegs
    ]
    tasks = {"opening": a, "loop": b, "perch": p}
    for j in range(0, COUNT, 600):
        tasks[f"final_sheet_{1+j//600:02d}"] = list(range(j, min(j + 600, COUNT), 30))
    return tasks


def decode(tasks):
    want = sorted(set(i for lst in tasks.values() for i in lst))
    filt = (
        "select="
        + "+".join("eq(n\\," + str(i) + ")" for i in want)
        + ",scale=288:512:flags=lanczos"
    )
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "3",
        "-i",
        str(OUT / "BH-004.mp4"),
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
            raw = proc.stdout.read(288 * 512 * 3)
            assert len(raw) == 288 * 512 * 3
            pics[i] = Image.frombytes("RGB", (288, 512), raw)
        assert proc.stdout.read() == b"" and not proc.wait()
    return pics


def sheet(name, frames, pics):
    cols = {"opening": 6, "loop": 5, "perch": 6}.get(name, 5)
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
    b.save(OUT / ("bh_" + full + ".jpg"), quality=94, subsampling=0)


def main():
    tasks = select()
    pics = decode(tasks)
    for name, frames in tasks.items():
        sheet(name, frames, pics)
    print("decoded", len(pics), "frames", [(name, len(a)) for name, a in tasks.items()])
    text = " ".join(l["text"] for l in LINES)
    assert all(l["facts"] and l["meaning"] and l["ja"] for l in LINES)
    assert all(1 <= int(n) <= 19 for l in LINES for n in l["facts"].split(","))
    refs = compare()
    assert refs == {("one", "and", "one", "eighth", "inches")}
    differences = {}
    for name in ["master_asr", "literal_asr"]:
        heard = (W / ("voice/" + name + ".txt")).read_text()
        differences[name] = blind_check(text, heard)
        assert not differences[name], differences
    assert words((W / "voice/literal_asr.txt").read_text()) == words(text)
    longest = max((b - a) / 30 for a, b in zip(START, START[1:]))
    assert longest < 4
    review = dict(
        counts={k: len(v) for k, v in tasks.items()},
        narration_differences=differences,
        match=list(refs),
        max_shot_seconds=longest,
    )
    (W / "review.json").write_text(json.dumps(review, indent=2))
    print(review)


if __name__ == "__main__":
    main()
