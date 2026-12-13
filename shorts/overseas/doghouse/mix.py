"""Original stereo effects and ambience, locked to the v4 Orus master."""

import hashlib
import json
import re
import subprocess
import wave
import numpy as np
from edit import stamp, START
from film import WORK, TIMING, DURATION, cue, kennel, blocking

RATE = 48000
FINAL = WORK / "doghouse_v4"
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
                (0, 4.8),
                (166, 168),
                (12.5, 22.65),
                (36.55, 48.27),
                (58.01, 61.6),
                (63.38, 67.97),
                (68.13, 69.9),
                (75.5, 78),
                (84.21, 95.61),
                (104.11, 109.6),
                (136.8, 138.65),
                (149.31, 151.1),
                (159.09, 161.69),
            ]
        ):
            previous = {}
            continue
        c, p = kennel(t)
        rig = blocking(t, c, p)
        if not rig:
            previous = {}
            continue
        r, pos, angle, support = rig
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

    # Continuous garden air across the loop. Change ambience on scene cuts.
    for a, b, fade, vol, band in [
        (
            START["loop"] - DURATION - 0.50,
            START["frost"] + 0.23,
            0.62,
            0.007,
            (30, 194),
        ),
        (18.62, 38.68, 0.57, 0.010, (4, 28)),
        (18.59, 38.62, 0.65, 0.005, (20, 113)),
        (30.25, 37.26, 0.61, 0.008, (4, 34)),
        (START["frost"] - 0.1, 148.94, 1.18, 0.0044, (73, 350)),
        (112.91, 119.59, 0.72, 0.009, (43, 193)),
        (120.59, 131.29, 0.67, 0.007, (43, 229)),
        (148.83, 156.51, 0.53, 0.008, (14, 91)),
        (156.39, 165, 0.78, 0.004, (89, 350)),
        (164, 167.9, 0.47, 0.003, (55, 200)),
    ]:
        n = samples(b - a)
        t = np.arange(n) / RATE
        env = np.sin(pi / 2 * np.clip(np.minimum(t, b - a - t) / fade, 0, 1)) ** 2
        env *= vol * (0.88 + 0.11 * np.sin(2.21 * t) + 0.09 * np.sin(0.94 * t))
        for side in (-0.81, 0.81):
            add(a, noise(n, *band) * env * 0.71, side, bed)

    # Scattered patter under the boards and a separate hollow roof resonance.
    for start, end, roof in [(18.68, 30.27, False), (30.27, 38.43, True)]:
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
    for at in [27.033, 50.15, 50.47, 122.393]:
        at = stamp(at)
        event(at, 0.126, 0.046, [560, 1420], 0.02, 0.002)
        event(at + 0.021, 0.1, 0.021, [1455, 1980], -0.05)
        event(at, 0.132, 0.020, (3, 22))
    event(40.71, 0.26, 0.022, (23, 85), 0.22, 0.008)
    event(41.06, 0.117, 0.016, [209, 376], 0.21)

    def wood(t, vol=0.05, pan=0, pitch=1):
        for f, k, dur in [(158, 1, 0.233), (416, 0.46, 0.123), (785, 0.19, 0.09)]:
            event(t, dur, k * vol, [f * pitch, f * pitch * 0.86], pan, 0.002)
        event(t, 0.068, vol * 0.61, (7, 48), pan, 0.001)

    # Alternating rasp and return strokes travel with the cut. The last
    # chips fall onto the threshold before the first paw arrives.
    saw_start, saw_stop = stamp(1.93), stamp(3.08)
    for j in range(5):
        a = saw_start + (saw_stop - saw_start) * j / 5
        n = samples((saw_stop - saw_start) * 0.214)
        u = np.arange(n) / n
        teeth = 0.64 + 0.36 * np.sin(2 * pi * (21 * u + (-1) ** j * 5 * u * (1 - u)))
        rasp = noise(n, 5 if j % 2 else 3, 23) * teeth
        add(a, 0.036 * rasp * np.sin(pi * u) ** 0.69, (j - 2) * 0.105)
        event(a, 0.096, 0.006, [407 + 53 * j, 321], 0.08, decay=0)
    wood(saw_stop, 0.044, 0, 1.07)
    gleam = stamp(5.17)
    for j, f in enumerate((1940, 2890, 3850)):
        event(gleam + j * 0.047, 0.18, 0.015 / (1 + j), [f, f * 0.98], 0.12 * (-1) ** j)
    # Two taps on frozen fabric, then a little glassy ring against the ice.
    for at in (53.014, 53.495):
        at = stamp(at)
        wood(at, 0.069, -0.18, 2.64)
        event(at + 0.014, 0.136, 0.029, [1160, 1073], -0.19)
    for at in (140.836, 141.445):
        at = stamp(at)
        event(at, 0.076, 0.037, (3, 23), 0.26)
        for j, freq in enumerate((835, 1263, 2540)):
            event(at, 0.31, 0.049 / (1 + j), [freq, freq * 0.98], 0.26, 0.002, 5)
    for at in [
        6.83,
        16.26,
        16.49,
        23.02,
        28.79,
        29.44,
        43.09,
        67.96,
        77.58,
        89.58,
        91.28,
        102.94,
        113.87,
        114.93,
        115.49,
        124.43,
        125.91,
        133.99,
        137.55,
        138.87,
        143.61,
        145.12,
        152.18,
    ]:
        wood(
            stamp(at),
            rng.uniform(0.032, 0.048),
            rng.uniform(-0.26, 0.26),
            rng.uniform(0.78, 1.34),
        )
    for at, d in [
        (8.11, 0.81),
        (15.48, 0.97),
        (27.86, 0.93),
        (28.75, 0.74),
        (41.66, 1.58),
        (55.29, 0.88),
        (67.23, 0.78),
        (75.87, 1.78),
        (88.59, 0.97),
        (89.92, 1.44),
        (113.04, 0.81),
        (114.53, 1.06),
        (125.07, 0.86),
        (142.65, 0.97),
        (143.93, 1.19),
        (151.19, 1.03),
    ]:
        at = stamp(at)
        event(at, d, 0.013, (31, 189), 0.08, decay=0)
        event(at, d, 0.007, (8, 49), -0.15, decay=0)

    steps = []
    for at, side in footsteps():
        steps.append(at)
        pan = side * 0.13
        vol = rng.uniform(0.015, 0.026)
        if 56.74 < at < 68 or 108 < at < 145:
            event(at, 0.158, vol * 0.75, (6, 42), pan, 0.006)
            event(at + 0.019, 0.139, vol * 0.36, (3, 14), pan)
        else:
            event(at, 0.092, vol * 0.71, (11, 63), pan)
            event(at + 0.015, 0.063, vol * 0.33, (6, 38), pan, 0.002)
        event(at, 0.143, vol, [rng.uniform(124, 188), 89], pan)
    for at, d in [
        (49.17, 0.63),
        (55.49, 0.56),
        (56.34, 1.73),
        (58.36, 0.81),
        (59.12, 1.41),
        (60.75, 0.86),
        (64.05, 1.43),
        (68.41, 1.02),
        (73.03, 1.56),
        (94.34, 1.02),
        (99.28, 1.33),
        (130.65, 0.81),
        (134.98, 0.77),
        (135.97, 0.81),
        (137.16, 0.56),
    ]:
        at = stamp(at)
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
        (72.54, 2.67, -0.42),
        (76.08, 1.82, -0.18),
        (78.12, 1.06, -0.61),
        (82.63, 1.15, -0.54),
        (84.61, 1.13, 0),
        (95.24, 3.04, 0.51),
        (99.14, 0.96, 0.42),
        (126.41, 2, -0.31),
        (153.25, 1.65, 0.31),
        (168.03, 1.83, 0.06),
        (100.22, 1.58, 0.02),
    ]:
        at = stamp(at)
        for shift, k, band in [
            (0, 1, (78, 300)),
            (0.09, 0.48, (22, 124)),
            (0.16, 0.22, (15, 69)),
        ]:
            event(at + shift, d - shift, 0.023 * k, band, pan, decay=0)
        event(at + 0.19, d - 0.35, 0.004, [462, 301, 32, 1.75], pan, decay=0)
    for at in (103.01, 104.54, 105.21, 106.71, 106.94, 150.24, 151.68, 152.76):
        at = stamp(at)
        event(at, 0.23, 0.022, (11, 62), 0.27, 0.014, 4.4)
        event(at, 0.17, 0.023, [216, 84], 0.31)
    for at, d, f in [(132.96, 1.08, 417), (138.43, 1.11, 675)]:
        at = stamp(at)
        event(at, d, 0.014, (21, 84), -0.32, decay=0)
        event(at, d, 0.009, [f, 1020 - f, 31, 16], -0.31, decay=0)
        event(at + 0.047, d, 0.004, [2 * f, 2040 - 2 * f, 38, 15], -0.31, decay=0)
    event(stamp(134.32), 0.19, 0.024, [1470, 1451], -0.26)
    for at in np.arange(pi / 40, 152, pi / 10):
        if 146.06 < at < 148.71:
            at = stamp(at)
            event(at - 0.03, 0.124, 0.022, (6, 23), 0.13, 0.009)
            event(at + 0.018, 0.079, 0.027, [544, 1092], 0.09, 0.003, 4)
            event(at + 0.073, 0.088, 0.018, [1135, 689], 0.14)
    # Staggered insect pulses and short, differently pitched answering calls.
    for at in np.arange(149.03, 156.65, 0.42):
        for i in range(4):
            event(
                stamp(at) + i * 0.042,
                0.039,
                0.004,
                [4380, 4170],
                -0.54,
                decay=0,
                ambient=True,
            )
    for at, f, pan in [
        (149.39, 2472, 0.44),
        (150.15, 2662, 0.49),
        (153.81, 2100, -0.51),
        (155.67, 2651, 0.32),
    ]:
        at = stamp(at)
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

    # Paper unfolding, the recap and a brief wooden stop in the hall.
    for at in (131.42, 132.71, 134.02, START["hang"], START["swap"] + 0.76):
        event(at, 0.54, 0.013, (5, 48), 0.14, decay=0)
    wood(145.73, 0.039, 0.43)
    wood(159.48, 0.034)
    event(158.02, 1.43, 0.019, (44, 213), -0.29, decay=0)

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
                saw=[saw_start, saw_stop],
                sparkle=gleam,
                footsteps=steps,
                taps=list(map(stamp, [53.014, 53.495])),
                ice=list(map(stamp, [140.836, 141.445])),
                drips=list(map(stamp, [27.033, 122.393])),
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
            "volume=0.25dB,alimiter=limit=0.76:attack=4:release=52:level=0:latency=1,aresample=48000",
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
