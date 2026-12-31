"""Rain, thunder and electricity for PWR-006."""

from script import *
from sfx import *


def zap(a, b, level=0.05):
    """Mains hum with ragged crackle."""
    t = axis(b - a)
    rng = np.random.default_rng(int(a * 100))
    gate = np.repeat(rng.random(int((b - a) * 34) + 2) > 0.42, int(R / 34) + 1)[: len(t)]
    put(a, signal.sawtooth(2 * np.pi * 120 * t) * env(t, 0.006, 0.05), level * 0.55)
    put(a, noise(t, 1800, 11000) * gate * env(t, 0.003, 0.04), level * 1.3, 0.25)


def thunder(at, level=0.14, d=2.2):
    t = axis(d)
    put(at, noise(t, 28, 190) * np.exp(-1.7 * t) * (0.7 + 0.3 * osc(t, 2.7)) * env(t, 0.02, 0.5), level)
    put(at, noise(t, 300, 2600) * np.exp(-9 * t), level * 0.3)


def rain(a, b, level=0.022):
    bed(a, b, 700, 7600, level, 0.23, 0.12, 0.12)


def scrape(at, d=0.3, level=0.05):
    t = axis(d)
    put(at, noise(t, 260, 1900) * np.sin(np.pi * t / d) ** 1.4, level)


def heart(a, b, bpm, level=0.11):
    """Lub-dub under the scans."""
    k = 60 / bpm
    x = a + 0.03
    while x < b - 0.1:
        sine(x, 78, 46, 0.13, level)
        sine(x + min(0.2, 0.3 * k), 66, 40, 0.11, 0.7 * level)
        x += k


def scan_hum(n):
    a, b = SHOTS[n]
    t = axis(b - a)
    put(a, (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 221 * t)) * env(t, 0.05, 0.1), 0.014)
    beep(a + 0.02, (1320, 1980), 0.09, 0.016)


def events():
    s = SHOTS
    rain(0, s["down"][1], 0.03)
    # Cold open: whip, door, boot, blast, road, silence.
    swish(0, 0.12, 500, 4200, 0.09)
    hit(0.09, 1.6)
    metal(0.1, 1.1)
    thunder(0.09, 0.15, 1.6)
    zap(0.09, s["leap"][1], 0.075)
    hit(s["leap"][0] + 0.05, 0.8)
    metal(s["leap"][0] + 0.06, 0.7)
    swish(s["leap"][0] + 0.12, 0.45, 250, 1900, 0.07)
    hit(s["jolt"][0] + 0.02, 1.2)
    zap(s["jolt"][0], s["jolt"][1], 0.12)
    for k in (0.10, 0.42):  # each scan
        sine(s["jolt"][0] + k, 1500, 420, 0.14, 0.06)
    hit(s["blown"][0] + 0.02, 1.5)
    low(s["blown"][0], 0.8, 0.18)
    zap(s["blown"][0], s["blown"][1], 0.06)
    swish(s["blown"][0] + 0.05, 0.6, 180, 1700, 0.11)
    a = s["down"][0] + 0.10
    hit(a, 1.6)
    slap(a, 1.2)
    t = axis(0.5)
    put(a + 0.01, noise(t, 600, 6000) * np.exp(-8 * t), 0.1)
    hit(a + 0.3, 0.8)
    scrape(a + 0.05, 0.45, 0.06)
    zap(s["down"][0], s["down"][0] + 0.9, 0.03)
    thunder(s["down"][0] + 0.78, 0.08, 1.4)
    low(s["down"][0] + 0.5, 1.1, 0.17)
    hit(s["rings"][0] + 0.02, 0.9)
    swish(s["rings"][0], 0.6, 120, 1500, 0.08)
    for k in range(8):
        sine(s["rings"][0] + 0.1 + 0.1 * k, 260 + 45 * k, 300 + 45 * k, 0.1, 0.028)
    for k in range(9):
        beep(when(2, "thirty") + k * (when(2, "feet") - when(2, "thirty")) / 9, (900 + 50 * k,), 0.035, 0.016)
    slap(when(2, "one step") + 0.35, 0.6)
    zap(when(2, "current") - 0.15, s["legs"][1], 0.035)
    for n, r in (("legs", 120), ("circuit", 110), ("run", 170)):
        scan_hum(n)
        heart(*s[n], r, 0.1)
    sine(when(2, "up"), 320, 980, 0.3, 0.035)
    sine(when(2, "down"), 980, 320, 0.3, 0.035)
    zap(s["flamingo"][0] + 0.1, s["flamingo"][0] + 0.7, 0.018)
    sine(when(3, "flamingo"), 620, 1050, 0.13, 0.05)
    sine(when(3, "flamingo") + 0.17, 760, 560, 0.18, 0.045)
    beep(when(3, "one leg"), (880, 1320), 0.16, 0.03)
    rain(s["pole"][0], s["glasses"][1], 0.026)
    thunder(s["pole"][0] + 0.25, 0.15)
    hit(s["pole"][0] + 0.62, 1.3)
    creak(s["pole"][0] + 0.66, 0.8)
    zap(s["pole"][0] + 0.62, s["pole"][0] + 1.35, 0.06)
    hit(s["drop"][0] + 0.55, 1.2)
    metal(s["drop"][0] + 0.57, 1.0)
    zap(s["drop"][0] + 0.55, s["drop"][0] + 1.4, 0.065)
    metal(s["open"][0] + 0.4, 0.5)
    creak(s["open"][0] + 0.55, 0.7)
    slap(s["foot"][0] + 0.85 * (s["foot"][1] - s["foot"][0]), 0.6)
    zap(s["wire"][0] + 0.03, s["wire"][1], 0.07)
    zap(s["circuit"][0], s["circuit"][1], 0.03)
    for k, w in enumerate(("the hand", "the foot", "heart")):
        beep(when(5, w), (700 + 160 * k, 1400 + 320 * k), 0.12, 0.028)
    low(when(5, "heart"), 0.8, 0.2)
    for k in range(4):
        buzz(when(5, "heart") + 0.13 * k, 0.05)
    zap(s["neighbor"][0], s["close"][0], 0.024)
    steps(s["neighbor"][0] + 0.05, 5, 0.31)
    zap(s["close"][0] + 0.22, s["close"][1], 0.075)
    low(s["glasses"][0] + 0.1, 1.5, 0.14)
    rain(s["hero"][0], s["stays"][1], 0.02)
    thunder(s["hero"][0] + 0.3, 0.09)
    for k in range(3):
        buzz(when(7, "tires") + 0.13 * k, 0.07)
    beep(when(7, "metal"), (660, 990, 1320), 0.35, 0.028)
    zap(s["shell"][0], s["shell"][1], 0.02)
    rain(s["call"][0], s["smoke"][1], 0.02)
    dial911(8)
    zap(s["silent"][0] + 0.2, s["silent"][0] + 0.42, 0.012)
    low(when(8, "live"), 0.9, 0.08)
    metal(when(8, "back on") - 0.12, 0.8)
    zap(when(8, "back on") - 0.05, s["back"][1], 0.085)
    hit(when(8, "back on") - 0.05, 0.9)
    bed(s["smoke"][0], s["smoke"][1], 60, 900, 0.022, 7.3, 0.5, 0.3)
    metal(when(9, "get") - 0.05, 0.4)
    zap(when(9, "ground") - 0.05, s["both"][1], 0.05)
    rain(s["cross"][0], s["ruler"][1], 0.024)
    swish(when(9, "cross"), 0.35, 400, 2200, 0.04)
    swish(s["jump"][0] + 0.12, 0.5, 250, 1900, 0.06)
    thunder(s["jump"][0] + 0.3, 0.07)
    at = s["land"][0] - 0.12
    hit(at, 0.9)
    t = axis(0.45)
    put(at + 0.02, noise(t, 700, 6500) * np.exp(-9 * t), 0.09)
    steps(s["run"][0] + 0.05, 3, 0.22)
    zap(s["run"][0], s["run"][1], 0.045)
    x = s["shuffle"][0] + 0.1
    while x < s["ruler"][1] - 0.3:
        fast = x > s["ruler"][0]
        scrape(x, 0.24 if fast else 0.36, 0.028 if fast else 0.05)
        x += 0.3 if fast else 0.46
    for i, f in enumerate((523.25, 659.25, 783.99)):
        beep(s["ruler"][1] - 0.35 + 0.07 * i, (f, 2 * f), 0.22, 0.024)
    rain(s["touch"][0], s["touch"][1], 0.024)
    zap(when(11, "or you're") + 0.05, s["touch"][1], 0.08)
    low(when(11, "next"), 0.8, 0.16)
    bed(s["crew"][0], s["crew"][1], 60, 340, 0.02, 0.4, 0.2, 0.3)
    for k in range(2):
        beep(s["crew"][0] + 0.2 + 0.7 * k, (1050,), 0.28, 0.008, 0.4)


if __name__ == "__main__":
    master(events, 5.0, 0.5)
