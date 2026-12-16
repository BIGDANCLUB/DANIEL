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

    def splash(name, c, p=0.4, gain=1):
        t = event(name, c, p, 0.29)
        f = rng.uniform(440, 690)
        add(t, 0.14, 0.066 * gain, [f * 0.75, f * 1.9], 0.11, 5)
        add(t, 0.15, 0.031 * gain, (9, 41), 0.08, 4)
        add(t + 0.084, 0.156, 0.034 * gain, [f, f * 2.1], -0.13, 5)

    for c in ("pour", "spread", "refill", "quarter", "changes", "checkpart", "swish"):
        d = min(1.68, beat(c, 0.83) - beat(c, 0.08))
        t = event("pour", c, 0.08, d)
        add(t, d, 0.028, (11, 49), -0.2)
        add(t, d, 0.014, (4, 14), 0.11)
        for dt in rng.uniform(0.02, d, int(39 * d)):
            f = rng.uniform(325, 1160)
            add(t + dt, 0.074, 0.019, [f * 0.83, f * 1.51], rng.uniform(-0.3, 0.3), 4)
    for c in ("home", "treat", "gulp", "morning", "sign", "glide", "unwell", "explore"):
        for j in range(3):
            t = event("bubble", c, 0.12 + 0.23 * j, 0.141)
            f = rng.uniform(510, 873)
            add(t, 0.125, 0.034, [f, f * 2.02], 0.18, 4)
    for c in ("rain", "pinch", "bite", "checkfeed"):
        for j in range(13 if c == "rain" else 3):
            t = event("flake", c, 0.22 + 0.53 * rng.random(), 0.05)
            f = rng.uniform(1450, 2750)
            add(t, 0.05, 0.039, [f * 0.5, f], -0.26 + 0.48 * rng.random(), 4)
            add(t, 0.05, 0.033, (3, 15), 0, 4)
    for j in range(3):
        t = event("glass rub", "drain", 0.49 + j * 0.15, 0.207)
        add(t, 0.207, 0.025, [1154, 747, 49, 48], -0.13)
        add(t, 0.21, 0.027, (3, 12), -0.14)
    for c in ("quarter", "used", "changes"):
        t = event("bucket", c, 0.12, 0.26)
        for f in [238, 560, 746]:
            add(t, 0.26, 0.045, [f * 1.11, f], 0.26, 6)
    for c in ("install", "cycle", "weeks", "filter", "plan", "depends"):
        d = min(1.41, beat(c, 0.91) - beat(c, 0.26))
        t = event("filter", c, 0.26, d)
        add(t, d, 0.014, (16, 61), -0.39)
        add(t, d, 0.009, (5, 18), -0.24)
        for dt in rng.uniform(0, d, int(29 * d)):
            f = rng.uniform(415, 839)
            add(t + dt, 0.06, 0.015, [f, f * 1.77], -0.39, 4)
    for c in (
        "condition",
        "net",
        "test",
        "garden",
        "peck",
        "move",
        "checktap",
        "checktest",
    ):
        splash("plop", c, 0.45, 0.97 if c == "move" else 0.67)
    t = event("rewind", "rewind", 0.035, 1.27)
    add(t, 1.27, 0.021, [332, 1242, 89, 14], -0.09)
    add(t, 1.29, 0.017, (3, 17), 0.09)
    for c in ["perfect", "home", "morning"]:
        t = event("glint", c, 0.396, 0.38)
        for j, f in enumerate([1674, 2249, 3261]):
            add(t + 0.039 * j, 0.22, 0.014, [f, f * 0.98], 0.18, 4)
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
