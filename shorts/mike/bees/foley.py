"""Wings, water, mower and garden for BEE-008."""

from script import *
from sfx import *

RNG = np.random.default_rng(8)


def wings(a, b, level=0.05, n=9, f=232, lo=0.0, under=False):
    """Many wingbeats near 230 Hz, each drifting on its own."""
    t = axis(b - a)
    x = np.zeros_like(t)
    for k in range(n):
        q = f * (1 + 0.10 * RNG.normal()) * (1 + 0.035 * np.sin(2 * np.pi * RNG.uniform(0.6, 2.4) * t + RNG.uniform(0, 6)))
        ph = 2 * np.pi * np.cumsum(q) / R + RNG.uniform(0, 6)
        y = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)
        x += y * (0.6 + 0.4 * np.sin(2 * np.pi * RNG.uniform(0.5, 3) * t + RNG.uniform(0, 6)))
    x /= n**0.5
    if under:
        x = signal.sosfilt(signal.butter(2, 380, "low", fs=R, output="sos"), x)
    if lo:
        x = x * np.linspace(lo, 1, len(t))
    put(a, x * env(t, 0.04, 0.06), level)


def splash(at, k=1.0):
    t = axis(0.9)
    put(at, noise(t, 260, 6500) * np.exp(-5.2 * t) * env(t, 0.002), 0.17 * k)
    put(at, osc(t, 74) * np.exp(-9 * t), 0.16 * k)
    for j in range(7):
        sine(at + 0.18 + 0.07 * j, 520 + 130 * (j % 3), 900 + 90 * j, 0.05, 0.022 * k, 0.4 * (-1) ** j)


def pool(a, b, level=0.05):
    """Under the surface: rumble and bubbles."""
    bed(a, b, 40, 260, level, 0.6, 0.3, 0.06)
    k = a + 0.05
    while k < b - 0.1:
        f = RNG.uniform(280, 620)
        sine(k, f, f * 1.7, 0.06, 0.028, RNG.uniform(-0.5, 0.5))
        k += RNG.uniform(0.05, 0.13)


def heart(a, b, f0, f1, level=0.1):
    x = a + 0.03
    while x < b - 0.1:
        k = 60 / (f0 + (f1 - f0) * (x - a) / (b - a))
        sine(x, 78, 46, 0.13, level)
        sine(x + min(0.2, 0.3 * k), 66, 40, 0.11, 0.7 * level)
        x += k


def motor(a, b, f0, f1, level=0.05):
    t = axis(b - a)
    f = f0 * (f1 / f0) ** (t / max(0.05, b - a))
    ph = 2 * np.pi * np.cumsum(f) / R
    put(a, (0.6 * signal.sawtooth(ph) + 0.4 * signal.sawtooth(0.5 * ph) + 0.4 * noise(t, 200, 1800)) * env(t, 0.03, 0.06), level)


def runs(a, b, every, level=0.7):
    k = a + 0.04
    while k < b - 0.04:
        slap(k, level)
        k += every


def birds(a, b, level=0.02):
    k = a + 0.2
    while k < b - 0.2:
        f = RNG.uniform(2300, 3400)
        for j in range(3):
            sine(k + 0.09 * j, f, f * 1.25, 0.06, level, RNG.uniform(-0.7, 0.7))
        k += RNG.uniform(0.5, 0.9)


def events():
    s = SHOTS
    # Cold open.
    wings(0, s["dive"][1], 0.10, 14, 240)
    motor(0, s["swarm"][1], 92, 74, 0.05)
    hit(0.03, 1.2)
    metal(0.10, 0.8)
    runs(0, s["swarm"][1], 0.21, 0.9)
    hit(s["flail"][0] + 0.02, 1.1)
    for k in range(5):
        swish(s["flail"][0] + 0.02 + 0.13 * k, 0.16, 300, 2600, 0.07, 0.6 * (-1) ** k)
    swish(s["dive"][0], 0.35, 200, 2000, 0.09)
    splash(s["dive"][0] + 0.33, 1.5)
    hit(s["dive"][0] + 0.33, 1.5)
    splash(s["gulp"][0] + 0.02, 1.2)
    hit(s["gulp"][0] + 0.02, 1.0)
    wings(s["gulp"][0], s["gulp"][1], 0.14, 16, 250)
    a = s["out"][0] + 0.14
    hit(a, 1.7)
    slap(a, 1.4)
    splash(a, 0.6)
    slap(a + 0.2, 0.7)
    low(a + 0.2, 1.1, 0.16)
    wings(s["out"][0], s["out"][1], 0.04, 8, 220)
    # Why water fails.
    pool(s["breath"][0], s["breath"][1])
    heart(*s["breath"], 90, 170, 0.10)
    for k in range(6):
        beep(s["breath"][0] + 0.2 * k, (940,), 0.03, 0.018)
    pool(s["wait"][0], s["wait"][1], 0.04)
    wings(s["wait"][0], s["wait"][1], 0.05, 9, 215, 0, True)
    wings(s["face"][0], s["face"][1], 0.05, 9, 240, 0.4)
    x = when(2, "your face") - 0.35
    for k in range(3):
        beep(x + 0.13 * k, (1250 + 120 * k,), 0.07, 0.03)
    # Duck.
    bed(s["duck"][0], s["duck"][1], 300, 1400, 0.012, 0.8, 0.4, 0.1)
    for k, w in (("rubber duck", 0), ("hat", 0.05)):
        x = when(3, k) + w
        sine(x, 620, 1150, 0.09, 0.07)
        sine(x + 0.10, 1100, 560, 0.13, 0.06)
    for k, f in enumerate((523, 659, 784, 659, 523, 659, 784, 1047)):
        beep(s["duck"][0] + 0.1 + 0.38 * k, (f, f * 2), 0.16, 0.013)
    wings(s["duck"][0], s["duck"][1], 0.012, 5, 250)
    # Saturday.
    birds(s["yard"][0], s["mower"][0] + 0.7)
    a = s["mower"][0]
    motor(s["yard"][0], s["yard"][1], 72, 74, 0.02)
    swish(a + 0.6, 0.24, 400, 2600, 0.06)
    motor(a + 0.84, s["mower"][1], 78, 82, 0.03)
    wings(when(4, "right"), s["mower"][1], 0.05, 7, 225, 0.2)
    wings(s["sting"][0], s["sting"][0] + 0.34, 0.09, 2, 235)
    x = s["sting"][0] + 0.34
    hit(x, 0.8)
    sine(x, 1900, 500, 0.12, 0.09)
    swish(when(5, "scent") - 0.1, 0.8, 200, 1300, 0.04)
    beep(s["banana"][0] + 0.02, (660, 990), 0.14, 0.03)
    for k in range(4):
        sine(when(5, "it tells") + 0.2 * k, 420, 640, 0.09, 0.028)
    wings(s["hive"][0], s["hive"][1], 0.09, 12, 232, 0.2)
    hit(when(5, "sting here") - 0.05, 1.0)
    wings(s["swat"][0], s["thousands"][1], 0.08, 14, 240, 0.4)
    k = s["swat"][0] + 0.05
    while k < s["thousands"][1]:
        swish(k, 0.18, 300, 2400, 0.045, 0.5 * (-1) ** round(k * 5))
        k += 0.21
    a = s["dives"][0]
    wings(a, s["dives"][1], 0.06, 12, 240)
    runs(a, a + 0.38, 0.13, 0.8)
    splash(a + 0.93, 1.1)
    hit(a + 0.93, 0.9)
    pool(s["count"][0], s["count"][1], 0.05)
    heart(*s["count"], 110, 165, 0.10)
    wings(s["count"][0], s["count"][1], 0.03, 8, 215, 0, True)
    for w in ("ten", "twenty", "thirty"):
        beep(when(5, w) - 0.05, (1180, 1770), 0.08, 0.022)
    wings(s["still"][0], s["still"][1], 0.06, 12, 235)
    pool(s["air"][0], s["air"][1], 0.05)
    heart(*s["air"], 165, 185, 0.11)
    wings(s["air"][0], s["air"][1], 0.04, 8, 215, 0.4, True)
    hit(s["glasses"][0] - 0.02, 1.0)
    low(s["glasses"][0], 1.5, 0.14)
    bed(s["glasses"][0], s["glasses"][1], 300, 1500, 0.012, 0.6, 0.4, 0.2)
    wings(s["glasses"][0], s["glasses"][1], 0.012, 4, 225)
    # Mike.
    wings(s["hero"][0], s["hero"][1], 0.05, 11, 226, 0.25)
    hit(when(6, "mike") - 0.1, 0.8)
    a, b = s["go"][0], s["yards"][1]
    wings(a, b, 0.045, 12, 238)
    runs(a, b, 0.23, 0.7)
    hit(a + 0.02, 0.9)
    beep(when(7, "straight"), (660, 990, 1320), 0.25, 0.026)
    swish(when(7, "pull") + 0.1, 0.6, 250, 1800, 0.06)
    beep(when(7, "eyes clear"), (880, 1320), 0.2, 0.024)
    a, b = s["quarter"][0], when(8, "quarter mile") + 0.3
    sine(a, 260, 900, b - a, 0.022)
    wings(*s["quarter"], 0.022, 7, 235)
    beep(when(8, "quarter mile") + 0.25, (520, 390), 0.3, 0.03)
    a = s["inside"][0]
    wings(a, s["inside"][1], 0.05, 12, 238)
    runs(a, a + 1.45, 0.23, 0.7)
    x = a + 1.70
    hit(x, 1.2)
    metal(x, 0.3)
    x = s["shut"][0] + 0.43
    hit(x, 1.4)
    metal(x + 0.02, 0.5)
    wings(s["shut"][0], x, 0.06, 12, 238)
    wings(x, s["better"][1], 0.016, 8, 215, 0, True)
    wings(s["few"][0], s["better"][1], 0.010, 3, 240)
    beep(when(9, "fine"), (660, 990), 0.25, 0.024)
    # The stinger.
    a, b = s["pulse"][0], s["scrape"][0] + 0.2
    k = np.ceil(a * 2.4) / 2.4
    while k < b:
        sine(k + 0.05, 120, 62, 0.12, 0.09)
        put(k + 0.05, noise(axis(0.09), 300, 1200) * np.exp(-30 * axis(0.09)), 0.035)
        k += 1 / 2.4
    wings(a, a + 1.5, 0.03, 2, 235)
    metal(s["tweezers"][0] + 0.45, 0.25)
    metal(s["tweezers"][0] + 0.6, 0.25)
    x = when(10, "scrape") + 0.32
    swish(x, 0.26, 500, 4200, 0.10)
    beep(x + 0.24, (660, 990, 1320), 0.3, 0.03)
    # The other man.
    wings(s["back"][0], s["back"][1], 0.035, 11, 236)
    hit(when(11, "don't run") - 0.05, 0.7)
    dial911(11) if callable(globals().get("dial911")) else None
    a, b = s["throat"]
    hum = axis(b - a)
    put(a, (np.sin(2 * np.pi * 110 * hum) + 0.5 * np.sin(2 * np.pi * 221 * hum)) * env(hum, 0.05, 0.1), 0.013)
    heart(a, b, 110, 170, 0.09)
    for k in range(4):
        t = axis(0.34)
        put(a + 0.15 + 0.58 * k, noise(t, 900 + 250 * k, 2600) * np.sin(np.pi * t / 0.34) ** 2, 0.05)


if __name__ == "__main__":
    master(events, 5.0, 0.4)
