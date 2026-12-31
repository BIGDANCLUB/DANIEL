"""Wind, nylon and handles for SKY-003."""

from script import *
from sfx import *


def flutter(a, b, level=0.04, rate=11):
    """Loose cloth beating in the air."""
    t = axis(b - a)
    beat = np.maximum(0, osc(t, rate) + 0.4 * osc(t, rate * 1.7)) ** 2
    for side in (-0.6, 0.6):
        put(a, noise(t, 160, 1900) * beat * env(t, 0.05, 0.1), level, side)


def bang(at, level=1.0):
    """A canopy filling: deep thump and a crack of cloth."""
    hit(at, 0.6 * level)
    t = axis(0.4)
    put(at, noise(t, 120, 2400) * np.exp(-11 * t) * env(t, 0.004), 0.16 * level)


def impact(at, level=1.0):
    """Body into turf: sub drop, crack, a second lighter hit, then soil raining down."""
    hit(at, 1.5 * level)
    low(at, 1.1, 0.16 * level)
    t = axis(0.5)
    put(at, noise(t, 60, 900) * np.exp(-9 * t) * env(t, 0.002), 0.34 * level)
    slap(at, 1.2 * level)
    hit(at + 0.5, 0.55 * level)
    rng = np.random.default_rng(9)
    for k in range(26):
        d = axis(0.05)
        put(at + 0.45 + 0.9 * rng.random() ** 1.3, noise(d, 300, 2600) * np.exp(-70 * d) * env(d, 0.002), 0.05 * level * rng.uniform(0.4, 1), rng.uniform(-0.8, 0.8))


def events():
    s = SHOTS
    rush(0, s["flop"][0] + 0.05, 0.075)
    flutter(0, s["flop"][0], 0.05)
    for k in range(4):
        slap(0.1 + 0.24 * k, 0.6)
    swish(s["spin"][0], 0.8, 200, 2400, 0.09)
    impact(s["flop"][0] + 0.24, 1.0)
    bed(*s["fall"], 150, 1300, 0.03)
    for k in range(5):
        beep(s["fall"][0] + 0.55 * k + 0.2, (1400,), 0.05, 0.02)
    swish(when(2, "twenty") - 0.1, 0.6, 120, 1500, 0.08)
    bed(*s["octo"], 200, 1200, 0.014)
    for k in range(7):
        sine(s["octo"][0] + 0.25 + 0.42 * k, 240 + 50 * (k % 3), 520, 0.14, 0.035, 0.4 * (-1) ** k)
    # Plane, then the rush of open air.
    t = axis(when(4, "steps") + 0.5 - s["door"][0])
    put(s["door"][0], (signal.sawtooth(2 * np.pi * 88 * t) * 0.35 + osc(t, 44) + 0.4 * noise(t, 90, 900)) * env(t, 0.15, 0.5), 0.05)
    rush(when(4, "steps"), s["slam"][0] + 0.3, 0.07)
    metal(when(4, "handle") - 0.1, 0.5)
    bang(s["knot"][0] + 0.12, 0.8)
    flutter(s["knot"][0], s["slam"][0] + 0.3, 0.05, 13)
    for k in range(4):
        slap(s["tug"][0] + 0.15 + 0.3 * k, 0.7)
    swish(s["whirl"][0], 1.2, 180, 2200, 0.09)
    for k in range(5):
        beep(s["dial"][0] + 0.1 + 0.28 * k, (1760, 2640), 0.08, 0.022)
    metal(when(5, "fires"), 0.7)
    bang(when(5, "fires") + 0.15, 0.7)
    swish(s["wrap"][0], 1.4, 140, 1500, 0.1)
    swish(s["plunge"][0], s["plunge"][1] - s["plunge"][0] + 0.25, 160, 3400, 0.13)
    impact(s["slam"][0] + 0.3, 1.25)
    bed(*s["glasses"], 300, 1600, 0.008)
    # Mike.
    rush(s["hero"][0], s["hero"][1], 0.045)
    flutter(s["hero"][0], s["hero"][1], 0.025, 9)
    # Calm: the wind drops back, one soft cue per point.
    bed(s["calm"][0], s["two"][1], 150, 1200, 0.03)
    beep(when(9, "two"), (988, 1480), 0.12, 0.03)
    beep(when(9, "used"), (660,), 0.14, 0.03)
    beep(s["check"][0] + 0.2, (1320, 1980), 0.12, 0.03)
    bed(*s["limit"], 150, 1300, 0.026)
    low(when(10, "twenty"), 1.4, 0.1)
    flutter(*s["judge"], 0.03, 9)
    bed(s["clean"][0], s["throw"][0], 150, 1200, 0.03)
    beep(s["clean"][0] + 0.25, (988, 1480), 0.12, 0.03)
    swish(when(12, "flies"), 0.8, 300, 2600, 0.08)
    slap(when(12, "tangle"), 0.6)
    swish(when(12, "so"), 0.35, 400, 2400, 0.05)
    beep(when(12, "bad"), (880,), 0.09, 0.03)
    beep(when(12, "first"), (1174,), 0.09, 0.03)
    beep(when(13, "one") + 0.1, (1320, 1980), 0.12, 0.03)
    slap(when(14, "each") + 0.1, 0.35)
    metal(when(16, "let") + 0.05, 0.9)
    bang(when(16, "let") + 0.12, 0.6)
    beep(when(18, "still"), (988, 1480), 0.14, 0.03)
    rush(s["throw"][0], s["open"][0] + 0.3, 0.05)
    metal(when(15, "throws") + 0.1, 0.9)
    bang(when(15, "throws") + 0.22, 0.5)
    swish(s["loose"][0], 1.1, 140, 1400, 0.09)
    metal(s["second"][0] + 0.6, 0.9)
    bang(s["open"][0] + 0.32, 1.1)
    bed(s["open"][0] + 0.6, s["open"][1], 220, 1100, 0.018)
    for k in range(3):
        swish(s["rigger"][0] + 0.2 + 0.6 * k, 0.35, 700, 4200, 0.03)
    bed(*s["once"], 220, 1100, 0.016)
    beep(when(20, "small"), (988, 1480), 0.16, 0.035)
    beep(when(20, "fire"), (1480, 1976), 0.2, 0.035)
    bed(s["glide"][0], when(21, "knees"), 220, 1100, 0.02)
    hit(when(21, "knees"), 0.55)
    swish(when(21, "knees") + 0.25, 0.7, 160, 1100, 0.06)


if __name__ == "__main__":
    master(events)
