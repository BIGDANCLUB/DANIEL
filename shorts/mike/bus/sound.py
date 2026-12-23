"""Deterministic, fully synthetic score and foley at 48 kHz. No network access."""

from script import *
import subprocess, math
import numpy as np

sys.path.append(str(W.parent / "models/.deps"))
from scipy import signal

R = 48000
N = math.ceil(END * 8) * (R // 8)
music = np.zeros((N, 2), "f")
fx = np.zeros_like(music)
rng = np.random.default_rng(818)


def axis(d):
    return np.arange(round(R * d)) / R


def osc(t, f):
    return np.sin(2 * np.pi * t * f)


def env(t, attack=0.009, release=0.077):
    return np.clip(t / attack, 0, 1) * np.clip((t[-1] - t) / release, 0, 1)


def noise(t, low, high):
    a = signal.sosfilt(
        signal.butter(2, (low, high), btype="bandpass", fs=R, output="sos"),
        rng.normal(size=t.shape),
    )
    return a / (np.std(a) + 1e-8)


def put(at, x, gain, pan=0, bus=fx):
    i = max(0, round(at * R))
    k = min(N - i, len(x))
    if k > 0:
        bus[i : i + k] += gain * x[:k, None] * np.sqrt([1 - pan, 1 + pan])


def hit(at, strength=1):
    t = axis(1.36)
    body = osc(t, 42 + 74 * np.exp(-14 * t)) + 0.55 * noise(t, 43, 207)
    put(at, body * env(t, 0.001) * np.exp(-4.65 * t), 0.41 * strength)
    for j in range(11):
        t = axis(0.286)
        put(
            at + rng.exponential(0.097),
            noise(t, 164, 3522) * env(t, 0.002) * np.exp(-21 * t),
            0.072 * strength,
            rng.uniform(-0.58, 0.58),
        )


def metal(at, gain=1):
    for i, f in enumerate((1861, 570, 3122)):
        t = axis(0.105)
        a = osc(t, f) + noise(t, 1130, 9200)
        put(at + i * 0.037, a * np.exp(-62 * t) * env(t, 0.0003), gain * 0.16)


def cue(at, correct):
    t = axis(0.29)
    if correct:
        for i, f in enumerate([1046.5, 1568]):
            put(
                at + i * 0.098,
                (osc(t, f) + 0.24 * osc(t, f * 2.01)) * np.exp(-10 * t) * env(t, 0.003),
                0.097,
            )
    else:
        put(
            at,
            (signal.sawtooth(2 * np.pi * 123 * t) + signal.sawtooth(2 * np.pi * 118 * t))
            * env(t, 0.009, 0.052),
            0.127,
        )


def creak(at, length):
    t = axis(length)
    put(
        at,
        (osc(t, 212 + 14 * osc(t, 4)) + osc(t, 396 - 58 * t) + noise(t, 297, 890))
        * env(t, 0.073, 0.108),
        0.028,
        -0.25,
    )


def flames(a, b):
    for side in [-0.78, 0.78]:
        t = axis(b - a)
        put(
            a,
            (noise(t, 56, 372) * 0.81 + noise(t, 1436, 6880) * 0.18)
            * env(t, 0.2, 0.39)
            * (0.68 + 0.21 * osc(t, 1.6)),
            0.055,
            side,
        )
        for _ in range(int(11 * (b - a))):
            t = axis(0.058)
            put(
                rng.uniform(a, b),
                noise(t, 611, 5413) * np.exp(-110 * t),
                rng.uniform(0.008, 0.051),
                side,
            )


def score():
    last = SHOTS["porch"][0]
    step = 60 / 122
    for j in range(math.ceil(last / step)):
        at = j * step
        if SHOTS["glasses"][0] < at < SHOTS["hero"][0]:
            continue
        base = [55, 55, 51.913, 41.203, 55, 61.735, 51.913, 41.203][(j // 8) % 8]
        if j % 2 == 0:
            t = axis(min(1.47, last - at))
            put(
                at,
                (osc(t, base) + 0.51 * osc(t, base * 2 + 0.16) + 0.3 * osc(t, base * 3))
                * env(t, 0.024, 0.35)
                * np.exp(-1.9 * t),
                0.21,
                bus=music,
            )
        if j % 4 != 3:
            t = axis(0.38)
            put(
                at,
                (osc(t, base * [4, 6, 8, 9][j % 4]) + 0.31 * osc(t, base * 12))
                * env(t, 0.007)
                * np.exp(-8 * t),
                0.076,
                (-1) ** j * 0.43,
                music,
            )
        if j % 8 == 0:
            t = axis(min(step * 8, last - at))
            for i, f in enumerate([3, 4, 4.76, 6.01]):
                put(at, osc(t, base * f) * env(t, 0.79, 0.9), 0.026, (-1) ** i * 0.66, music)
    for i, f in enumerate((146.832, 220, 293.665, 369.994, 440, 554.365, 659.255)):
        a = last + i * 0.085
        t = axis(END - a)
        put(
            a,
            (osc(t, f) + 0.71 * osc(t, f + 0.63) + 0.18 * osc(t, 2 * f))
            * env(t, 0.08, 0.77)
            * np.exp(-0.36 * t),
            0.081,
            (-1) ** i * 0.38,
            music,
        )


def events():
    hit(0, 0.7)
    for a, b in [
        ("hook", "button"),
        ("hero", "hero"),
        ("brace", "descent"),
        ("case", "verge"),
    ]:
        flames(SHOTS[a][0], SHOTS[b][1])
    flames(when(4, "flames"), SHOTS["glasses"][1])
    for name in ["fall", "door", "fumes", "brace", "low", "find", "case"]:
        cue(SHOTS[name][0], name in ("brace", "low", "find"))
    for n, k in [(5, "buckle"), (8, "clicks"), (10, "handle"), (17, "nine")]:
        metal(when(n, k))
    metal(mix_shot("fasten", 0.83))
    creak(when(2, "hanging"), 0.86)
    creak(when(8, "frame"), 0.46)
    creak(when(10, "turn"), 0.69)
    for n in ("lend", "detour", "rebound", "grips", "descent"):
        cue(SHOTS[n][0], n != "rebound")
    for at, vol in [
        (when(12, "jammed"), 0.38),
        (when(13, "bounces"), 0.6),
        (when(13, "windows") - 0.146, 0.52),
        (when(15, "step"), 0.34),
        (when(15, "seats"), 0.32),
        (when(15, "together"), 0.49),
        (when(16, "jump"), 0.24),
    ]:
        hit(at, vol)
    for at in (when(13, "tests"), when(15, "bar"), when(15, "flat")):
        metal(at)
    creak(when(15, "drive"), 0.95)
    for at, span in [
        (when(11, "first"), 1.84),
        (when(15, "together"), SHOTS["case"][0] - when(15, "together")),
    ]:
        t = axis(span)
        put(at, noise(t, 1120, 10300) * env(t, 0.12, 0.22), 0.023, 0.22)
    # Short resonant knocks without the sound of breaking glass. The bag has
    # a softer attack. A scraping tail tracks the passenger down the bodywork.
    for at, level in ((when(13, "bounces"), 0.061), (when(13, "windows") - 0.146, 0.028)):
        t = axis(0.48)
        put(
            at,
            (osc(t, 356) + 0.56 * osc(t, 677) + 0.24 * osc(t, 1377))
            * env(t, 0.001)
            * np.exp(-12 * t),
            level,
            0.18,
        )
    cue(when(13, "open"), True)
    t = axis(0.87)
    put(when(16, "feet") - 0.09, noise(t, 430, 1840) * env(t, 0.19, 0.22), 0.034, -0.14)
    creak(when(16, "swing"), 0.36)
    for n, k in [(2, "fall"), (3, "stick"), (10, "tonight")]:
        t = axis(0.48)
        put(when(n, k) - 0.14, noise(t, 133, 1030) * env(t, 0.26, 0.22), 0.095)
    hit(mix_shot("circus", 0.607), 0.48)
    for j in range(3):
        t = axis(0.38)
        put(
            mix_shot("circus", 0.78 + 0.048 * j),
            osc(t, 740 + j * 181) * env(t) * np.exp(-7 * t),
            0.083,
        )
    for a, b in [
        (when(4, "friday"), when(5, "he punches")),
        (when(17, "get"), SHOTS["porch"][0]),
    ]:
        t = axis(b - a)
        for side in [-0.9, 0.9]:
            put(a, noise(t, 1396, 10163) * env(t, 0.18, 0.34), 0.013, side)
    t = axis(when(4, "slams") - when(4, "skids"))
    put(
        when(4, "skids"),
        (osc(t, 733 + 46 * t + 7 * osc(t, 4)) + noise(t, 480, 2049)) * env(t, 0.32, 0.089),
        0.078,
    )
    impact = when(4, "slams")
    # Tire wash pans past the lens. Low, resonant body drag outlasts the glass.
    wash = axis(SHOTS["wheel"][1] - SHOTS["wheel"][0])
    put(
        when(4, "riding"),
        (noise(wash, 130, 920) + 0.39 * noise(wash, 1900, 9000)) * env(wash, 0.23, 0.22),
        0.071,
        -0.48,
    )
    creak(when(4, "curve"), 0.71)
    creak(when(4, "on a wet"), 0.59)
    hit(impact, 1.46)
    drag = axis(when(4, "flames") - impact)
    q = drag / drag[-1]
    a = (
        (
            noise(drag, 58, 379)
            + 0.45 * noise(drag, 1343, 3498)
            + 0.66 * osc(drag, 116 - 38 * q + osc(drag, 13))
        )
        * env(drag, 0.022, 0.33)
        * (1 - q) ** 0.6
    )
    put(impact, a * (1 - q), 0.105, -0.81)
    put(impact, a * q, 0.17, 0.84)
    hit(when(4, "flames") - 0.21, 0.42)
    creak(when(4, "flames") - 0.17, 0.37)
    puff = axis(0.81)
    put(when(10, "and push"), noise(puff, 690, 7027) * env(puff, 0.097, 0.54), 0.038, -0.63)
    for j in range(124):
        t = axis(0.24)
        f = rng.uniform(1387, 8486)
        put(
            impact + rng.exponential(0.356),
            (osc(t, f) + 0.37 * osc(t, f * 1.6)) * np.exp(-29 * t) * env(t, 0.001),
            rng.uniform(0.009, 0.058),
            rng.uniform(-1, 1),
        )
    hit(when(5, "there"), 0.69)
    hit(when(5, "down"), 0.48)
    metal(when(5, "he never") + 0.29)
    for k in ("right", "a few", "breaths"):
        t = axis(0.329)
        put(
            when(5, k),
            (noise(t, 380, 1769) * 0.71 + np.tanh(osc(t, 164 - 82 * t) * 3))
            * env(t, 0.033, 0.185)
            * np.exp(-3 * t),
            0.116,
        )
    hit(SHOTS["escape"][0], 0.41)
    t = axis(SHOTS["porch"][0] - when(17, "upwind"))
    put(
        when(17, "upwind"),
        np.sin(2 * np.pi * np.cumsum(617 + 157 * osc(t, 0.51)) / R) * env(t, 0.69, 1.25),
        0.015,
        0.49,
    )
    for n in ("aid", "verge", "porch", "chase"):
        for i in range(3 if n == "chase" else 5):
            t = axis(0.145)
            put(
                mix_shot(n, (0.036 + i / 3) if n == "chase" else 0.08 + i * 0.18),
                noise(t, 106, 456) * np.exp(-33 * t),
                0.081,
                (-1) ** i * 0.23,
            )
    t = axis(0.79)
    put(mix_shot("catch", 0.04), noise(t, 185, 1380) * env(t, 0.21, 0.53), 0.024)
    for i, f in enumerate((493.88, 554.37, 659.26, 880, 1108.73)):
        a = mix_shot("react", 0.28) + i * 0.236
        t = axis(END - a)
        put(
            a,
            (osc(t, f) + 0.28 * osc(t, 2 * f + 0.38)) * env(t, 0.012, 0.73) * np.exp(-1.38 * t),
            0.068,
            0.39 * (-1) ** i,
            music,
        )
    for i, f in enumerate((164.81, 246.94, 329.63, 415.3, 493.88, 659.26)):
        a = mix_shot("catch", 0.32) + i * 0.052
        t = axis(END - a)
        put(
            a,
            (osc(t, f) + 0.58 * osc(t, f + 0.44)) * env(t, 0.14, 1.16) * np.exp(-0.48 * t),
            0.069,
            0.29 * (-1) ** i,
            music,
        )


def mix_shot(n, f):
    a, b = SHOTS[n]
    return a + (b - a) * f


def master(directory=W):
    score()
    events()
    # Calibrate the music to the recorded narration (or the same nominal VO level).
    target = 0.124
    result = fx
    if DATA["mode"] == "recorded":
        with wave.open(str(W / "voice.wav")) as f:
            x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype("f") / 32768
        x = signal.resample_poly(x, 2, 1)
        result[: len(x)] += x[:, None] * (target / np.std(x))
    music[:] *= target * 10 ** (-26 / 20) / np.std(music)
    result += music
    result[:] = np.tanh(1.43 * result)
    (directory / "mix3.f32").write_bytes(result.astype("<f4").tobytes())
    cmd = [
        "ffmpeg",
        "-threads",
        "2",
        "-hide_banner",
        "-nostats",
        "-y",
        "-f",
        "f32le",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-i",
        str(directory / "mix3.f32"),
        "-af",
    ]
    effect = "loudnorm=I=-14:TP=-2.0:LRA=9:print_format=json"

    def run(s, tail):
        log = subprocess.run(cmd + [s] + tail, capture_output=True, check=True).stderr.decode()
        return json.loads(log[log.rindex("{") :])

    data = run(effect, ["-f", "null", "-"])
    effect += ":measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true".format(
        **data
    )
    print(run(effect, ["-ar", "48000", str(directory / "mix3.wav")]))


if __name__ == "__main__":
    master()
