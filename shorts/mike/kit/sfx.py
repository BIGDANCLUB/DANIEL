"""Shared synthesised effects on top of ../bus/sound.py. No samples."""

from script import *
import sound
from sound import *


def rush(a, b, level=0.07):
    """Air tearing past a falling car, with a loose panel rattle."""
    t = axis(b - a)
    for side in (-0.8, 0.8):
        put(a, (noise(t, 80, 620) + 0.3 * noise(t, 900, 3800)) * env(t, 0.12, 0.09) * (0.75 + 0.25 * osc(t, 3.1)), level, side)
    rattle = noise(t, 260, 1500) * (np.maximum(0, osc(t, 17)) ** 3)
    put(a, rattle * env(t, 0.1, 0.05), level * 0.7, 0.2)


def screech(at, d=1.0, level=0.085):
    t = axis(d)
    f = 2350 - 900 * t / d
    tone = np.sin(2 * np.pi * np.cumsum(f + 60 * osc(t, 31)) / R)
    fall = (1 - t / d) ** 0.7
    put(at, (tone * 0.5 + noise(t, 1700, 5200) + 0.8 * noise(t, 90, 420)) * env(t, 0.008, 0.2) * fall, level, -0.1)


def swish(at, d=0.4, lo=300, hi=2600, level=0.06, pan=0):
    t = axis(d)
    put(at, noise(t, lo, hi) * np.sin(np.pi * t / d) ** 2, level, pan)


def beep(at, fs, d=0.12, level=0.03, pan=0):
    t = axis(d)
    put(at, sum(osc(t, f) for f in fs) * env(t, 0.006, 0.02), level, pan)


def buzz(at, d=0.09):
    t = axis(d)
    put(at, signal.sawtooth(2 * np.pi * 120 * t) * env(t, 0.002, 0.02), 0.045, 0.3)


def slap(at, level=0.5):
    t = axis(0.12)
    put(at, (noise(t, 200, 1800) + osc(t, 190)) * np.exp(-45 * t) * env(t, 0.001), 0.1 * level, -0.35)


def steps(at, n, gap):
    for i in range(n):
        t = axis(0.145)
        put(at + i * gap, noise(t, 106, 456) * np.exp(-33 * t), 0.081, (-1) ** i * 0.23)


def sine(at, f0, f1, d, level=0.05, pan=0, wob=0.0):
    t = axis(d)
    f = f0 * (f1 / f0) ** (t / d) * (1 + wob * osc(t, 7))
    put(at, np.sin(2 * np.pi * np.cumsum(f) / R) * env(t, 0.01, min(0.2, d / 3)), level, pan)


def low(at, d=1.5, level=0.13):
    """Sober note under a hard fact."""
    t = axis(d)
    put(at, (osc(t, 49) + 0.5 * osc(t, 73.4)) * env(t, 0.02, 0.6 * d) * np.exp(-1.2 * t), level)


def bed(a, b, lo, hi, level=0.03, slow=0.6, depth=0.25, fade=0.4):
    """Continuous filtered noise: wind, surf, rain, traffic."""
    t = axis(b - a)
    for side, ph in ((-0.8, 0), (0.8, 0.35)):
        put(a, noise(t, lo, hi) * env(t, fade, fade) * (1 - depth + depth * osc(t + ph, slow)), level, side)


def dial911(p, phrase="nine one one"):
    i = index(p, phrase)
    for k in range(3):
        beep(ROWS[p - 1][i + k][1], (852, 1477) if k == 0 else (697, 1209), 0.13, 0.022)


def tag_cues():
    tags = __import__("overlay").C.tags
    names = list(SHOTS)
    for n, v in tags.items():
        if tags.get(names[names.index(n) - 1]) != v:
            cue(SHOTS[n][0], not v[0])


def stamp_cues():
    """Low double buzz and a thud with each big cross."""
    for at, _ in __import__("overlay").C.stamps:
        hit(at, 0.55)
        for k in (0, 0.13):
            t = axis(0.1)
            put(at + k, (signal.sawtooth(2 * np.pi * 148 * t) + 0.6 * signal.sawtooth(2 * np.pi * 157 * t)) * env(t, 0.003, 0.03), 0.045)


def homecoming():
    steps(SHOTS["porch"][0] + 0.05, 3, 0.55)
    steps(SHOTS["chase"][0] + 0.03, 4, 0.31)
    t = axis(0.79)
    put(mix_shot("catch", 0.04), noise(t, 185, 1380) * env(t, 0.21, 0.53), 0.024)
    for i, f in enumerate((493.88, 554.37, 659.26, 880, 1108.73)):
        a = mix_shot("react", 0.28) + i * 0.236
        t = axis(END - a)
        put(a, (osc(t, f) + 0.28 * osc(t, 2 * f + 0.38)) * env(t, 0.012, 0.73) * np.exp(-1.38 * t), 0.068, 0.39 * (-1) ** i, music)
    for i, f in enumerate((164.81, 246.94, 329.63, 415.3, 493.88, 659.26)):
        a = mix_shot("catch", 0.32) + i * 0.052
        t = axis(END - a)
        put(a, (osc(t, f) + 0.58 * osc(t, f + 0.44)) * env(t, 0.14, 1.16) * np.exp(-0.48 * t), 0.069, 0.29 * (-1) ** i, music)


def duck(end, gain=0.45):
    """Pull the effects down under every spoken word of a loud cold open; they surge back in the gaps."""
    n = int(end * R)
    g = np.ones(n, "f")
    for row in ROWS:
        for _, x, y, *_r in row:
            if x < end:
                g[int(max(0, x - 0.02) * R) : int((y + 0.02) * R)] = gain
    k = np.hanning(int(0.05 * R))
    pad = np.r_[np.full(len(k), g[0]), g, np.ones(len(k))]
    sound.fx[:n] *= np.convolve(pad, k / k.sum(), "same")[len(k) : len(k) + n, None].astype("f")


def master(events, loud=0, gain=0.45):
    def both():
        tag_cues()
        stamp_cues()
        events()
        if loud:
            duck(loud, gain)
        homecoming()

    sound.events = both
    sound.master(W)
    (W / "mix3.f32").unlink(missing_ok=True)
