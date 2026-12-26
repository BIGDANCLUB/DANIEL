"""Rattle, wind and small hard sounds for SNK-004."""

from script import *
from sfx import *


def rattle(a, b, level=0.03, pan=0.2):
    """Dry buzz of a tail: noise gated at 62 Hz."""
    t = axis(b - a)
    gate = np.maximum(0, osc(t, 62 + 3 * osc(t, 2.1))) ** 1.5
    put(a, noise(t, 2300, 9000) * gate * env(t, 0.05, 0.08) * (0.75 + 0.25 * osc(t, 1.7)), level, pan)


def strike(at, level=1.0):
    """Hiss, snap, thud."""
    t = axis(0.2)
    put(at - 0.14, noise(t, 1800, 9500) * (t / t[-1]) ** 2 * env(t, 0.01, 0.02), 0.13 * level)
    slap(at, 1.5 * level)
    hit(at, 0.7 * level)


def pop(at, f=620, level=0.05, pan=0):
    sine(at, f, f * 1.7, 0.1, level, pan)


def heart(a, b, bpm, level=0.11):
    """Lub-dub under the scans."""
    k = 60 / bpm
    x = a + 0.03
    while x < b - 0.1:
        sine(x, 78, 46, 0.13, level)
        sine(x + min(0.2, 0.3 * k), 66, 40, 0.11, 0.7 * level)
        x += k


def goo(a, b, level=0.03):
    """Wet bubbling."""
    rng = np.random.default_rng(int(a * 100))
    x = a
    while x < b - 0.08:
        f = rng.uniform(240, 620)
        sine(x, f, f * 1.7, 0.06, level, rng.uniform(-0.4, 0.4))
        x += rng.uniform(0.05, 0.13)


def scan_hum(n):
    a, b = SHOTS[n]
    t = axis(b - a)
    put(a, (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 221 * t)) * env(t, 0.05, 0.1), 0.014)
    beep(a + 0.02, (1320, 1980), 0.09, 0.016)


def events():
    s = SHOTS
    rattle(0, s["sprawl"][0], 0.036)
    for k in range(5):
        swish(0.05 + 0.2 * k, 0.16, 500, 2600, 0.05)
    steps(s["dash"][0] + 0.02, 5, 0.19)
    swish(s["dash"][0], 0.4, 400, 2600, 0.07)
    steps(s["sprawl"][0] + 0.05, 3, 0.18)
    hit(s["sprawl"][0] + 1.02, 1.05)
    strike(s["needle"][0] + 0.24, 1.25)
    goo(s["needle"][0] + 0.35, s["needle"][1], 0.045)
    for n, r in (("inside", 96), ("choke", 110), ("spread", 175), ("slow", 58)):
        scan_hum(n)
        heart(*s[n], r, 0.13 if n == "spread" else 0.1)
    # Pump: puffs of suction, one drop.
    a, b = s["pump"][0], when(2, "got")
    for k in range(int((b - a) / 0.45)):
        swish(a + 0.2 + 0.45 * k, 0.3, 400, 2400, 0.045)
    sine(a + 0.1, 170, 520, 1.2, 0.03, -0.3, 0.05)
    pop(when(2, "less") + 0.52, 980, 0.07, 0.3)
    low(when(2, "less") + 0.6, 1.2, 0.07)
    t = axis(s["mozzie"][1] - s["mozzie"][0])
    put(s["mozzie"][0], (signal.sawtooth(2 * np.pi * np.cumsum(560 + 40 * osc(t, 2.2)) / R)) * env(t, 0.1, 0.1) * (0.7 + 0.3 * osc(t, 3)), 0.014, 0.1)
    metal(when(3, "medical") - 0.05, 0.3)
    # Trail.
    bed(s["trail"][0], s["glasses"][1], 160, 900, 0.012, 0.35, 0.5)
    steps(s["trail"][0] + 0.1, 3, 0.55)
    rattle(s["trail"][0] + 0.9, s["fangs"][0] + 0.9, 0.03, 0.35)
    strike(when(4, "two") + 0.22, 1.25)
    swish(s["mouth"][0] + 0.1, 0.4, 500, 2600, 0.05)
    creak(s["belt"][0] + 0.35, 0.8)
    low(when(5, "get"), 1.0, 0.12)
    steps(s["bolt"][0], 5, 0.2)
    # Mike.
    bed(s["hero"][0], s["still"][1], 160, 900, 0.011, 0.35, 0.5)
    rattle(s["hero"][0], s["hero"][1], 0.026, 0.3)
    strike(when(6, "strikes"), 0.8)
    rattle(s["away"][0], s["away"][1], 0.02, 0.3)
    steps(s["away"][0] + 0.2, 4, 0.55)
    beep(s["away"][0] + 0.25, (520, 780), 0.2, 0.024)
    strike(when(7, "bite") - 0.02, 0.9)
    for k, g in (("rings", 1), ("watches", 0.6)):
        swish(when(8, k), 0.35, 600, 3000, 0.045)
        metal(when(8, k) + 0.3, 0.3 * g)
    swish(when(8, "emily's") + 0.1, 0.6, 600, 3000, 0.045)
    for k in range(6):
        sine(when(8, "swelling") + 0.18 * k, 120 + 14 * k, 150 + 18 * k, 0.16, 0.05)
    dial911(9)
    bed(s["clean"][0], s["nope"][1], 160, 900, 0.011, 0.35, 0.5)
    t = axis(s["clean"][1] - s["clean"][0])
    put(s["clean"][0], noise(t, 900, 6500) * env(t, 0.1, 0.2) * (0.7 + 0.3 * osc(t, 9)), 0.03, 0.2)
    pop(when(10, "cover") + 0.05, 420, 0.06)
    for at in (when(10, "mark") + 0.1, when(10, "edge"), when(10, "write"), when(10, "write") + 0.25):
        swish(at, 0.2, 2200, 7000, 0.028, 0.2)
    for k in ("belt", "ice", "whiskey"):
        hit(when(11, k), 0.4)
        cue(when(11, k) + 0.06, False)
    for i, f in enumerate((523.25, 783.99, 1046.5)):
        beep(when(11, "antivenom") + 0.09 * i, (f, 2 * f), 0.3, 0.028)
    goo(s["grabs"][0], when(11, "shuts"), 0.022)
    for k in range(5):
        slap(when(11, "poison") + 0.09 * k, 0.35)
    sine(when(11, "shuts"), 420, 90, 0.7, 0.07)
    # The clock runs, then it hits.
    a, b = when(12, "it can") - 0.1, when(12, "hit")
    for k in range(int((b - a) / 0.07)):
        put(a + 0.07 * k, noise(axis(0.02), 2500, 8000) * env(axis(0.02), 0.001, 0.008), 0.05, 0.1 * (-1) ** k)
    low(when(12, "hit"), 1.2, 0.16)
    t = axis(s["wheel"][1] - s["wheel"][0])
    put(s["wheel"][0], signal.sawtooth(2 * np.pi * np.cumsum(62 + 14 * t / t[-1]) / R) * env(t, 0.08, 0.1), 0.02)
    bed(*s["wheel"], 90, 700, 0.03, 0.05, 0.1)
    screech(when(12, "out") + 0.1, 0.55)
    t = axis(s["early"][0] - s["help"][0] + 0.4)
    put(s["help"][0], np.sin(2 * np.pi * np.cumsum(760 + 260 * osc(t, 1.4)) / R) * env(t, 0.06, 0.3), 0.022, 0.4)
    for k in range(4):
        beep(s["early"][0] + 0.2 + 0.55 * k, (1046,), 0.07, 0.018, 0.4)


if __name__ == "__main__":
    master(events)
