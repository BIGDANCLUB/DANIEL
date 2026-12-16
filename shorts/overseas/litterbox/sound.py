"""Short synthetic Foley cues keyed to the aligned voice. No music or samples."""

import hashlib
import json
import re
import subprocess
import wave

import numpy as np

from film import DURATION, SCENES, START, TIMING, W

RATE = 48000
N = round(RATE * DURATION)


def mix():
    rng = np.random.default_rng(8417)
    voice = W / "voice/flash/Orus.wav"
    assert hashlib.sha256(voice.read_bytes()).hexdigest() == TIMING["sha256"]
    with wave.open(str(voice)) as a:
        x = np.frombuffer(a.readframes(a.getnframes()), "<i2") / 32768
    assert len(x) * 2 == N
    fx = np.zeros((N, 2), np.float32)
    cues = []

    def beat(c, u=0):
        j = SCENES.index(c)
        return (START[j] * (1 - u) + u * START[j + 1]) / 30

    def add(start, duration, amp, shape, pan=0, decay=0):
        n = round(duration * RATE)
        u = np.arange(n) / n
        if isinstance(shape, tuple):
            y = rng.standard_normal(n)

            def avg(a, k):
                v = np.cumsum(np.pad(a, (k // 2, k - k // 2), mode="wrap"))
                return (v[k:] - v[:-k]) / k

            y = avg(y, shape[0]) - avg(y, shape[1])
            y /= np.std(y) + 1e-7
        else:
            a, b = shape[:2]
            f = a + (b - a) * u
            if len(shape) > 2:
                f += shape[2] * np.sin(u * duration * shape[3] * np.pi * 2)
            phase = np.cumsum(f) * (2 * np.pi / RATE)
            y = np.sin(phase) + 0.19 * np.sin(phase * 2)
        if decay:
            y *= (
                np.minimum(1, u * duration / 0.002)
                * np.exp(-decay * u)
                * np.minimum(1, (1 - u) * duration / 0.008)
            )
        else:
            y *= np.sin(np.pi * u) ** 1.41
        i = round(start * RATE)
        n = min(N - i, n)
        fx[i : i + n] += amp * y[:n, None] * np.sqrt([1 - pan, 1 + pan])

    def event(name, c, p, d):
        t = beat(c, p)
        cues.append([name, t, d])
        return t

    def sand(c, a, b, action):
        d = beat(c, b) - beat(c, a)
        t = event(action, c, a, d)
        add(t, d, 0.021, (5, 16), -0.11)
        for dt in rng.uniform(0, d, round(d * 101)):
            h = rng.uniform(803, 3100)
            pan = rng.uniform(-0.38, 0.38)
            add(t + dt, 0.017, 0.022, [h, h * 0.7], pan, 5)
            add(t + dt, 0.044, 0.012, (2, 10), pan, 5)

    for c in ["pour", "more", "mix"]:
        sand(c, 0.16, 0.94, "pour")
    sand("clean", 0.06, 0.39, "pour")
    for c, n in [("dig", 3), ("cover", 2), ("dig2", 2), ("cover2", 2)]:
        for j in range(n):
            sand(
                c,
                (j + 0.047) / n,
                (j + 0.53) / n,
                "dig" if c.startswith("dig") else "cover",
            )
    for c in ["sound", "scrape", "thin"]:
        for j in range(3 if c != "thin" else 2):
            t = event(
                "scratch on plastic", c, 0.031 + j / (3 if c != "thin" else 2), 0.228
            )
            add(t, 0.224, 0.026, [1665, 592, 68, 41], 0.1)
            add(t, 0.22, 0.018, [2543, 1386, 60, 40], 0.1)
            add(t, 0.228, 0.025, (4, 12), 0.1)
    for c in ["scoop", "checkclean"]:
        sand(c, 0.05, 0.37, "scoop")
        t = event("scoop tap", c, 0.31, 0.13)
        for f in [451, 1074, 1407]:
            add(t, 0.127, 0.037, [f, f * 0.83], 0.18, 5)
    for c in ["sniff", "again"]:
        t = event("sniff", c, 0.29, 0.36)
        for j in [0, 0.18]:
            add(t + j, 0.141, 0.025, (3, 16), 0.15)
    t = event("sneeze", "sneeze", 0.153, 0.45)
    add(t, 0.173, 0.032, [550, 1037], 0.14)
    add(t + 0.087, 0.212, 0.043, [1376, 381, 83, 32], 0.16)
    add(t + 0.128, 0.285, 0.049, (4, 22), 0.12, 4)
    add(t + 0.167, 0.24, 0.035, (2, 9), 0.21)
    for c in ["soap", "mild"]:
        for j in range(4):
            t = event("suds", c, 0.042 + 0.243 * j, 0.26)
            add(t, 0.257, 0.019, (9, 27), 0.2 * np.sin(j))
            f = rng.uniform(630, 1230)
            add(t + 0.096, 0.068, 0.013, [f, f * 1.6], 0.02)
    for c, n in [
        ("front", 2),
        ("turn", 6),
        ("enter", 2),
        ("inside", 2),
        ("hurry", 8),
        ("near", 5),
        ("extra", 2),
        ("away", 3),
        ("bolt", 2),
        ("slow", 3),
        ("tail", 4),
        ("quiet", 2),
    ]:
        for j in range(n):
            t = event("paw", c, (j + 0.48) / n, 0.091)
            add(t, 0.083, 0.049, (21, 85), 0.13 * (-1) ** j, 6)
            add(t, 0.094, 0.035, [214, 102], 0.13 * (-1) ** j, 6)
    for c in ["swap", "hall", "corner", "step"]:
        t = event("tub", c, 0.75, 0.21)
        add(t, 0.205, 0.047, [258, 146], 0.09, 6)
        add(t, 0.121, 0.026, [574, 385], -0.1, 6)
        add(t, 0.124, 0.033, (8, 52), -0.13, 6)
    for c, p, b, g in [
        ("spin", 0.22, 0.995, 1),
        ("bolt", 0.002, 0.84, 0.84),
        ("rattle", 0.007, 0.84, 1),
        ("distant", 0.01, 0.86, 0.167),
        ("slow", 0, 0.99, 0.094),
    ]:
        d = beat(c, b) - beat(c, p)
        t = event("washer water", c, p, d)
        add(t, d, 0.021 * g, (39, 136), -0.53)
        add(t, d, 0.015 * g, (16, 40), -0.34)
        for dt in rng.uniform(0, d, round(d * 32)):
            f = rng.uniform(370, 780)
            add(t + dt, 0.066, 0.012 * g, [f, f * 1.46], -0.46)
        event("spin", c, p, d)
        add(t, d, 0.048 * g, [72 if c == "spin" else 116, 132, 9, 8], -0.4)
        add(t, d, 0.023 * g, [183, 228, 15, 8], -0.33)
        for j, dt in enumerate(np.arange(0.09, d, 0.127)):
            add(t + dt, 0.096, 0.068 * g, [159 + 41 * (j % 2), 85], -0.39, 4)
            add(t + dt + 0.014, 0.096, 0.034 * g, (13, 45), -0.45, 6)
            add(t + dt, 0.059, 0.018 * g, [782, 638], -0.49, 5)
    t = event("rewind", "rewind", 0.035, 1.27)
    add(t, 1.27, 0.021, [332, 1242, 89, 14], -0.09)
    add(t, 1.29, 0.017, (3, 17), 0.09)
    for c in ["perfect", "home", "morning"]:
        t = event("glint", c, 0.396, 0.38)
        for j, f in enumerate([1674, 2249, 3261]):
            add(t + 0.039 * j, 0.22, 0.014, [f, f * 0.98], 0.18, 4)
    for c in ["quiet", "different", "vet"]:
        d = beat(c, 0.96) - beat(c, 0.05)
        t = event("purr", c, 0.05, d)
        for j, dt in enumerate(np.arange(0, d, 0.038)):
            scale = 0.55 + 0.45 * abs(np.sin(dt * 4.2))
            add(t + dt, 0.047, 0.039 * scale, [106, 86], 0.072, 2.7)
            add(t + dt, 0.039, 0.019 * scale, (44, 131), -0.12, 2.8)
    # Duck gently for the narration, then oversample before peak limiting.
    power = np.sqrt(np.mean(x.reshape(-1, 240) ** 2, axis=1))
    env = np.maximum.reduce([np.roll(power, j) for j in range(-4, 11)])
    env = np.convolve(np.clip(env * 13, 0, 1), np.ones(7) / 7, "same")
    fx *= np.repeat(1 - 0.43 * env, 480)[:, None]
    (W / "cues.json").write_text(json.dumps(cues, indent=2))
    gain = 0.45
    for i in range(3):
        af = f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo];[vo][1:a]amix=inputs=2:duration=first:normalize=0,aresample=192000,volume={gain}dB,alimiter=limit=0.744:attack=4:release=52:level=0:latency=1,aresample=48000"
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(voice),
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-i",
                "-",
                "-filter_complex",
                af,
                "-c:a",
                "pcm_s16le",
                str(W / "mix.wav"),
            ],
            input=fx.tobytes(),
            check=True,
        )
        log = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-nostats",
                "-i",
                str(W / "mix.wav"),
                "-af",
                "ebur128=peak=true:framelog=verbose",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stderr
        loud = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", log)[-1])
        print(log[-416:])
        if abs(loud + 14) < 0.15:
            break
        gain += -14 - loud
    with wave.open(str(W / "mix.wav")) as a:
        assert a.getnframes() == N


if __name__ == "__main__":
    mix()
