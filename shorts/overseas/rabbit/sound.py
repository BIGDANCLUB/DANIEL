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

    def tap(t, level=0.069):
        cues.append(["wood", t])
        for hz, v in [(213, 1), (463, 0.61), (1071, 0.22)]:
            add(t, 0.157, level * v, [hz, hz * 0.8], -0.11, 6)
        add(t, 0.069, level * 0.47, (6, 37), 0.18, 7)

    for c, a in [
        ("bonk", 0.756),
        ("board", 0.795),
        ("wall", 0.66),
        ("open", 0.382),
        ("learn", 0.71),
        ("build", 0.696),
    ]:
        tap(beat(c, a), 0.045 if c != "bonk" else 0.073)
    for c, a in [
        ("set", 0.68),
        ("feet", 0.28),
        ("dance", 0.49),
        ("dance", 0.98),
        ("wire", 0.24),
        ("wire", 0.49),
        ("wire", 0.74),
    ]:
        t = beat(c, a)
        cues.append(["mesh", t])
        for hz in [656, 1110, 1732]:
            add(t, 0.148, 0.021, [hz, hz * 0.96, 11, 52], 0.12, 5)
        add(t, 0.09, 0.027, (3, 12), -0.1, 5)
    for c, n, a, b in [
        ("wall", 1, 0.68, 0.68),
        ("open", 2, 0.62, 0.84),
        ("run", 5, 0.196, 0.994),
        ("twist", 1, 0.812, 0.812),
        ("in", 1, 0.65, 0.65),
        ("bond", 2, 0.46, 0.96),
        ("flop", 2, 0.389, 0.915),
        ("checkrun", 2, 0.765, 0.987),
    ]:
        for q in np.linspace(a, b, n):
            t = beat(c, q)
            cues.append(["footfall", t])
            for i in [0, 1]:
                add(t + i * 0.058, 0.123, 0.045, [173, 62], 0.13 * (-1) ** i, 4)
                add(t + i * 0.058, 0.103, 0.017, (7, 41), 0.21 * (-1) ** i, 4)
    for c in ["mat", "rest", "pile", "more", "paper", "top", "flat", "checkhay"]:
        t = beat(c, 0.12)
        d = beat(c, 0.79) - t
        kind = (
            "paper litter"
            if c == "paper"
            else "fabric" if c in ["mat", "rest", "flat"] else "hay"
        )
        cues.append([kind, t, d])
        add(t, d, 0.014, (5, 26) if kind != "fabric" else (21, 60), 0.16)
        if kind != "fabric":
            for onset in rng.uniform(t, t + d, round(47 * d)):
                add(
                    onset,
                    rng.uniform(0.029, 0.116),
                    rng.uniform(0.011, 0.027),
                    (3, 21),
                    rng.uniform(-0.4, 0.4),
                    6,
                )
                if kind == "paper litter":
                    f = rng.uniform(341, 923)
                    add(onset, 0.056, 0.02, [f, f * 0.59], 0.17, 6)
    for c in ["chew", "teeth", "jaw", "grind", "snack"]:
        for t in np.arange(beat(c, 0.083), beat(c, 0.94), 0.318):
            cues.append(["gnaw" if c in ["chew", "teeth"] else "crunch", t])
            add(t, 0.09, 0.027, (3, 21), -0.25, 4)
            add(t + 0.038, 0.073, 0.024, (5, 16), 0.19, 3)
            if c in ["chew", "teeth"]:
                add(t, 0.088, 0.033, [837, 429, 33, 65], 0.09, 4)
    for c in ["plain", "shadow", "again", "summer", "rewind", "loop"]:
        t = beat(c, 0.033)
        d = beat(c, 0.879) - t
        cues.append(["wind", t, d])
        for pan in [-0.54, 0.54]:
            add(t, d, 0.013, (67, 237), pan)
            add(t + 0.027, d * 0.79, 0.007, (19, 77), pan)
    for n in range(2):
        t = beat("shadow", 0.41) + n * 0.382
        cues.append(["distant dog", t])
        for dt, vol in [(0, 0.028), (0.141, 0.006)]:
            for f, h in [(294, 1), (588, 0.49), (882, 0.22)]:
                add(
                    t + dt, 0.151, vol * h, [f * 1.31 - 28 * n, f * 0.56, 36, 29], -0.51
                )
            add(t + dt, 0.205, vol * 0.65, (23, 67), -0.41)
    for c, q in [("nose", 0.58), ("still", 0.72), ("pens", 0.48), ("friend", 0.08)]:
        t = beat(c, q)
        cues.append(["sniff", t])
        for k in range(2):
            add(t + k * 0.136, 0.103, 0.023, (6, 19), 0.12)
            add(t + k * 0.136, 0.074, 0.014, [941, 1143], -0.12)
    for c in ["home", "perfect", "checkdoors"]:
        t = beat(c, 0.41)
        cues.append(["glint", t])
        for j, f in enumerate([1674, 2249, 3261]):
            add(t + 0.039 * j, 0.21, 0.014, [f, f * 0.98], 0.18, 4)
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
