"""Procedural Foley and sparse backyard ambience. No recorded calls or music."""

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
    voice = W / "voice/Orus.wav"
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

    def tap(t, level=0.069):
        cues.append(["wood", t])
        for hz, v in [(213, 1), (463, 0.61), (1071, 0.22)]:
            add(t, 0.157, level * v, [hz, hz * 0.8], -0.11, 6)
        add(t, 0.069, level * 0.47, (6, 37), 0.18, 7)

    for c, a in [
        ("cut", 0.79),
        ("size", 0.31),
        ("stuck", 0.331),
        ("inner", 0.875),
        ("fill", 0.912),
        ("hard", 0.29),
        ("lift", 0.911),
        ("sill", 0.575),
        ("tip", 0.795),
        ("tie", 0.707),
        ("flap", 0.704),
        ("bowl", 0.639),
        ("spill", 0.234),
        ("out", 0.611),
        ("move", 0.714),
        ("enter", 0.642),
    ]:
        tap(beat(c, a), 0.058)
    # Short, serrated scratches, softer on the return stroke.
    for i in range(4):
        t = beat("cut", 0.097 + 0.141 * i)
        cues.append(["cutter", t])
        add(t, 0.15, 0.025, (3, 18), -0.23)
        add(t, 0.116, 0.023, [715, 422, 19, 71])
        for r in range(7):
            add(t + r * 0.016, 0.014, 0.021, (2, 13), -0.21, 4)
    for c in ["return", "pass", "open", "gap", "enter"]:
        begin, end = beat(c), beat(c, 0.536 if c == "enter" else 0.967)
        for i, t in enumerate(
            np.arange(begin + 0.07, end, 0.268 if c != "pass" else 0.194)
        ):
            if c == "open" and i > 2:
                continue
            cues.append(["snow step", t])
            add(t, 0.158, 0.023, (9, 34), 0.21 * (-1) ** i, 4)
            add(t + 0.016, 0.109, 0.029, [176, 87])
            add(t + 0.027, 0.096, 0.012, (3, 12), 0.17)
    for c in ["storm", "cold", "wind", "tip", "gust", "pull", "sun"]:
        t = beat(c)
        dur = beat(c, 1) - t
        cues.append(["wind", t, dur])
        for pan in [-0.69, 0.69]:
            add(t, dur, 0.017, (83, 274), pan)
            add(t + 0.029, 0.8 * dur, 0.007, (22, 82), pan)
            add(t + 0.117, 0.61 * dur, 0.009, [287, 451, 16, 4], pan)
    for c in [
        "fill",
        "hay",
        "twins",
        "squish",
        "loose",
        "burrow",
        "straw",
        "dry",
        "checkbed",
        "enter",
    ]:
        a = beat(c, 0.68 if c == "enter" else 0.07)
        duration = beat(c, 0.97) - a
        cues.append(["straw", a, duration])
        add(a, duration, 0.012, (4, 20), 0.2)
        for t in rng.uniform(a, a + duration, round(34 * duration)):
            add(
                t,
                rng.uniform(0.02, 0.098),
                rng.uniform(0.006, 0.022),
                (2, 18),
                rng.uniform(-0.45, 0.45),
                7,
            )
    for c in ["damp", "drops", "soggy", "beads", "flood", "under", "spill"]:
        t = beat(c, 0.29 if c == "spill" else 0.26)
        cues.append(["water", t])
        for i in range(16 if c in ("under", "flood", "spill") else 7):
            a = t + i * 0.058
            f = rng.uniform(440, 974)
            add(a, 0.078, 0.026, [f, f * 2.2], rng.uniform(-0.52, 0.52), 5)
            add(a + 0.017, 0.127, 0.012, (5, 65), 0.29, 5)
        if c in ["under", "flood"]:
            add(t, 1.36, 0.015, (12, 51), 0.34)
    for c in ["flap", "gust", "enter"]:
        t = beat(c, 0.181 if c == "enter" else 0.56)
        cues.append(["flap", t])
        for j in range(3):
            add(t + 0.093 * j, 0.134, 0.024, (11, 65), -0.31)
    for c in ["built", "perfect", "sun"]:
        t = beat(c, 0.44)
        cues.append(["glint", t])
        for j, f in enumerate([1796, 2529, 3196]):
            add(t + 0.049 * j, 0.213, 0.017, [f, f * 0.98], 0.17, 4)
    # Amplitude-modulated voiced pulses over breath noise, with staggered
    # inhale/exhale waves and harmonic energy for small phone speakers.
    for c, duration in [
        ("warm", 1.15),
        ("straw", 1.18),
        ("spot", 1.65),
        ("lesson", 1.28),
    ]:
        t = beat(c, 0.58 if c in ("warm", "lesson") else 0)
        cues.append(["purr", t, duration])
        sec = np.arange(round(RATE * duration)) / RATE
        breath = 0.65 - 0.35 * np.cos(2 * np.pi * sec * 1.33)
        phase = (
            2
            * np.pi
            * (24.1 * sec + 0.11 * np.sin(sec * 5.1) + 0.027 * np.sin(sec * 19.67))
        )
        y = (
            0.36 * np.sin(phase * 3)
            + 0.47 * np.sin(phase * 5)
            + 0.31 * np.sin(phase * 7)
            + 0.19 * np.sin(phase * 9)
        )
        y *= (
            breath
            * (0.34 + (0.5 + 0.5 * np.cos(phase)) ** 2)
            * np.sin(np.pi * sec / duration) ** 0.57
        )
        a = round(RATE * t)
        fx[a : a + len(y)] += 0.096 * y[:, None]
        add(t, duration, 0.009, (36, 131), 0.16)
    for i in range(2):
        add(beat("sniff", 0.16 + 0.5 * i), 0.186, 0.016, (7, 29))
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
