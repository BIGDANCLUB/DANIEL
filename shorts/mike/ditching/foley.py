"""Water, cabin and engine sounds for DIT-005."""

from script import *
from sfx import *


def hiss(at, d=0.42, level=0.16):
    """Gas cartridge."""
    t = axis(d)
    put(at, noise(t, 1500, 11000) * np.exp(-t * 6) * env(t, 0.004, 0.1), level)
    hit(at, 0.35)
    sine(at + 0.04, 120, 210, 0.3, 0.05)


def under(a, b, level=0.03):
    """Muffled water with slow bubbles."""
    bed(a, b, 40, 320, level * 1.6, 0.9, 0.4, 0.12)
    rng = np.random.default_rng(int(a * 100))
    x = a + 0.05
    while x < b - 0.15:
        f = rng.uniform(260, 620)
        sine(x, f, f * 1.7, 0.09, level * 0.7, rng.uniform(-0.6, 0.6))
        x += rng.uniform(0.07, 0.24)


def pour(a, b, level=0.07):
    t = axis(b - a)
    put(a, noise(t, 90, 2400) * env(t, 0.08, 0.25) * (0.8 + 0.2 * osc(t, 3.1)), level)
    put(a, noise(t, 2400, 8000) * env(t, 0.2, 0.25), level * 0.35)


def drone(a, b, level=0.02):
    """Cabin air and engines."""
    t = axis(b - a)
    put(a, (noise(t, 60, 420) + 0.5 * osc(t, 88)) * env(t, 0.15, 0.15), level)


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
    # Cold open: dive, crash, wave, gas, tumble, ceiling, silence.
    rush(0, 0.27, 0.11)
    screech(0, 0.3, 0.07)
    hit(0.25, 1.7)
    low(0.25, 1.1, 0.22)
    pour(0.25, s["burst"][0] + 0.1, 0.11)
    pour(s["burst"][0], s["swept"][0] + 0.12, 0.08)
    steps(s["burst"][0] + 0.03, 4, 0.2)
    hiss(1.0, 0.45, 0.2)
    hit(1.01, 0.9)
    a = s["swept"][0]
    hit(a + 0.02, 1.1)
    swish(a, 0.7, 120, 1400, 0.1, -0.3)
    swish(a + 0.2, 0.5, 200, 2200, 0.07, 0.4)
    under(a, s["limp"][1], 0.045)
    swish(s["bang"][0], 0.18, 200, 1500, 0.07)
    hit(2.32, 1.5)
    metal(2.33, 0.6)
    for k in range(3):
        slap(2.46 + 0.13 * k, 0.6)
    swish(s["limp"][0], 0.55, 90, 900, 0.07)
    for k in (0.2, 0.5):  # the lights give out
        buzz(s["limp"][0] + k, 0.07)
    low(s["limp"][0] + 0.45, 1.1, 0.18)
    swish(s["notin"][0] - 0.03, 0.28, 400, 3200, 0.08)
    pour(when(2, "the water"), when(2, "ceiling"), 0.035)
    for n, r in (("under", 150), ("air", 110), ("hips", 80), ("cold", 92)):
        scan_hum(n)
        heart(*s[n], r, 0.1)
    under(*s["under"], 0.02)
    for k in range(4):
        beep(when(2, "way") + 0.16 * k, (660 + 110 * k, 1320 + 220 * k), 0.1, 0.02)
    sine(s["notin"][0] + 0.1, 180, 420, 0.25, 0.05)
    hit(when(2, "ceiling") - 0.1, 0.6)
    under(*s["puffer"], 0.022)
    for k in range(3):
        sine(when(3, "puffer") + 0.18 * k, 340 + 90 * k, 620 + 90 * k, 0.12, 0.045)
    drone(s["sleep"][0], s["sleep"][1], 0.024)
    for k in range(2):  # a small snore
        t = axis(0.5)
        put(s["sleep"][0] + 0.25 + 0.95 * k, noise(t, 90, 600) * np.maximum(0, osc(t, 31)) * np.sin(np.pi * t / t[-1]), 0.035, 0.2)
    a, b = s["engines"]
    t = axis(1.5)
    put(a, np.sin(2 * np.pi * np.cumsum(1150 * np.exp(-t * 1.7)) / R) * env(t, 0.02, 0.4), 0.035)
    hit(a + 0.08, 0.7)
    rush(s["sea"][0], s["sea"][1], 0.06)
    drone(s["tab"][0], s["bag"][1], 0.02)
    for k in range(4):
        beep(s["tab"][0] + 0.1 + 0.85 * k, (740, 988), 0.13, 0.016)
    hiss(when(5, "blows") + 0.02, 0.5, 0.17)
    swish(s["bag"][0] + 0.2, 0.4, 300, 1500, 0.05)
    hit(s["bag"][0] + 0.75, 0.45)
    at = s["impact"][0] + 0.06
    hit(at, 1.7)
    low(at, 1.8, 0.22)
    pour(at, s["flood"][1] + 0.1, 0.1)
    under(s["ceiling"][0], s["air"][1], 0.036)
    for k in (0.6, 0.85, 1.05):
        slap(s["ceiling"][0] + k, 0.5)
    for k in range(9):
        sine(s["air"][0] + 0.05 + 0.09 * k, 420 - 22 * k, 700 - 30 * k, 0.09, 0.04 - 0.003 * k, 0.1 * (-1) ** k)
    low(when(5, "air"), 1.2, 0.17)
    under(s["glasses"][0], s["glasses"][1], 0.012)
    drone(s["hero"][0], s["hero"][1], 0.026)
    for k in range(3):
        beep(s["hero"][0] + 0.15 + 0.85 * k, (740, 988), 0.13, 0.014)
    drone(s["count"][0], s["brace"][1], 0.018)
    steps(s["count"][0] + 0.15, 4, 0.48)
    for k in range(3):
        beep(s["count"][0] + 0.35 + 0.55 * k, (784 + 110 * k,), 0.08, 0.022)
        slap(s["dark"][0] + 0.25 + 0.55 * k, 0.2)
    for k in range(6):
        beep(when(7, "front") - 0.25 + 0.085 * (k + 1), (700 + 70 * k,), 0.06, 0.022)
    for k in range(4):
        beep(when(7, "behind") - 0.05 + 0.085 * (k + 1), (700 + 70 * k,), 0.06, 0.022)
    hit(when(8, "hit"), 0.8)
    beep(when(8, "bone"), (880, 1320), 0.16, 0.03)
    swish(s["vest"][0] + 0.45, 0.25, 700, 3200, 0.05)
    metal(when(8, "belt") + 0.12, 0.5)
    swish(s["belt"][0] + 0.45, 0.25, 900, 3500, 0.05)
    creak(s["brace"][0] + 0.2, 0.8)
    a, b = when(9, "one hundred"), when(9, "died")
    for k in range(14):
        sine(a + (b - a) * k / 14, 520 - 22 * k, 480 - 22 * k, 0.05, 0.028)
    low(b, 1.4, 0.14)
    for k in range(9):
        sine(when(9, "inflated") - 0.28 + 0.1 * k, 300, 560, 0.07, 0.03)
    metal(when(10, "belt") + 0.03, 0.6)
    pour(s["unbelt"][0], s["seats"][1], 0.02)
    for k in range(3):
        t = axis(0.3)
        put(s["seats"][0] + 0.15 + 0.48 * k, noise(t, 200, 2600) * np.exp(-t * 9), 0.06, (-1) ** k * 0.2)
    bed(s["sill"][0], s["sill"][1], 120, 1500, 0.02, 0.35, 0.5)
    steps(s["sill"][0] + 0.1, 2, 0.5)
    hiss(when(10, "tab") + 0.03, 0.6, 0.18)
    bed(s["swim"][0], s["swim"][1], 120, 1500, 0.03, 0.35, 0.4)
    for k in range(3):
        swish(s["swim"][0] + 0.15 + 0.5 * k, 0.35, 400, 2400, 0.045, 0.2 * (-1) ** k)
    for k in range(10):
        a, b = when(11, "cold"), when(11, "minutes") + 0.2
        beep(a + (b - a) * (k + 0.5) / 10, (1500 - 60 * k, 3000 - 120 * k), 0.05, 0.016)
    low(when(11, "minutes") + 0.1, 0.9, 0.12)
    bed(s["raft"][0], s["boats"][1], 120, 1500, 0.02, 0.35, 0.5)
    hit(s["raft"][0] + 0.25, 0.35)
    t = axis(1.1)
    put(when(11, "group") - 0.1, (osc(t, 233) + osc(t, 294) + 0.4 * osc(t, 466)) * env(t, 0.06, 0.3), 0.018, 0.3)


if __name__ == "__main__":
    master(events, 5.0, 0.36)
