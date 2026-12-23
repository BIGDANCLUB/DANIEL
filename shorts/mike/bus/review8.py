"""Render only the added passage. 360p drafts, full Cycles stills, no delivery export.

From this directory, run "python review8.py review" for just the two drafts,
contact sheet and six verification stills. Separate shots can be resumed with
"python review8.py draft-SHOT". Delete the affected numbered draft JPEGs and
stills before rerendering a changed pose.
"""

from script import *
import math, subprocess
import numpy as np
from PIL import Image, ImageDraw
import cv2
from overlay import captions, process, font
from encode import graded, read
from reuse import OLD, audit
from production import TIMELINE

D = W / "review9"
RAW = D / "preview"
RAW.mkdir(exist_ok=True, parents=True)
START = TIMELINE[INSERT[0]].start
STOP = TIMELINE[INSERT[-1]].stop
LOOK = {
    "fist": ("rebound", when(13, "bounces")),
    "signal": ("signal", when(14, "team") + 0.126),
    "window": ("detour", when(12, "exit") + 0.116),
    "lend": ("lend", when(11, "first") + 1.54),
    "push": ("thrust", when(15, "together") - 0.091),
    "boost": ("boost", when(16, "one") + 0.13),
}


def still(label):
    from plates import draw

    n, t = LOOK[label]
    k = round(t * 24)
    folder = D / "stills" / n
    draw(n, [k], folder)
    t = k / 24
    a, b = SHOTS[n]
    frame = graded(n, k, read(folder, k), folder)
    Image.fromarray(captions(frame, t, n, (t - a) / (b - a))).save(
        W / f"look9_{label}.jpg", quality=97, subsampling=0
    )


def draft(n):
    from film import build, reset, state, render, draft_lighting, diagram_shader

    assert n in INSERT
    todo = [k for k in TIMELINE[n] if not (RAW / f"{k}.jpg").exists()]
    if not todo:
        return
    s = reset(False)
    animate = build(n)
    if n == "load":
        s.cycles.samples = 4
        diagram_shader()
    else:
        draft_lighting()
        s.cycles.samples = 2
    a, b = SHOTS[n]
    for k in todo:
        t = state.t = k / 24
        if n == "panes" or n == "laminate" and t < when(13, "so"):
            Image.new("RGB", (360, 640)).save(RAW / f"{k}.jpg")
            continue
        animate(t, (t - a) / (b - a), n)
        temp = RAW / f"{n}.jpg"
        render(temp)
        temp.replace(RAW / f"{k}.jpg")
        print("draft", n, k, flush=True)


def assembled():
    """Keep all 24 source frames/s on both sides. Do not reburn the old captions."""
    audit()
    # Copy the approved AAC streams intact. The isolated cut uses a
    # different audio start to preserve the onset of the first word.
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "1",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-s",
        "360x640",
        "-r",
        "24",
        "-i",
        "-",
        "-i",
        str(W / "animatic8.mp4"),
        "-i",
        str(W / "new8.mp4"),
    ]

    def branch(start, stop, path):
        return [
            "-map",
            "0:v",
            "-map",
            "1:a" if start == 0 else "2:a",
            "-vf",
            f"trim=start_frame={start}:end_frame={stop},setpts=PTS-STARTPTS",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "fast",
            "-crf",
            "15",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(path),
        ]

    total = math.ceil(END * 24)
    with subprocess.Popen(
        cmd + branch(0, total, D / "all.mp4") + branch(START, STOP, D / "new.mp4"),
        stdin=subprocess.PIPE,
    ) as proc:
        for n, keys in TIMELINE.items():
            if n in INSERT:
                for k in keys:
                    with Image.open(RAW / f"{k}.jpg") as image:
                        pic = process(np.asarray(image), k / 24)
                    proc.stdin.write(pic.tobytes())
            else:
                video = cv2.VideoCapture(
                    str(OLD / f"{n}.mp4"), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1]
                )
                for k in keys:
                    ok, pic = video.read()
                    assert ok, n
                    small = cv2.resize(pic, (360, 640), interpolation=cv2.INTER_AREA)
                    proc.stdin.write(small[:, :, ::-1].tobytes())
                assert not video.read()[0]
                video.release()
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("mux failed")
    (D / "all.mp4").replace(W / "animatic9.mp4")
    (D / "new.mp4").replace(W / "new9.mp4")
    verify_review()


def verify_review():
    for name, start, stop in [("animatic9", 0, math.ceil(END * 24)), ("new9", START, STOP)]:
        clip = W / f"{name}.mp4"

        def audio_hash(path):
            return subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(path),
                    "-map",
                    "0:a",
                    "-c:a",
                    "copy",
                    "-f",
                    "hash",
                    "-",
                ]
            )

        assert audio_hash(clip) == audio_hash(W / (name[:-1] + "8.mp4"))
        video, audio = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(clip)]
            )
        )["streams"]
        assert (
            video["width"],
            video["height"],
            video["avg_frame_rate"],
            int(video["nb_frames"]),
        ) == (360, 640, "24/1", stop - start)
        assert (audio["codec_name"], audio["channels"], audio["sample_rate"]) == ("aac", 2, "48000")
        assert abs(float(audio["duration"]) - (stop - start) / 24) < 0.003
        v = cv2.VideoCapture(str(clip), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
        sheet = Image.new("RGB", (8 * 316, 8 * 586), "#101927")
        draw = ImageDraw.Draw(sheet)
        for k in range(start, stop):
            ok, pic = v.read()
            assert ok
            if (k - start) % 12:
                continue
            idx = (k - start) // 12
            x, y = idx % 8 * 316, idx // 8 * 586
            img = Image.fromarray(pic[:, :, ::-1])
            if name == "new9":
                sheet.paste(img.resize((306, 544), Image.Resampling.LANCZOS), (x + 5, y + 3))
                draw.text(
                    (x + 10, y + 550),
                    f"{(k-start)/24:04.1f}s   {shot(k/24)}   F{k}",
                    font=font(23),
                    fill="#e5f1ff",
                )
            else:
                img.resize((136, 242)).save(D / f"watch{idx:03d}.jpg", quality=93)
        assert not v.read()[0]
        v.release()
        if name == "new9":
            sheet.save(W / "new9_sheet.jpg", quality=94, subsampling=0)
        print(name, stop - start, video["duration"], audio["duration"])


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["review"]:
        args = [*("draft-" + n for n in INSERT), *LOOK, "assemble"]
    for name in args:
        if name.startswith("draft-"):
            draft(name[6:])
        elif name == "assemble":
            assembled()
        elif name == "verify":
            verify_review()
        else:
            still(name)
