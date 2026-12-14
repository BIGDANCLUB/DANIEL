"""Procedural Foley and sparse backyard ambience. No recorded calls or music."""

from film_bh import W, SCENES, START, TIMING, DURATION
import wave, subprocess, hashlib, json, re
import numpy as np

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

    for c, u in [
        ("box", 0.877),
        ("hang", 0.632),
        ("land", 0.53),
        ("shrink", 0.36),
        ("stuck", 0.277),
        ("extend", 0.87),
        ("hinge", 0.295),
        ("door", 0.77),
        ("metal", 0.413),
        ("cone", 0.555),
        ("why", 0.28),
        ("grip", 0.27),
        ("plug", 0.773),
    ]:
        tap(beat(c, u))
    for c in [
        "pair",
        "land",
        "in",
        "pass",
        "fledge",
        "escape",
        "return",
        "grip",
        "gone",
    ]:
        a, b = beat(c), beat(c, 0.763)
        if c == "gone":
            b = beat(c, 0.987)
        cues.append(["wings", a, b])
        for i, t in enumerate(np.arange(a, b, 0.139)):
            add(t, 0.108, 0.026, (12, 85), 0.37 * np.sin(i))
            add(t + 0.024, 0.071, 0.013, (5, 26), -0.23)
    for c in ["pair", "right", "eggs", "fledge", "hatch", "grip", "none", "safe"]:
        a = beat(c, 0.17)
        cues.append(["chirp", a])
        for j in range(7 if c == "hatch" else 2):
            f = rng.uniform(1920, 2610)
            add(
                a + j * 0.179,
                0.138,
                0.022,
                [f, f * (0.77 if j % 2 else 1.29), 88, 23],
                rng.uniform(-0.51, 0.51),
            )
    for c, a, b in [("box", 0.624, 0.9)] + [
        ("drill", i * 0.25 + 0.025, i * 0.25 + 0.225) for i in range(4)
    ]:
        t = beat(c, a)
        d = beat(c, b) - t
        cues.append(["drill", t, d])
        add(t, d, 0.04, (4, 22), -0.14)
        add(t, d, 0.037, [485, 1268, 39, 34], -0.21)
        add(t, d, 0.029, [190, 445], -0.137)
    t0, t1 = beat("rain"), beat("nest")
    cues.append(["rain", t0, t1])
    for side in (-0.72, 0.72):
        for t in np.arange(t0 - 0.15, t1 - 0.61, 0.78):
            add(t, 1.49, 0.009, (3, 21), side)
        for t in rng.uniform(t0, t1, 340):
            f = rng.uniform(480, 2741)
            add(t, 0.071, rng.uniform(0.004, 0.02), [f, f * 0.79], side, 5)
    for c in ["empty", "drains", "eave"]:
        for j in range(5):
            t = beat(c, 0.24 + j * 0.136)
            add(t, 0.109, 0.026, [449, 1050], -0.21, 5)
    for c, end in [("night", "dawn"), ("climb", "again")]:
        cues.append(["crickets", beat(c), beat(end)])
        for t in np.arange(beat(c), beat(end) - 0.42, 0.73):
            for j in range(5):
                add(t + 0.064 * j, 0.057, 0.009, [3942, 4066, 108, 61], 0.6)
        for t in np.arange(beat(c), beat(c, 0.74), 0.286):
            tap(t, 0.035)
    for c in ["hang", "perfect", "none"]:
        for j, f in enumerate([1710, 2528, 3324]):
            add(
                beat(c, 0.419) + j * 0.042,
                0.147,
                0.024 / (j + 1),
                [f, f * 0.975],
                0.18,
                4,
            )
    a = beat("saw", 0.19)
    cues.append(["saw", a])
    for i in range(6):
        t = a + i * 0.23
        for j in range(13):
            add(t + 0.015 * j, 0.029, 0.028, (4 if i % 2 else 7, 39), 0.13 * (-1) ** i)
        add(t, 0.192, 0.023, [262, 408, 25, 19])
    tap(beat("saw", 0.757))
    for c in ["out", "nest", "clean", "turn", "saw", "replay"]:
        add(beat(c, 0.248), 0.62, 0.026, (14, 77), 0.18)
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
