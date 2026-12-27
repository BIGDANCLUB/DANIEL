"""Finish, encode and verify a cut without holding the whole shot in RAM."""

from script import SHOTS
import cv2
import numpy as np
import subprocess
from stability import stream
from olive import read_mask, finish
from overlay import process, captions

FPS = 24


def read(folder, k):
    raw = cv2.imread(str(folder / f"{k}.png"))
    if raw is None or raw.shape != (1280, 720, 3):
        raise ValueError(f"Missing frame {folder.name} {k}")
    return cv2.cvtColor(raw, cv2.COLOR_BGR2RGB)


def graded(n, k, raw, folder):
    return finish(process(raw, k / FPS, False, False), read_mask(folder, k), n)


def check(path, keys, inspect=None):
    v = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    try:
        if v.get(cv2.CAP_PROP_FPS) != FPS:
            raise ValueError(f"{path}: wrong fps")
        for k in keys:
            ok, frame = v.read()
            if not ok or frame.shape != (1920, 1080, 3):
                raise ValueError(f"{path}: missing or invalid frame {k}")
            if inspect:
                inspect(k, frame[:, :, ::-1])
        if v.read()[0]:
            raise ValueError(f"{path}: extra frames")
    finally:
        v.release()


def encode(n, keys, folder, path, labels=True, review=None, inspect=None, crf="14"):
    pending = path.with_suffix(".partial.mp4")
    cmd = [
        "ffmpeg",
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
        "1080x1920",
        "-framerate",
        "24",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "fast",
        "-crf",
        crf,
        "-video_track_timescale",
        "24000",
        "-movflags",
        "+faststart",
        str(pending),
    ]
    a, b = SHOTS[n]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for k, pic in zip(keys, stream(read(folder, j) for j in keys), strict=True):
            frame = graded(n, k, pic, folder)
            if review:
                review(k, frame)
            if labels:
                frame = captions(frame, k / FPS, n, (k / FPS - a) / (b - a))
            pipe.stdin.write(frame.tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError(f"{n} encoder error")
    check(pending, keys, inspect)
    pending.replace(path)
