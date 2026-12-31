"""Engine, tyres, metal and highway wind for RUN-007."""

from script import *
from sfx import *


def motor(a, b, f0, f1, level=0.05, rough=0.25):
    """Four-stroke note gliding from f0 to f1 Hz."""
    t = axis(b - a)
    f = f0 * (f1 / f0) ** (t / max(0.05, b - a))
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.012 * osc(t, 9))) / R
    x = 0.55 * signal.sawtooth(ph) + 0.35 * signal.sawtooth(0.5 * ph) + 0.25 * np.sin(2 * ph)
    k = np.hanning(33)
    x = np.convolve(x, k / k.sum(), "same") + rough * noise(t, 120, 900)
    put(a, x * env(t, 0.04, 0.06), level)


def screech_(at, d, level=0.09, pan=0):
    screech(at, d, level)


def clunk(at, level=0.6):
    t = axis(0.16)
    put(at, (osc(t, 118) + 0.5 * noise(t, 260, 1500)) * np.exp(-34 * t) * env(t, 0.001), 0.16 * level)


def click(at, level=0.05):
    t = axis(0.03)
    put(at, noise(t, 1500, 7000) * np.exp(-160 * t), level)


def heart(a, b, bpm, level=0.1):
    k, x = 60 / bpm, a + 0.03
    while x < b - 0.1:
        sine(x, 78, 46, 0.13, level)
        sine(x + min(0.2, 0.3 * k), 66, 40, 0.11, 0.7 * level)
        x += k


def hum(n):
    a, b = SHOTS[n]
    t = axis(b - a)
    put(a, (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 221 * t)) * env(t, 0.05, 0.1), 0.013)
    beep(a + 0.02, (1320, 1980), 0.09, 0.015)


def road(a, b, level=0.024):
    bed(a, b, 70, 900, level, 0.7, 0.15, 0.08)


def events():
    s = SHOTS
    # Cold open.
    motor(0, s["flip"][0] + 0.1, 96, 236, 0.10, 0.4)
    road(0, s["out"][0], 0.05)
    hit(0.04, 0.9)
    screech(0.08, 0.6, 0.06)
    swish(0.3, 0.6, 200, 2400, 0.09, -0.5)
    for k in range(2):
        hit(s["pumps"][0] + 0.15 + 0.30 * k, 0.6)
        clunk(s["pumps"][0] + 0.15 + 0.30 * k, 1.2)
    hit(s["flip"][0] + 0.02, 1.7)
    metal(s["flip"][0] + 0.02, 1.4)
    metal(s["flip"][0] + 0.2, 0.8)
    swish(s["flip"][0] + 0.1, 0.6, 150, 1500, 0.10)
    a = s["out"][0] + 0.10
    hit(a, 1.8)
    metal(a, 1.2)
    t = axis(0.6)
    put(a, noise(t, 300, 5200) * np.exp(-7 * t), 0.12)
    creak(a + 0.35, 0.5)
    bed(a + 0.2, s["out"][1] + 0.1, 1800, 8000, 0.022, 0.6, 0.2, 0.15)  # steam
    low(a + 0.25, 1.1, 0.16)
    # Power draining out of the pedal.
    a = s["weaker"][0]
    motor(a, s["weaker"][1], 118, 126, 0.03)
    for k in range(3):
        x = a + 0.22 + 0.62 * k
        hit(x, 0.7 - 0.12 * k)
        clunk(x, 1.2)
        sine(x + 0.04, 620 - 150 * k, 300 - 70 * k, 0.32, 0.05)
    beep(a + 0.22 + 0.62 * 2 + 0.3, (330, 247), 0.35, 0.035)
    # The booster.
    for n in ("booster", "gone", "burns"):
        hum(n)
    motor(s["booster"][0], s["booster"][1], 52, 52, 0.018)
    x = when(2, "assist")
    slap(x - 0.05, 0.6)
    sine(x, 260, 880, 0.35, 0.045)
    motor(when(2, "floor"), s["gone"][1], 60, 190, 0.04)
    sine(when(2, "floor") + 0.4, 900, 180, 1.2, 0.04, 0, 0.02)
    bed(when(2, "floor") + 0.3, s["gone"][1], 1200, 6000, 0.026, 2, 0.2, 0.1)
    k, end = s["burns"][0] + 0.15, when(2, "until") + 0.05
    i = 0
    while k < end:
        slap(k, 0.7)
        sine(k + 0.03, 520 - 90 * i, 300 - 60 * i, 0.2, 0.035)
        k, i = k + 0.30, min(3, i + 1)
    hit(when(2, "brick") - 0.1, 0.9)
    clunk(when(2, "brick") - 0.1, 1.2)
    # Tortoise.
    motor(s["tortoise"][0], s["tortoise"][1], 210, 330, 0.022, 0.1)
    for k in (0, 0.17):
        beep(when(3, "tortoise") + k, (660, 830), 0.12, 0.04)
    swish(when(3, "late"), 0.5, 300, 2600, 0.04, 0.4)
    # The drive.
    road(s["highway"][0], s["glasses"][0], 0.022)
    motor(s["highway"][0], s["highway"][1], 70, 72, 0.02)
    slap(when(4, "right") - 0.15, 0.8)
    t = axis(0.3)
    put(when(4, "drops"), noise(t, 200, 1400) * np.sin(np.pi * t / 0.3) ** 2, 0.05)
    motor(s["passing"][0], s["stuck"][0], 74, 108, 0.035)
    motor(s["stuck"][0], s["needle"][0], 108, 122, 0.035)
    clunk(when(5, "stays"), 0.8)
    low(when(5, "stays"), 1.0, 0.12)
    motor(s["needle"][0], s["kill"][0] + 0.25, 122, 205, 0.045)
    for w in ("eighty", "ninety", "a hundred"):
        beep(when(5, w) - 0.05, (1180, 1770), 0.08, 0.022)
    for x in (when(5, "he pumps") + 0.3, when(5, "once") + 0.1, when(5, "twice") + 0.1):
        slap(x, 0.9)
        clunk(x, 0.8)
    hit(s["brick"][0] + 0.05, 0.8)
    creak(s["brick"][0] + 0.2, 0.5)
    click(when(5, "engine"), 0.12)
    motor(s["kill"][0] + 0.25, s["heavy"][0] + 0.2, 200, 40, 0.04)
    for k in range(3):
        beep(when(5, "engine") + 0.16 + 0.22 * k, (740,), 0.1, 0.018)
    hum("heavy")
    heart(*s["heavy"], 165, 0.11)
    creak(when(5, "power"), 0.9)
    swish(s["reach"][0] + 0.2, 0.5, 250, 1500, 0.045)
    road(s["curve"][0], s["curve"][1], 0.04)
    screech(s["curve"][1] - 0.55, 0.7, 0.10)
    hit(s["glasses"][0] - 0.03, 1.6)
    metal(s["glasses"][0] - 0.02, 1.2)
    k, g = s["glasses"][0] + 0.25, 0.24
    while k < s["glasses"][1] - 0.1:  # hubcap settling
        metal(k, 0.22)
        k, g = k + g, g * 0.86
    low(s["glasses"][0] + 0.1, 1.5, 0.14)
    # Mike.
    road(s["hero"][0], s["press"][1], 0.024)
    motor(s["hero"][0], s["press"][0] + 0.1, 128, 150, 0.026)
    hit(when(7, "hard"), 1.0)
    clunk(when(7, "hard"), 1.3)
    motor(s["press"][0] + 0.1, s["neutral"][0], 150, 120, 0.028)
    hum("hold")
    heart(*s["hold"], 72, 0.09)
    clunk(when(7, "neutral") + 0.12, 1.3)
    click(when(7, "neutral") + 0.12, 0.08)
    motor(s["neutral"][0] + 0.25, s["scream"][0], 120, 170, 0.03)
    motor(s["scream"][0], s["scream"][1], 180, 330, 0.05)
    motor(s["gears"][0], s["gears"][1], 300, 330, 0.022)
    clunk(when(7, "connected") - 0.05, 1.0)
    beep(when(7, "connected"), (660, 990, 1320), 0.35, 0.026)
    a = s["hazards"][0]
    road(a, s["halt"][1] - 0.3, 0.02)
    motor(a, s["halt"][1], 210, 230, 0.014)
    k = a + 0.02
    while k < s["halt"][1]:  # flasher relay
        click(k, 0.05)
        click(k + 0.21, 0.03)
        k += 1 / 2.6
    screech(s["halt"][0] + 0.25, 0.8, 0.03)
    slap(s["halt"][1] - 0.38, 0.5)
    click(when(8, "engine off") + 0.25, 0.12)
    motor(s["off"][0], when(8, "engine off") + 0.3, 200, 200, 0.018)
    motor(when(8, "engine off") + 0.3, when(8, "engine off") + 0.75, 190, 34, 0.022)
    hum("feeds")
    motor(s["feeds"][0], s["feeds"][1], 58, 58, 0.018)
    beep(when(8, "steering") - 0.1, (660, 990), 0.25, 0.026)
    beep(when(8, "your brakes"), (880, 1320), 0.25, 0.026)
    road(s["dont"][0], s["hundred"][1], 0.024)
    swish(s["dont"][0] + 0.1, 0.4, 250, 1500, 0.04)
    a = when(9, "one second")
    motor(a - 0.05, a + 1.02, 170, 140, 0.045)
    for k in range(11):
        beep(a + 0.1 * k, (900 + 40 * k,), 0.03, 0.017)
    bed(s["stopped"][0], s["tow"][1], 60, 500, 0.016, 0.4, 0.3, 0.1)
    k = s["stopped"][0] + 0.02
    while k < s["tow"][1]:
        click(k, 0.02)
        k += 0.385
    for k, f in enumerate(((697, 1209), (770, 1336), (852, 1477))):
        beep(s["tow"][0] + 0.03 + 0.12 * k, f, 0.09, 0.02)
    slap(s["stack"][0] + 0.75, 0.8)
    for k in (0, 0.18):
        click(when(10, "hooked") + k, 0.12)
    beep(when(10, "hooked") + 0.2, (660, 990, 1320), 0.3, 0.026)
    slap(when(10, "loose") + 0.4, 0.6)
    clunk(when(10, "sticky") + 0.2, 0.8)
    a = when(10, "recalls")
    for k in range(22):
        sine(a + 0.055 * k, 300 + 22 * k, 420 + 26 * k, 0.05, 0.02, 0.5 * (-1) ** k)
    hit(when(10, "nearly"), 0.7)
    low(when(10, "million"), 1.0, 0.09)


if __name__ == "__main__":
    master(events, 5.0, 0.4)
