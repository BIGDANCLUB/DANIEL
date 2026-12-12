"""Original stereo effects and ambience, locked to the unedited Orus recording."""

import hashlib
import json
import re
import subprocess
import wave
import numpy as np
from film import WORK, TIMING, DURATION, cue, kennel, blocking

RATE = 48000
FINAL = WORK / "final"
N = round(RATE * DURATION)
pi = np.pi


def samples(d):
    return round(RATE * d)


def footsteps():
    """Find landings in the actual gait, suppressing simultaneous paw pairs."""
    previous = {}
    last = -1
    for frame in range(round(DURATION * 30)):
        sec = frame / 30
        t = cue(sec)
        if not any(
            a < t < b
            for a, b in [
                (0, 5.1),
                (8.4, 10),
                (37.72, 44.6),
                (49.8, 51.74),
                (61.18, 63.66),
                (65.4, 68.51),
                (75.66, 77.9),
                (83, 94.53),
                (106.28, 109.31),
                (152, 156.4),
            ]
        ):
            previous = {}
            continue
        c, p = kennel(t)
        r, pos, angle, support = blocking(t, c, p)
        for k, paw in r.paws.items():
            high = paw[2] - (support(paw[None])[0] if support else 0)
            if previous.get(k, 0) > 0.0005 and high <= 0.0005 and sec - last > 0.101:
                last = sec
                yield sec, k[1]
            previous[k] = high


def synth():
    rng = np.random.default_rng(143901)
    fx, bed = [np.zeros((N, 2), dtype=np.float32) for _ in range(2)]
    source = WORK / "voice/Orus.wav"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == TIMING["sha256"]
    with wave.open(str(source)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (24000, 1, 2)
        voice = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    assert 2 * len(voice) == N

    def noise(n, lo, hi):
        # Difference of smooth low-pass windows, random phase in each band.
        x = rng.standard_normal(n)

        def avg(x, k):
            c = np.cumsum(np.pad(x, (k // 2, k - k // 2), mode="wrap"))
            return (c[k:] - c[:-k]) / k

        out = avg(avg(x, lo), lo) - avg(avg(x, hi), hi)
        return out / (np.std(out) + 1e-8)

    def add(at, x, pan=0, target=fx):
        i = samples(at) % N
        y = x[:, None] * np.sqrt([1 - pan, 1 + pan])
        take = min(N - i, len(y))
        target[i : i + take] += y[:take]
        if take < len(y):
            target[: len(y) - take] += y[take:]

    def event(at, dur, level, band, pan=0, attack=0.004, decay=6, ambient=False):
        n = samples(dur)
        t = np.arange(n) / RATE
        if isinstance(band, tuple):
            x = noise(n, *band)
        else:
            f0, f1 = band[:2]
            vibrato = band[2] * np.sin(2 * pi * t * band[3]) if len(band) > 2 else 0
            phase = 2 * pi * np.cumsum(f0 + (f1 - f0) * t / dur + vibrato) / RATE
            x = np.sin(phase) + 0.13 * np.sin(2.02 * phase)
        env = (
            np.sin(pi * t / dur) ** 1.6
            if decay == 0
            else (
                np.minimum(1, t / attack)
                * np.exp(-decay * t / dur)
                * np.minimum(1, (dur - t) / 0.009)
            )
        )
        add(at, level * x * env, pan, bed if ambient else fx)

    # Cross the edit with one continuous field of air underneath the deck.
    for a, b, fade, vol, band in [
        (-3.75, 12.55, 0.88, 0.008, (30, 194)),
        (2.91, 12.78, 1.15, 0.011, (4, 25)),
        (11.74, 56.42, 1.5, 0.006, (20, 113)),
        (28.7, 33.45, 0.93, 0.014, (4, 34)),
        (55.53, 145.64, 1.3, 0.0039, (73, 350)),
        (70.32, 76.52, 1, 0.009, (43, 193)),
        (144.77, 151.65, 0.58, 0.009, (14, 91)),
        (151.17, 154.9, 0.9, 0.003, (89, 350)),
        (153.54, 158.4, 0.74, 0.0024, (55, 200)),
        (157.92, 163.21, 0.5, 0.005, (71, 270)),
    ]:
        n = samples(b - a)
        t = np.arange(n) / RATE
        env = np.sin(pi / 2 * np.clip(np.minimum(t, b - a - t) / fade, 0, 1)) ** 2
        env *= vol * (0.88 + 0.11 * np.sin(2.21 * t) + 0.09 * np.sin(0.94 * t))
        for side in (-0.81, 0.81):
            add(a, noise(n, *band) * env * 0.71, side, bed)

    # Scattered patter under the boards and a separate hollow roof resonance.
    for start, end, roof in [(3.34, 12.29, False), (29.16, 32.91, True)]:
        for at in rng.uniform(start, end, int(40 * (end - start))):
            pan = rng.uniform(-0.83, 0.83)
            amp = rng.uniform(0.002, 0.012)
            event(at, 0.056, amp, (3, 14), pan, 0.001, 7, True)
            f = rng.uniform(430, 960) if roof else rng.uniform(900, 2400)
            event(
                at,
                0.086,
                amp * (1.3 if roof else 0.49),
                [f, 0.84 * f],
                pan,
                0.0015,
                7,
                True,
            )
    for at in [6.83, 8.55, 10.27]:
        event(at, 0.126, 0.046, [560, 1420], 0.02, 0.002)
        event(at + 0.021, 0.1, 0.021, [1455, 1980], -0.05)
        event(at, 0.132, 0.020, (3, 22))
    event(9.79, 0.26, 0.022, (23, 85), 0.22, 0.008)
    event(9.84, 0.117, 0.016, [209, 376], 0.21)

    def wood(t, vol=0.05, pan=0, pitch=1):
        for f, k, dur in [(158, 1, 0.233), (416, 0.46, 0.123), (785, 0.19, 0.09)]:
            event(t, dur, k * vol, [f * pitch, f * pitch * 0.86], pan, 0.002)
        event(t, 0.068, vol * 0.61, (7, 48), pan, 0.001)

    for at in [
        13.21,
        13.59,
        13.94,
        14.31,
        14.73,
        16.14,
        21.59,
        27.8,
        29.5,
        33.66,
        38.42,
        62.61,
        64.53,
        88.36,
        95.94,
        105.66,
        111.84,
        114.87,
        120.27,
        125.91,
        128.3,
        133.61,
        134.03,
        140.67,
        147.45,
    ]:
        wood(
            at,
            rng.uniform(0.032, 0.048),
            rng.uniform(-0.26, 0.26),
            rng.uniform(0.78, 1.34),
        )
    for at, d in [
        (15.27, 0.73),
        (20.94, 0.85),
        (37.73, 0.7),
        (61.91, 0.51),
        (87.72, 0.65),
        (94.69, 1.2),
        (109.61, 0.91),
        (110.75, 1.11),
        (114.11, 0.75),
        (139.03, 1.63),
        (145.97, 1.44),
    ]:
        event(at, d, 0.013, (31, 189), 0.08, decay=0)
        event(at, d, 0.007, (8, 49), -0.15, decay=0)

    steps = []
    for at, side in footsteps():
        steps.append(at)
        pan = side * 0.13
        vol = rng.uniform(0.015, 0.026)
        if 58 < at < 109:
            event(at, 0.158, vol * 0.75, (6, 42), pan, 0.006)
            event(at + 0.019, 0.139, vol * 0.36, (3, 14), pan)
        else:
            event(at, 0.092, vol * 0.71, (11, 63), pan)
            event(at + 0.015, 0.063, vol * 0.33, (6, 38), pan, 0.002)
        event(at, 0.143, vol, [rng.uniform(124, 188), 89], pan)
    for at, d in [
        (51.28, 0.63),
        (57.24, 0.5),
        (57.64, 1.21),
        (62.01, 1.35),
        (68.12, 0.84),
        (93.4, 0.95),
        (130.32, 1.17),
        (131.69, 0.69),
    ]:
        event(at, d, 0.009, (4, 35), -0.16, decay=0)
        for _ in range(int(96 * d)):
            x = rng.uniform(0.01, d)
            event(
                at + x,
                rng.uniform(0.019, 0.083),
                0.012 * np.sin(pi * x / d),
                (rng.integers(2, 7), 14),
                rng.uniform(-0.56, 0.56),
                0.002,
                4,
            )
    # Drafts sweep over the entrance, then track the right-hand passage.
    for at, d, pan in [
        (71.68, 3.67, -0.49),
        (77.75, 2.88, -0.56),
        (81.14, 1.32, -0.45),
        (82.65, 1.81, 0),
        (98.93, 2.14, 0.51),
        (101.23, 2.35, 0.51),
        (148.43, 1.76, 0.31),
        (161.18, 1.45, 0.26),
    ]:
        for shift, k, band in [
            (0, 1, (78, 300)),
            (0.09, 0.48, (22, 124)),
            (0.16, 0.22, (15, 69)),
        ]:
            event(at + shift, d - shift, 0.023 * k, band, pan, decay=0)
        event(at + 0.19, d - 0.35, 0.004, [462, 301, 32, 1.75], pan, decay=0)
    for at in (106.41, 106.78, 108.44, 108.74, 147.99, 148.34):
        event(at, 0.23, 0.022, (11, 62), 0.27, 0.014, 4.4)
        event(at, 0.17, 0.023, [216, 84], 0.31)
    for at, d, f in [(126.98, 1.08, 417), (132.44, 1.11, 675)]:
        event(at, d, 0.014, (21, 84), -0.32, decay=0)
        event(at, d, 0.009, [f, 1020 - f, 31, 16], -0.31, decay=0)
        event(at + 0.047, d, 0.004, [2 * f, 2040 - 2 * f, 38, 15], -0.31, decay=0)
    event(128.31, 0.19, 0.024, [1470, 1451], -0.26)
    for at in np.arange(pi / 40, 152, pi / 10):
        if 143.01 < at < 144.85 or 150.04 < at < 151.14:
            event(at - 0.03, 0.124, 0.022, (6, 23), 0.13, 0.009)
            event(at + 0.018, 0.079, 0.027, [544, 1092], 0.09, 0.003, 4)
            event(at + 0.073, 0.088, 0.018, [1135, 689], 0.14)
    # Staggered insect pulses and short, differently pitched answering calls.
    for at in np.arange(145.29, 151.26, 0.42):
        for i in range(4):
            event(
                at + i * 0.042, 0.039, 0.004, [4380, 4170], -0.54, decay=0, ambient=True
            )
    for at, f, pan in [
        (145.51, 2472, 0.44),
        (146.15, 2662, 0.49),
        (148.34, 2100, -0.51),
        (149.7, 2651, 0.32),
    ]:
        event(at, 0.163, 0.012, [f, 1.42 * f, 77, 21], pan, decay=0, ambient=True)
        event(
            at + 0.186,
            0.217,
            0.009,
            [f * 1.32, f * 0.83, 89, 23],
            pan,
            decay=0,
            ambient=True,
        )

    # Voice RMS at 10 ms, 40 ms look-ahead and a 170 ms return.
    energy = np.sqrt((voice.reshape(-1, 240) ** 2).mean(axis=1))
    v = np.clip((20 * np.log10(energy + 1e-7) + 54) / 30, 0, 1)
    hold = np.maximum.reduce([np.roll(v, j) for j in range(-4, 7)])
    for i in range(1, len(hold)):
        hold[i] = max(hold[i], hold[i - 1] - 0.058)
    duck = np.convolve(np.pad(hold, (3, 3), mode="wrap"), np.ones(7) / 7, "valid")

    def curve(x):
        return np.interp(np.arange(N, dtype=float) / 480, np.arange(len(x)), x)

    bed *= curve(10 ** (-8 * duck / 20))[:, None]
    fx *= curve(10 ** (-3 * duck / 20))[:, None]
    # Clear each sentence ending completely, including the last consonant.
    guard = np.ones(N, np.float32)
    fade = samples(0.046)
    ends = []
    for line in TIMING["lines"]:
        assert len(line["words"]) == len(line["text"].split())
        for w, s in zip(line["words"], line["text"].split()):
            if not re.search(r"[.?!]", s):
                continue
            a = samples(max(w["start"], w["end"] - 0.21) - 0.016)
            b = min(N, samples(w["end"] + 0.037))
            ends.append((a, b))
            lo, hi = max(0, a - fade), min(b + fade, N)
            guard[lo:hi] = np.minimum(
                guard[lo:hi],
                np.interp(np.arange(lo, hi), [a - fade, a, b, b + fade], [1, 0, 0, 1]),
            )
    fx *= guard[:, None]
    assert all(np.max(np.abs(fx[a:b])) == 0 for a, b in ends)
    (FINAL / "cues.json").write_text(
        json.dumps(
            dict(
                footsteps=steps,
                ending_samples=ends,
                rms_bed=float(np.std(bed)),
                rms_foley=float(np.std(fx)),
                max_duck_db=float(8 * duck.max()),
            ),
            indent=2,
        )
    )
    pending = FINAL / "mix.part.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(source),
            "-f",
            "f32le",
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-i",
            "-",
            "-filter_complex",
            "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo];"
            "[vo][1:a]amix=inputs=2:duration=first:normalize=0,aresample=192000,"
            "volume=0.1dB,alimiter=limit=0.76:attack=4:release=52:level=0:latency=1,aresample=48000",
            "-c:a",
            "pcm_s16le",
            str(pending),
        ],
        input=(bed + fx).astype("<f4").tobytes(),
        check=True,
    )
    with wave.open(str(pending)) as w:
        assert w.getnframes() == N
    pending.replace(FINAL / "mix.wav")
    print(len(steps), "landings,", len(ends), "protected endings")


if __name__ == "__main__":
    FINAL.mkdir(exist_ok=True)
    synth()
