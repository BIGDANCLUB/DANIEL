"""Overlay the directing cues and multiplex complete frames with the mastered voice."""

import subprocess, json, bisect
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
)
from motion import track
from edit import START
from captions import Captions

WORDS = [w for l in TIMING["lines"] for w in l["words"]]


@lru_cache(8)
def slots(fps):
    # Start one or two frames early. Reserve two full frames per word in the final.
    indices = [max(0, floor(w["start"] * fps + 1e-7) - 1) for w in WORDS]
    indices[0] = 0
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


@lru_cache(1)
def light():
    y, x = np.ogrid[-1:1:320j, -1:1:320j]
    a = np.maximum(0, 1 - x * x - y * y) ** 1.55
    return Image.fromarray((a * 255).astype("uint8"))


def blueprint(cap, t):
    # Draw to the same scale and orientation as the following overhead shot.
    k = ease(t, 170, 170.24) * (1 - ease(t, 172.76, 173))
    scale = cap.scale
    im = cap.image
    sheet = im.copy()
    d = ImageDraw.Draw(sheet, "RGBA")

    def path(points, col, w):
        d.line(
            [tuple(np.array(q) * scale) for q in points],
            col,
            round(scale * w),
            joint="curve",
        )

    d.rounded_rectangle(
        tuple(np.array([42, 241, 1038, 1260]) * scale),
        radius=round(19 * scale),
        fill="#174772",
        outline="#f5e6be",
        width=round(10 * scale),
    )
    for x in range(60, 1030, 40):
        path([(x, 256), (x, 1244)], (103, 210, 255, 60), 2)
    for y in range(270, 1240, 40):
        path([(56, y), (1026, y)], (103, 210, 255, 60), 2)
    left, right, back, front = 119, 961, 367, 1092
    door = 540 + 242 * ease(t, 170.62, 171.51)
    for w, col in [(31, "#dbfcff"), (15, "#477fa2")]:
        path(
            [
                (door - 129, front),
                (left, front),
                (left, back),
                (right, back),
                (right, front),
                (door + 129, front),
            ],
            col,
            w,
        )
        for x in (door - 129, door + 129):
            path([(x, front - 34), (x, front + 32)], col, w)
    v = ease(t, 171.49, 172.21)
    if v:
        path([(621, front), (621, front - v * 342)], "#ffc834", 51)
        path([(621, front), (621, front - v * 342)], "#ffefae", 21)
    for j, pts in enumerate(
        [[(782, 1191), (782, 554)], [(782, 554), (375, 554)], [(375, 554), (375, 815)]]
    ):
        q = ease(t, 172.04 + j * 0.16, 172.38 + j * 0.16)
        if q:
            path([pts[0], mix(np.array(pts[0]), np.array(pts[1]), q)], "#ffcb48", 12)
    if t > 172.48:
        from copy import copy

        dst = copy(cap)
        dst.image = sheet
        paw(dst, np.array([375, 841]), pi, 126 * ease(t, 172.48, 172.72))
    im.paste(Image.blend(im, sheet, k))


def diagram(cap, sec):
    t = cue(sec)
    from film import blocking
    from effects import BOWL
    from look import rz

    cam = camera(t)
    c, p = kennel(t)

    def screen(x, y, z):
        return cam.project(p + [x, y, z])

    def ring(a, b, pt, rx, ry):
        if a <= t < b:
            cap.ring(pt, (rx, ry), (t - a) * 30, (b - t) * 30)

    def arrow(a, b, A, B, d=0.54, w=19, heat=False):
        if not a <= t < b:
            return
        k = ease(t, a, a + d)
        j = ease(t, b - 0.24, b)
        if k - j > 0.08:
            cap.wind(mix(A, B, j), mix(A, B, k), (t - a) * 1.65, w, heat)

    def glow(pt, rx, ry, power=0.53, blue=False):
        if power <= 0 or min(rx, ry) < 2:
            return
        im = cap.image
        s = cap.scale
        left, top = np.round((pt - [rx, ry]) * s).astype(int)
        size = round(2 * rx * s), round(2 * ry * s)
        mask = (
            light().point(lambda v: v * power).resize(size, Image.Resampling.BILINEAR)
        )
        area = (left, top, left + size[0], top + size[1])
        layer = im.crop(area)
        # Preserve the black outlines and brown fur under the warm pool of light.
        layer = layer.point(
            [
                min(255, round(i * f))
                for f in ((0.63, 0.89, 1.36) if blue else (1.92, 1.28, 0.74))
                for i in range(256)
            ]
        )
        im.paste(layer, area, mask)
        im.paste("#589aed" if blue else "#ff9821", area, mask.point(lambda x: x * 0.32))

    def steam(A, B, n, k=1):
        if k <= 0:
            return
        s = cap.scale
        d = ImageDraw.Draw(cap.image, "RGBA")
        for j in range(n):
            u = (t * 0.93 + j * 0.231) % 1
            xy = mix(A, B, u) + [sin(u * 6 + j * 3) * u * 37, cos(j) * u * 23]
            r = (5 + u * 17) * (1 + 0.38 * sin(j * 6.8)) * k
            d.ellipse(
                tuple(np.r_[xy - r, xy + r] * s),
                fill=(248, 253, 255, int(206 * k * sin(pi * u) ** 0.6)),
            )

    def breath(k=1):
        if k <= 0:
            return
        rig = blocking(t, c, p)
        if not rig:
            return
        r, pos, yaw, _ = rig
        A = cam.project(pos + rz(yaw) @ (r.head + r.axes[-1] @ [0, 0.178, -0.042]))
        steam(A, A + [-150, -97], 17, k * (0.66 + 0.31 * cos(6 * t)))

    if 5.17 <= t < 5.92:
        from opening import sparkle

        sparkle(cap, t, screen)
    # Chapter names are held back until after the visual proof.
    if 36.4 <= t <= 49:
        k = ease(t, 45, 46.94)
        pt = screen(0, 0.645, 0.277)
        glow(pt, 960, 831, between(t, 36.4, 46.39, 0.65) * 0.87, True)
        glow(pt, 138 + 513 * k, 126 + 498 * k, 0.95)
        breath(between(t, 37, 44, 0.37))
    if 51 < t < 63.38:
        k = between(t, 51.77, 57.96, 0.57)
        glow(screen(-0.171, 0.6, 0.34), 823, 583, k * 0.81, True)
        breath(k)
        glow(screen(0.02, 0.627, 0.321), 634, 517, ease(t, 58.41, 61.09))
        for a in (53.03, 53.50):
            if a <= t < a + 0.23:
                for j in range(3):
                    pt = screen(-0.115, 0.441, 0.18)
                    vec = np.array([cos(j * 0.74 - 0.7), sin(j * 0.74 - 0.7)])
                    cap.stroke(
                        [pt + vec * 41, pt + vec * (103 - 160 * (t - a))], 10, "#fffddc"
                    )
    if 72.28 <= t < 86.4:
        breath(max(between(t, 72.41, 75.4), between(t, 84.3, 86.29)))
        glow(screen(0, 0.742, c.bed), 392, 371, 0.77 * between(t, 78.46, 84.38, 0.74))
    if 95.1 < t < 98.73:
        glow(screen(-0.306, 0.573, c.bed), 263, 327, ease(t, 95.12, 95.89) * 0.85)
    if 109.61 <= t < 119.34:
        k = 1 - between(t, 109.63, 117.56, 1.35)
        if 112.76 < t < 116.21:
            k = 0
        glow(
            screen(-0.241, 0.658, 0.353),
            111 + 299 * k,
            129 + 247 * k,
            0.97 if k else 0.22,
        )
        for j, y in enumerate([0.31, 0.943]):
            arrow(
                109.65 + j * 0.21,
                112.64,
                screen(-0.434, y, 0.427),
                screen(-1.032, y, 0.472),
                0.81,
                22,
                True,
            )
            arrow(
                116.24,
                117.06,
                screen(-0.42, y, 0.462),
                screen(-0.621, y, 0.462),
                0.36,
                18,
                True,
            )
            arrow(
                116.98,
                118.34,
                screen(-0.616, y, 0.462),
                screen(-0.33, y + (0.12 if j else -0.189), 0.503),
                0.44,
                18,
                True,
            )
    if 119 < t < 129.56:
        vent = screen(-0.27, 1.151, 0.654)
        k = between(t, 119.13, 127.81, 0.84)
        steam(
            screen(-0.238, 0.306, 0.517),
            vent,
            21,
            k * (1 - between(t, 121.54, 122.75, 0.27)),
        )
        if 120.91 < t < 122.78:
            breath(0.54)
        steam(
            screen(-0.27, 1.225, 0.656),
            screen(-0.12, 1.45, 0.998),
            34,
            between(t, 125.72, 129.54, 0.49),
        )
    if 149.16 < t < 151.94:
        pt = screen(0, 0.46, 1.035)
        k = between(t, 148.87, 151.94, 0.48)
        glow(pt, 537, 279, 0.79 * k)
        for i in range(5):
            a = np.linspace(0, 1, 41)
            q = np.stack(
                [
                    pt[0] + (i - 2) * 101 + 13 * np.sin(a * 7 + t * 9 + i),
                    pt[1] - a * 136,
                ],
                1,
            )
            cap.stroke(q, max(0.8, k * 9), "#ffd870")
    if 156.94 < t < 158.95:
        breath()
    ring(6.71, 7.99, screen(0.221, 0.345, c.floor), 152, 71)
    if 9.47 < t < 11.39:
        glow(screen(0.21, 0.603, c.bed), 470, 410, 0.48 * ease(t, 9.47, 10.53))
    if 168 <= t < 170:
        arrow(168, 170, screen(0, -0.38, 0.23), screen(0, 0.34, 0.23), 0.81, 22)
        breath()
    if 170 <= t < 173:
        blueprint(cap, t)
    if 173 <= t < 175:
        ring(173.1, 174.98, screen(0, 0, 0.492), 177, 212)
    ring(12.37, 15.48, screen(0.062, 0.111, 0.06), 249, 93)
    if 16.81 <= t < 19.28:
        a = screen(0.23, -0.036, 0)
        b = screen(0.23, -0.036, c.lift)
        cap.dimension(
            a,
            b,
            "2 in+",
            "5 cm+",
            a + [-176, 116],
            int((t - 16.81) * 30),
            (19.28 - t) * 30,
        )
    arrow(
        19, 20.57, screen(0.132, -0.046, 0.048), screen(0.657, -0.046, 0.048), 0.69, 14
    )
    ring(23.82, 25.36, screen(0, 0.625, c.top + 0.108), 272, 126)
    if 25.83 <= t < 27.37:
        r, pos, yaw, _ = blocking(t, c, p)
        q = pos + rz(yaw) @ r.head + [0, -0.02, 0.115]
        q[2] += (c.top - q[2] - 0.014) * (1 - ease(t, 26.13, 27.01) ** 2)
        ring(25.83, 27.37, cam.project(q), 91, 85)
    for j in range(2):
        x = -0.37 + j * 0.69
        if 29.29 + 0.18 * j < t < 31.39:
            a = screen(x, 0.018, c.top + 0.214)
            b = screen(x, 1.225, c.top + 0.084)
            k = ease(t, 29.29 + 0.18 * j, 29.96 + 0.18 * j)
            if k > 0.18:
                cap.arrow(a, mix(a, b, k), 17)
    if 31.64 < t < 34.18:
        # A dry patch directly under the overhang.
        glow(screen(0, -0.069, 0.156), 173, 66, 0.32 * between(t, 31.64, 34.18))
    ring(40.03, 41.7, screen(0.723, 1.05, 0.221), 151, 228)
    ring(51.11, 54.61, screen(0.205, 0.566, 0.183), 218, 188)
    ring(65.17, 66.94, screen(-0.112, -0.269, 0.095), 143, 116)
    ring(73.72, 75.42, screen(0, 0.003, 0.491), 201, 249)
    for a in [72.51, 73.69]:
        arrow(
            a,
            a + (1.21 if a < 73 else 1.65),
            screen(-0.41, -0.6, 0.235),
            screen(-0.157, 0.07, 0.415),
            0.53,
        )
    arrow(75.91, 77.87, np.array([538, 341]), np.array([538, 554]), 0.43)
    arrow(77.67, 79.6, screen(-0.811, 1.23, 0.23), screen(-0.811, -0.092, 0.23), 0.89)
    arrow(82.54, 84.65, screen(-0.811, -0.38, 0.23), screen(-0.811, 1.03, 0.23), 0.81)
    arrow(
        83.93,
        86.73,
        screen(0, -0.404, 0.23),
        screen(0, 0.293 - 0.317 * ease(t, 85.02, 86.29), 0.23),
        0.77,
        22,
    )
    ring(84.96, 87.46, screen(0, 0.104, 0.23), 139, 207)
    if 92.11 < t < 96.4:
        for i, u in enumerate(np.linspace(0.011, 1.204, 8)):
            pos, ang = track(0.403 + u)
            pos[0] += 0.046 * (-1) ** i * cos(ang)
            pos[1] += 0.046 * (-1) ** i * sin(ang)
            f = ease(t, 92.47 + i * 0.217, 92.71 + i * 0.217) * (
                1 - ease(t, 95.11, 95.91)
            )
            if f > 0.06:
                paw(cap, cam.project(p + pos), ang, 49 * f)
    arrow(
        95.14, 97.01, screen(0.403, -0.405, 0.24), screen(0.403, 1.084, 0.24), 0.68, 23
    )
    ring(99.05, 100.05, screen(0, 0.014, 0.296), 196, 112)
    arrow(
        100.22, 101.92, screen(0, -0.28, 0.305), screen(-0.02, 0.213, 0.302), 0.66, 14
    )
    if 100.49 <= t < 102.05:
        breath(between(t, 100.51, 102.05))
    if 96.4 < t < 97.01:
        pt = screen(0.403, 1.091, 0.24)
        for j in range(3):
            a = pi * (1.2 + 0.30 * j)
            v = np.array([cos(a), sin(a)])
            cap.stroke([pt + v * 32, pt + v * (61 + 10 * sin(t * 13))], 8, "#fffaba")
    ring(110.31, 112.72, screen(-0.706, 0.723, 0.466), 52, 207)
    ring(122.71, 123.94, screen(-0.535, 1.13, 0.434), 119, 112)
    ring(131.09, 132.52, screen(-0.138, 0.917, 0.31), 183, 107)
    ring(139.51, 140.61, cam.project(BOWL + [0, 0, 0.059]), 168, 91)
    arrow(
        153.04,
        154.53,
        screen(-0.142, -0.633, 0.329),
        screen(0.231, -0.019, 0.551),
        0.68,
    )
    ring(149.36, 150.94, screen(0.046, 0.469, 0.974), 233, 83)
    ring(157.52, 158.89, screen(-0.214, -0.419, 0.274), 164, 158)
    # Captions are timed to the narration even in the quick recap.
    t = sec
    for i, l in enumerate(LINES):
        a, b = ANCHORS[i : i + 2]
        if l["heading"] and a <= t < b:
            cap.label(
                l["heading"], "heading", (501, 243), int((t - a) * 30), (b - t) * 30
            )
        if l["label"] and l["scene"] != "lift":
            if l["scene"] == "door":
                # Show the result as the fabric settles behind the dog.
                a, b = 127.24, 128.21
            if l["scene"] == "inside":
                a, b = START["porch"], START["loop"]
            if a <= t < b:
                cap.label(
                    l["label"],
                    "action" if l["scene"] == "turn" else "name",
                    (502, 375 if l["scene"] == "inside" else 257),
                    int((t - a) * 30),
                    (b - t) * 30,
                )


@lru_cache(8)
def dog_slots(fps):
    if fps != 30:
        return slots(fps)
    # Isotonic regression on start - 3*i. Move tight clusters in both directions.
    blocks = []
    for i, w in enumerate(WORDS):
        blocks.append((w["start"] * fps - 1 - 3 * i if i else 0, 1))
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            b, n = blocks.pop()
            a, m = blocks.pop()
            blocks.append(((a * m + b * n) / (m + n), m + n))
    result = []
    for value, n in blocks:
        start = max(0, min(round(value), round(DURATION * fps) - 3 * len(WORDS)))
        result.extend(start + 3 * i for i in range(len(result), len(result) + n))
    return result


def decorate(image, sec, fps):
    cap = Captions(image)
    diagram(cap, sec)
    s = dog_slots(fps)
    frame = round(sec * fps)
    i = max(0, bisect.bisect_right(s, frame) - 1)
    t = cue(sec)
    low = max(
        between(t, a, b, 0.76)
        for a, b in [
            (34.33, 49.16),
            (63.2, 70.14),
            (75.34, 110.81),
            (123, 139.12),
            (149.27, 153.56),
            (165.99, 173.04),
        ]
    )
    aside = max(
        between(t, 86.41, 93.34, 0.68),
        between(t, 123.87, 127.81, 0.66),
        between(t, 65.24, 68.24, 0.43),
    )
    cap.label(
        WORDS[i]["word"],
        xy=(540 - 311 * aside, 1349 + 103 * low),
        max_right=412 if aside > 0.93 else 948,
        age=round((frame - s[i]) * 30 / fps, 5),
    )
    return cap.report


def soundtrack():
    from mix import FINAL, synth

    FINAL.mkdir(exist_ok=True)
    if (
        not (FINAL / "mix.wav").exists()
        or (FINAL / "mix.wav").stat().st_mtime
        < (WORK / "voice/Orus.wav").stat().st_mtime
    ):
        synth()
    return FINAL / "mix.wav"


def sheets(path, fps, count, start=0, step=2, prefix="v3_animatic"):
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
            scene = TIMING["lines"][max(0, bisect.bisect_right(ANCHORS, t) - 1)][
                "scene"
            ]
            ImageDraw.Draw(canvas).text(
                (x + 6, y + height + 4),
                f"{int(t) // 60:02d}:{int(t) % 60:02d}   {scene}",
                fill="white",
                font_size=15,
            )
            if i == cols * rows - 1 or j == len(ids) - 1:
                canvas.save(
                    OUT / f"{prefix}_sheet_{j // (cols * rows) + 1:02d}.jpg",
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
        "DH-001_v3_animatic.mp4"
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
        (WORK / "v3_animatic").mkdir(exist_ok=True)
        (WORK / "v3_animatic/labels.json").write_text(json.dumps(log))
        sheets(path, fps, len(frame_ids))
    print(path, flush=True)


if __name__ == "__main__":
    compose(parser().parse_args())
