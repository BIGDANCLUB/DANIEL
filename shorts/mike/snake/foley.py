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


def events():
    s = SHOTS
    rattle(0, s["sprawl"][0], 0.036)
    for k in range(5):
        swish(0.05 + 0.2 * k, 0.16, 500, 2600, 0.05)
    strike(s["again"][0] + 0.3, 1.1)
    steps(s["sprawl"][0] + 0.05, 3, 0.18)
    hit(s["sprawl"][0] + 1.02, 1.05)
    # Pump: puffs of suction, one drop.
    a, b = s["pump"][0], when(2, "it got")
    for k in range(int((b - a) / 0.45)):
        swish(a + 0.2 + 0.45 * k, 0.3, 400, 2400, 0.045)
    sine(a + 0.1, 170, 520, 1.6, 0.03, -0.3, 0.05)
    pop(when(2, "less") + 0.52, 980, 0.07, 0.3)
    low(when(2, "less") + 0.6, 1.2, 0.07)
    t = axis(s["mozzie"][1] - s["mozzie"][0])
    put(s["mozzie"][0], (signal.sawtooth(2 * np.pi * np.cumsum(560 + 40 * osc(t, 2.2)) / R)) * env(t, 0.1, 0.1) * (0.7 + 0.3 * osc(t, 3)), 0.014, 0.1)
    # Trail.
    bed(s["trail"][0], s["glasses"][1], 160, 900, 0.012, 0.35, 0.5)
    steps(s["trail"][0] + 0.1, 3, 0.55)
    rattle(s["trail"][0] + 0.9, s["fangs"][0] + 0.9, 0.03, 0.35)
    strike(when(4, "two") + 0.22, 1.25)
    swish(s["mouth"][0] + 0.1, 0.4, 500, 2600, 0.05)
    creak(s["belt"][0] + 0.35, 0.8)
    metal(s["whiskey"][0] + 0.15, 0.35)
    for k in range(3):
        sine(s["whiskey"][0] + 0.75 + 0.25 * k, 260, 170, 0.12, 0.05)
    rattle(s["grab"][0], s["rebite"][0] + 0.7, 0.035, 0.3)
    strike(s["rebite"][0] + 0.3, 1.2)
    sine(s["swell"][0] + 0.05, 130, 260, 0.75, 0.06)
    steps(s["bolt"][0], 5, 0.25)
    # Mike.
    bed(s["hero"][0], s["nope"][1], 160, 900, 0.011, 0.35, 0.5)
    rattle(s["hero"][0], s["hero"][1], 0.026, 0.3)
    strike(when(6, "strikes"), 0.8)
    rattle(s["away"][0], s["away"][1], 0.02, 0.3)
    steps(s["away"][0] + 0.2, 4, 0.55)
    strike(when(7, "bite") - 0.02, 0.9)
    swish(when(8, "comes") + 0.1, 0.7, 600, 3000, 0.045)
    for k in range(6):
        sine(when(8, "swelling") + 0.22 * k, 120 + 14 * k, 150 + 18 * k, 0.16, 0.05)
    dial911(9)
    t = axis(s["clean"][1] - s["clean"][0])
    put(s["clean"][0], noise(t, 900, 6500) * env(t, 0.1, 0.2) * (0.7 + 0.3 * osc(t, 9)), 0.03, 0.2)
    for k in range(3):
        swish(when(9, "marks") + 0.1 + 0.3 * k, 0.2, 2200, 7000, 0.028, 0.2)
    for k in ("belt", "ice", "whiskey"):
        hit(when(10, k), 0.4)
        cue(when(10, k) + 0.06, False)
    for i, f in enumerate((523.25, 783.99, 1046.5)):
        beep(when(10, "antivenom") + 0.09 * i, (f, 2 * f), 0.3, 0.028)
    low(when(11, "about"), 1.5, 0.12)
    for k in range(4):
        beep(s["early"][0] + 0.2 + 0.55 * k, (1046,), 0.07, 0.018, 0.4)
    bed(s["wait"][0], s["help"][1], 160, 900, 0.011, 0.35, 0.5)
    t = axis(s["help"][1] - s["help"][0])
    put(s["help"][0], np.sin(2 * np.pi * np.cumsum(760 + 260 * osc(t, 1.4)) / R) * env(t, 0.5, 0.3), 0.017, 0.4)


if __name__ == "__main__":
    master(events)
