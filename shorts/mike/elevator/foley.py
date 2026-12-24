"""All sound is synthesised here on top of ../bus/sound.py. No samples."""

from script import *
import sound
from sound import *

CRASH = SHOTS["leap"][0] + 0.84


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


def events():
    for n, (bad, _) in __import__("overlay").TAGS.items():
        before = list(SHOTS)[list(SHOTS).index(n) - 1]
        if __import__("overlay").TAGS.get(before) != (bad, _):
            cue(SHOTS[n][0], not bad)
    # Opening.
    hit(0, 0.6)
    rush(0, CRASH, 0.075)
    for k in range(6):
        slap(0.05 + 0.15 * k, 0.9)
    creak(SHOTS["claw"][0], 0.8)
    swish(SHOTS["leap"][0] + 0.36, 0.42)
    hit(CRASH, 1.15)
    for k in range(5):
        hit(CRASH + 0.5 + 0.06 * k, 0.14)
    # Diagram and joke.
    swish(when(2, "ends"), 0.75, 120, 1500, 0.09)
    hit(when(2, "ends") + 0.52, 0.4)
    beep(when(2, "maybe"), (880, 1320), 0.16, 0.04)
    a, b = SHOTS["roo"]
    for k in range(int((b - a) / 0.25)):
        t = axis(0.03)
        put(a + 0.25 * k, noise(t, 2600, 7800) * np.exp(-190 * t), 0.035, -0.3)
    t = axis(0.6)
    leap = when(3, "jump") - 0.12
    put(leap, np.sin(2 * np.pi * np.cumsum(190 + 330 * t + 34 * osc(t, 15)) / R) * env(t, 0.01, 0.25), 0.075)
    hit(leap + 0.72, 0.42)
    # The bang, the cable, the drop.
    t = axis(1.9)
    put(SHOTS["office"][0], (osc(t, 60) + 0.4 * osc(t, 120)) * env(t, 0.3, 0.3), 0.02)
    at = when(4, "bang")
    hit(at, 1.25)
    t = axis(1.1)
    twang = sum(osc(t, f * (1 - 0.12 * t)) * np.exp(-d * t) for f, d in ((311, 4), (787, 6), (1493, 8), (2711, 11)))
    put(at, twang * env(t, 0.001), 0.075, 0.2)
    for k in range(3):
        swish(at + 0.12 + 0.23 * k, 0.24, 500, 5200, 0.055, (-1) ** k * 0.6)
    for k in range(5):
        buzz(SHOTS["flicker"][0] + 0.03 + 0.13 * k)
    rush(SHOTS["drop"][0], SHOTS["bite"][0] + 0.35, 0.085)
    hit(SHOTS["drop"][0], 0.55)
    for k in range(9):
        slap(SHOTS["mash"][0] + 0.06 + 0.2 * k, 0.8)
    swish(when(5, "jumps"), 0.4)
    screech(SHOTS["bite"][0] + 0.26, 1.15)
    hit(SHOTS["bite"][0] + 0.26, 0.8)
    hit(when(5, "slams") + 0.24, 1.1)
    creak(when(5, "hanging"), 0.8)
    creak(SHOTS["pry"][0], 0.75)
    creak(SHOTS["climb"][0] + 0.2, 0.6)
    swish(SHOTS["slip"][0], 0.7, 180, 1500, 0.1)
    t = axis(SHOTS["glasses"][1] - SHOTS["pit"][0])
    put(SHOTS["pit"][0], (noise(t, 45, 160) + 0.4 * osc(t, 52)) * env(t, 0.5, 0.8), 0.04)
    hit(when(5, "shaft") + 0.25, 0.26)
    # Mike: still falling until the jaws bite.
    grip = when(9, "bite") - 0.04
    for a, b, v in (("hero", "calm", 0.05), ("down", "odds", 0.055)):
        rush(SHOTS[a][0], SHOTS[b][1], v)
    for n in ("hero", "down", "cover"):
        t = axis(0.5)
        put(SHOTS[n][0], osc(t, 620) * env(t, 0.02, 0.1) * (0.5 + 0.5 * osc(t, 5)), 0.012, 0.4)
    metal(when(7, "just"), 0.7)
    for i, f in enumerate((523.25, 783.99)):
        beep(when(7, "just") + 0.1 * i, (f, 2 * f), 0.22, 0.03)
    for k, d in enumerate((0.0, 0.28, 0.45, 0.7, 0.95)):
        hit(when(8, "pieces") + 0.55 + d, 0.2 + 0.06 * (k % 3))
    trip = when(9, "trips")
    t = axis(trip - SHOTS["governor"][0])
    q = t / t[-1]
    put(SHOTS["governor"][0], (signal.sawtooth(2 * np.pi * np.cumsum(42 + 120 * q * q) / R) + noise(t, 300, 1500)) * env(t, 0.1, 0.02) * (0.4 + 0.6 * q), 0.035)
    metal(trip, 1.6)
    hit(trip, 0.6)
    rush(trip, grip + 0.3, 0.055)
    hit(grip, 1.0)
    screech(grip, 1.25)
    creak(when(10, "stops") + 0.35, 0.9)
    t = axis(1.5)
    put(when(10, "two") - 0.1, (osc(t, 49) + 0.5 * osc(t, 73.4)) * env(t, 0.02, 0.9) * np.exp(-1.2 * t), 0.13)
    # The calm procedure.
    t = axis(1.0)
    bell = (osc(t, 1318) + 0.6 * osc(t, 2093) + 0.3 * osc(t, 3520)) * (0.55 + 0.45 * np.sign(osc(t, 13)))
    metal(when(11, "alarm"), 0.6)
    put(when(11, "alarm") + 0.05, bell * env(t, 0.004, 0.3), 0.026, -0.3)
    metal(SHOTS["phone"][0] + 0.12, 0.6)
    beep(SHOTS["phone"][0] + 0.6, (440, 480), 0.9, 0.012, -0.3)
    for k in ("nine", "one one", "one"):
        i = index(11, "nine one one") + ("nine", "one", "one one").index(k)
        beep(ROWS[10][i][1], (852, 1477) if k == "nine" else (697, 1209), 0.13, 0.022)
    t = axis(0.95)
    put(when(12, "open") - 0.35, (noise(t, 140, 900) + 0.4 * osc(t, 92)) * env(t, 0.1, 0.3), 0.06)
    hit(when(12, "open") + 0.55, 0.34)
    # Home.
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


sound.events = events
if __name__ == "__main__":
    sound.master(W)
    (W / "mix3.f32").unlink(missing_ok=True)
