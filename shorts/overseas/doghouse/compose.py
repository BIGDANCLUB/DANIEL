"""Overlay the directing cues and multiplex complete frames with the mastered voice."""

import subprocess, hashlib, wave, json, bisect, os
from functools import lru_cache
from math import ceil, floor, cos, pi, sin
import numpy as np
from PIL import Image, ImageDraw
from film import (
    WORK,
    OUT,
    LINES,
    TIMING,
    DURATION,
    ANCHORS,
    camera,
    cue,
    kennel,
    parser,
    frame_numbers,
    directory,
    ease,
    between,
    mix,
    TUBE,
)
from house import rod
from motion import track
from captions import Captions

RINGS = {l["ring"] for l in LINES}
ARROWS = {l["arrow"] for l in LINES}
WORDS = [w for l in TIMING["lines"] for w in l["words"]]


@lru_cache(8)
def slots(fps):
    # Start one or two frames early. Reserve two full frames per word in the final.
    indices = [max(0, floor(w["start"] * fps + 1e-7) - 1) for w in WORDS]
    minimum = 2 if fps >= 30 else 1
    if fps * DURATION >= len(indices):
        for i in range(len(indices) - 2, -1, -1):
            indices[i] = min(indices[i], indices[i + 1] - minimum)
        for i in range(len(indices)):
            indices[i] = max(0 if not i else indices[i - 1] + minimum, indices[i])
    return indices


def paw(cap, xy, theta, size):
    for u, v, r in [
        (0, 0.17, 0.30),
        (-0.34, -0.08, 0.118),
        (-0.135, -0.30, 0.127),
        (0.135, -0.30, 0.127),
        (0.34, -0.08, 0.118),
    ]:
        center = (
            xy
            + np.array(
                [cos(theta) * u + sin(theta) * v, -sin(theta) * u + cos(theta) * v]
            )
            * size
        )
        d = ImageDraw.Draw(cap.image)
        for rr, col in [(size * r + 2.6, "#ffecb4"), (size * r, "#773e38")]:
            d.ellipse(tuple(np.r_[center - rr, center + rr] * cap.scale), fill=col)


def diagram(cap, t):
    cam = camera(t)
    c, p = kennel(t)

    def screen(x, y, z):
        return cam.project(p + [x, y, z])

    def ring(event, a, b, pos, radii):
        if event in RINGS and a <= t < b:
            cap.ring(pos, radii, (t - a) * 30, (b - t) * 30)

    def fly(event, a, b, start, end, d=0.54, weight=17):
        if event not in ARROWS or not a <= t < b:
            return
        u = ease(t, a, a + d)
        v = ease(t, b - 0.27, b)
        if u - v > 0.13:
            tail, tip = mix(start, end, v), mix(start, end, u)
            if event in ("change", "straight", "passage", "corner", "gust", "breeze"):
                cap.wind(tail, tip, (t - a) * 1.65, max(19, weight))
            else:
                cap.arrow(tail, tip, weight)

    def name(a, b, text, x=502, y=331, kind="name"):
        if a <= t < b:
            cap.label(text, kind, (x, y), int((t - a) * 30), round((b - t) * 30, 2))

    # White headings and yellow names use the approved Figtree master.
    for i, (a, b) in enumerate(zip(ANCHORS, ANCHORS[1:])):
        l = LINES[i]
        title = l["heading"]
        if not title or (i and LINES[i - 1]["heading"] == title):
            continue
        j = i + 1
        while j < len(LINES) and LINES[j]["heading"] == title:
            j += 1
        start = {"SUMMER": 145.18, "BELOW FREEZING": 151.52}.get(title, a - 0.15)
        if start <= t < ANCHORS[j]:
            name(
                start,
                min(ANCHORS[j], 157.26) if title == "BELOW FREEZING" else ANCHORS[j],
                title,
                501,
                245 if title in ("WINTER", "BELOW FREEZING", "BEDDING") else 331,
                "heading",
            )
    for i, a, b, y in [
        (7, 33.32, 37.49, 314),
        (9, 40.12, 45.44, 265),
        (12, 57.52, 61.14, 218),
        (20, 95.23, 103.87, 262),
        (22, 105.07, 108.44, 329),
        (23, 109.91, 113.03, 285),
        (24, 113.37, 116.99, 266),
        (25, 120.18, 123.44, 350),
        (27, 128.21, 132.35, 248),
        (29, 139.49, 142.74, 318),
        (31, 154.03, 157.22, 397),
    ]:
        name(a, b, LINES[i]["label"], 502, y, "action" if i == 9 else "name")
    if t < 12:
        ring("puddle", 8.72, 11.52, cam.project([-2.08, 1.69, 0.052]), (178, 77))
    if 17.53 < t < 20.81:
        ring("base", 17.53, 20.81, screen(0.397, 0, 0.029), (225, 80))
    if 21.78 <= t < 27.61:
        a = screen(0.304, -0.036, 0.0)
        b = screen(0.304, -0.036, c.lift)
        ix = int((t - 21.78) * 30)
        end = (27.61 - t) * 30
        cap.dimension(a, b, *LINES[5]["label"].split(" / "), a + [-201, -75], ix, end)
        for word, pos in [("FLOOR", b + [172, -40]), ("GROUND", a + [172, 47])]:
            cap.label(word, "cm", pos, ix - 3, end)
    if 29.11 < t < 31.8:
        for k in range(2):
            x = -0.48 + 0.58 * k
            fly(
                "runoff",
                29.12 + k * 0.26,
                31.76,
                screen(x, -0.025, c.top + 0.168),
                screen(x, 1.25, c.top + 0.03),
                0.78,
            )
    if 33.22 < t < 37.67:
        ring("eave", 33.27, 37.56, screen(-0.32, -c.eave, c.top + 0.06), (123, 56))
    if 65.99 < t < 67.71:
        ring(
            "lip",
            66.04,
            67.66,
            screen(0, -0.012, c.floor + c.sill - 0.014),
            (0.253 * 1080 / cam.span, 51),
        )
    if 71.63 < t < 75.62:
        for j in range(2):
            a = 71.68 + j * 1.77
            fly(
                "gust",
                a,
                a + 1.58,
                screen(-0.414, -0.46, 0.217),
                screen(-0.209, -0.077, 0.437),
                0.68,
                14,
            )
    if 77.6 < t < 85.87:
        # The direction change reads on the left, clear of the Shorts controls.
        fly(
            "change",
            77.69,
            80.82,
            screen(-0.811, 1.25, 0.23),
            screen(-0.811, -0.11, 0.23),
            1.04,
        )
        fly(
            "change",
            81.12,
            82.68,
            screen(-0.811, -0.39, 0.23),
            screen(-0.811, 0.98, 0.23),
            0.7,
        )
        fly(
            "straight",
            82.65,
            84.44,
            screen(0, -0.408, 0.23),
            screen(0, 0.248 - 0.202 * ease(t, 83.54, 84.45), 0.23),
            0.73,
            21,
        )
    if 87.14 < t < 89.41:
        ring("offset", 87.15, 89.28, screen(c.entry, 0.012, 0.204), (159, 42))
    if "prints" in ARROWS and 90.24 < t < 97.41:
        for i, u in enumerate(np.linspace(0.011, 1.204, 8)):
            s = 0.403 + u
            pos, ang = track(s)
            pos[0] += 0.046 * (-1) ** i * cos(ang)
            pos[1] += 0.046 * (-1) ** i * sin(ang)
            f = ease(t, 91.31 + i * 0.327, 91.49 + i * 0.327) * (
                1 - ease(t, 95.49 + i * 0.061, 96.02 + i * 0.061)
            )
            if f > 0.06:
                paw(cap, cam.project(p + pos), ang, 49 * f)
    if 95.26 < t < 98.97 or 158.88 < t < 160.86:
        pt = screen(c.split, 0.313, c.floor + 0.553)
        ring("partition", 95.79, 98.97, pt, (74, 214))
        ring("recap", 158.94, 160.86, pt, (74, 214))
    if 98.84 < t < 103.91:
        for j in range(2):
            a = 98.91 + j * 2.31
            fly(
                "passage",
                a,
                a + 2.26,
                screen(c.entry, -0.405, 0.24),
                screen(c.entry, 1.084, 0.246),
                0.71,
                21,
            )
    if 119.93 < t < 123.38:
        vent = screen(-0.27, c.depth - 0.07, c.top - c.pitch * c.depth - 0.156)
        ring(
            "vent",
            120.18,
            123.31,
            vent,
            (0.18 * 1080 / cam.span, 0.077 * 1080 / cam.span),
        )
        for j in range(2):
            a = 120.78 + j * 1.09
            fly("vapor", a, a + 1.05, vent + [0.0, 247], vent + [0, 107], 0.43, 14)
            fly(
                "vapor",
                a + 0.18,
                a + 1.19,
                vent + [0.0, -121],
                vent + [75, -264],
                0.42,
                13,
            )
    if 128.3 < t < 132.47 and c.roof is not None:
        a, b = [cam.project(p + q) for q in rod(c)]
        ring(
            "stay",
            128.36,
            131.87,
            (a + b) / 2,
            (abs(b[0] - a[0]) * 0.5 + 49, abs(b[1] - a[1]) * 0.5 + 32),
        )
    if 139.51 < t < 142.59:
        ring("tube", 139.59, 142.41, cam.project(TUBE[2]), (133, 63))
    if 148.52 < t < 150.14:
        fly(
            "breeze",
            148.54,
            150.1,
            screen(-0.28, -0.52, 0.337),
            screen(c.entry, -0.04, 0.452),
            0.58,
            13,
        )
    if 161.12 < t < 162.72:
        a = screen(c.entry, -0.18, 0.2)
        b = screen(c.entry, 0.88, 0.2)
        fly("corner", 161.18, 162.7, a, b, 0.62)
        fly("corner", 161.93, 162.69, b, screen(0.021, 0.88, 0.2), 0.37, 13)


def decorate(image, sec, fps):
    cap = Captions(image)
    diagram(cap, cue(sec))
    s = slots(fps)
    frame = round(sec * fps)
    i = max(0, bisect.bisect_right(s, frame) - 1)
    t = cue(sec)
    overhead = max(between(t, 75.5, 105, 1.5), between(t, 158, 163, 0.86))
    aside = between(t, 84.69, 91.62, 0.92)
    low = max(
        overhead,
        between(t, 39.26, 49.67, 1.65),
        between(t, 66.1, 74.61, 1.75),
        between(t, 127, 132.21, 1),
    )
    xy = (540 - 321 * aside, 1349 + 103 * low)
    cap.label(
        WORDS[i]["word"],
        xy=xy,
        max_right=412 if aside > 0.95 else 948,
        age=round((frame - s[i]) * 30 / fps, 5),
    )
    return cap.report


def soundtrack():
    # Original foley made from filtered noise, plucked harmonics and pitch sweeps.
    path = WORK / "voice/Orus.wav"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == TIMING["sha256"]
    with wave.open(str(path)) as w:
        rate = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768.0
    rng = np.random.default_rng(4288)
    fx = np.zeros_like(x)

    def sound(start, dur, amp, freq=0, sweep=0, band=(1, 24), sustain=False):
        n = round(dur * rate)
        t = np.arange(n) / rate
        if freq:
            phase = 2 * pi * (t * freq + 0.5 * sweep * t * t)
            sig = np.sin(phase) + 0.21 * np.sin(phase * 2.015)
        else:
            raw = rng.normal(size=n)

            def avg(size):
                q = np.cumsum(np.pad(raw, (size, 0)))
                return (q[size:] - q[:-size]) / size

            sig = avg(band[0]) - avg(band[1])
        sig *= amp / max(0.0001, np.std(sig))
        envelope = (
            np.sin(pi * t / dur) ** 1.33
            if sustain
            else np.minimum(1, t / 0.004) * np.exp(-6 * t / dur)
        )
        k = round(start * rate)
        fx[k : k + n] += sig * envelope

    for a, d in [(3.27, 9.17), (29.02, 4.24)]:
        sound(a, d, 0.011, band=(3, 42), sustain=True)
        for i in range(int(d * 11)):
            s = rng.uniform(0.04, d - 0.14)
            sound(a + s, 0.084, 0.007 * sin(pi * s / d), rng.uniform(410, 1750), -900)
    for t in [6.81, 8.54, 10.26]:
        sound(t, 0.184, 0.045, 590, 3700)
        sound(t + 0.05, 0.164, 0.018, 1430, -2540)
    for t in [
        1.34,
        1.72,
        2.08,
        2.45,
        3.15,
        4.17,
        8.89,
        9.85,
        13.22,
        13.63,
        14.1,
        14.47,
        15.93,
        21.87,
        33.89,
        38.16,
        39.23,
        42.04,
        43.26,
        44.21,
        64.42,
        68.08,
        87.93,
        89.28,
        90.34,
        90.88,
        91.43,
        92.14,
        92.6,
        93.02,
        93.52,
        95.9,
        108.79,
        111.91,
        114.8,
        120.27,
        128.29,
        133.52,
        134.03,
        140.65,
        148.21,
        153.04,
        153.6,
        154.17,
        154.74,
        155.38,
        155.91,
    ]:
        sound(t, 0.14, 0.028, band=(9, 51))
        sound(t, 0.17, 0.026, rng.uniform(112, 182), -190)
    for t, d in [
        (71.59, 3.9),
        (77.63, 2.05),
        (81.31, 3.33),
        (99.25, 1.58),
        (101.62, 1.34),
        (148.5, 1.5),
        (161.27, 1.36),
    ]:
        sound(t, d, 0.021, band=(52, 211), sustain=True)
    for t in [
        57.85,
        58.26,
        58.54,
        62.34,
        63.13,
        68.2,
        94.41,
        106.68,
        108.65,
        130.58,
        131.14,
        131.82,
        132.13,
    ]:
        sound(t, 0.44, 0.012, band=(2, 8), sustain=True)
    for t in [143.34, 143.67, 143.98, 144.27, 150.32, 150.61]:
        sound(t, 0.122, 0.017, 432, 2800)
    out = WORK / "voice/mix.wav"
    # A range export may run while ffmpeg is still reading the full soundtrack.
    pending = out.with_name(f"mix.{os.getpid()}.wav")
    raw = np.rint(np.clip(x + fx, -1, 0.9999) * 32767).astype("<i2").tobytes()
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "s16le",
            "-ar",
            str(rate),
            "-ac",
            "1",
            "-i",
            "-",
            "-af",
            "highpass=f=65,aresample=96000,volume=4.5dB,alimiter=limit=0.79:attack=4:release=45:level=0:latency=1",
            "-ar",
            "48000",
            str(pending),
        ],
        input=raw,
        check=True,
    )
    pending.replace(out)
    return out


def sheets(path, fps, count, start=0, step=2, prefix="animatic"):
    # Decode the delivered stream, selecting the nearest frame to each requested second.
    width, height = 252, 448
    ids = [
        round(t * fps)
        for t in range(0, ceil(count / fps), step)
        if round(t * fps) < count
    ]
    select = "select=" + "+".join(f"eq(n\\,{i})" for i in ids)
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-threads",
        "2",
        "-i",
        str(path),
        "-vf",
        f"{select},scale={width}:{height}:flags=lanczos",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    cols, rows = 5, 4
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for j, num in enumerate(ids):
            i = j % (cols * rows)
            if not i:
                canvas = Image.new(
                    "RGB",
                    (
                        cols * (width + 3),
                        ceil(min(cols * rows, len(ids) - j) / cols) * (height + 25),
                    ),
                    (28, 31, 38),
                )
            buf = proc.stdout.read(width * height * 3)
            shot = Image.frombytes("RGB", (width, height), buf)
            x, y = i % cols * (width + 3), i // cols * (height + 25)
            canvas.paste(shot, (x, y))
            t = start + num / fps
            scene = TIMING["lines"][max(0, bisect.bisect_right(ANCHORS, cue(t)) - 1)][
                "scene"
            ]
            ImageDraw.Draw(canvas).text(
                (x + 6, y + height + 4),
                f"{int(t)//60:02d}:{int(t)%60:02d}   {scene}",
                fill="white",
                font_size=15,
            )
            if i == cols * rows - 1 or j == len(ids) - 1:
                canvas.save(
                    OUT / f"{prefix}_sheet_{j//(cols*rows)+1:02d}.jpg",
                    quality=94,
                    subsampling=0,
                )
        assert proc.wait() == 0


def compose(args):
    w, fps = args.width, args.fps
    h = round(w * 8 / 9) * 2
    frame_ids = frame_numbers(args)
    source = directory(w, fps)
    full = frame_ids.start == 0 and frame_ids.stop == ceil(DURATION * fps - 1e-6)
    draft = full and w == 540 and fps == 15
    path = args.output or OUT / (
        "DH-001_animatic.mp4"
        if draft
        else f"DH-001_{w}_{fps:g}_{frame_ids.start}-{frame_ids.stop}.mp4"
    )
    assert len(frame_ids) > 0 and w > 0
    path.parent.mkdir(parents=True, exist_ok=True)
    audio = soundtrack()
    temp = path.with_suffix(".part.mp4")
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-framerate",
        str(fps),
        "-i",
        "-",
        "-ss",
        str(frame_ids.start / fps),
        "-t",
        str(len(frame_ids) / fps),
        "-i",
        str(audio),
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p" if w % 2 == 0 else "yuv444p",
        "-colorspace",
        "bt709",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    log = []
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in frame_ids:
            if i % 300 == 0:
                print("composing", i, flush=True)
            with Image.open(source / f"{i:06}.png") as pic:
                rows = decorate(pic, i / fps, fps)
                log.append([i, rows])
                proc.stdin.write(pic.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("ffmpeg failed")
    streams = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,duration",
                "-of",
                "json",
                str(temp),
            ]
        )
    )["streams"]
    lengths = {s["codec_type"]: float(s["duration"]) for s in streams}
    expected = len(frame_ids) / fps
    if (
        abs(lengths["video"] - expected) > 0.002
        or abs(lengths["audio"] - min(expected, DURATION - frame_ids.start / fps))
        > 0.025
    ):
        raise RuntimeError(
            f"Unexpected stream durations: {lengths}, expected {expected}"
        )
    temp.replace(path)
    if draft:
        (WORK / "animatic").mkdir(exist_ok=True)
        (WORK / "animatic/labels.json").write_text(json.dumps(log))
        sheets(path, fps, len(frame_ids))
    print(path, flush=True)


if __name__ == "__main__":
    compose(parser().parse_args())
