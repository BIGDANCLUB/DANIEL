"""Original location ambience and synthesized Foley. Input voices keep their 24 kHz time base."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

P = Path(".work")
R = 24000
shots = json.loads(Path("shots_b.json").read_text())
duration = json.loads(Path("cuts_b.json").read_text())[-1]
lines = json.loads(Path("timing.json").read_text())
voices = np.load(P / "voices.npz")
ambience = np.zeros((round(R * duration), 2))
speech = np.zeros(len(ambience))
for i, line in enumerate(lines):
    x = voices[f"arr_{i}"]
    # Match active speech levels, retain the quieter mutter and loud outburst.
    blocks = np.mean(x.reshape(-1, 240) ** 2, axis=1)
    gain = {1: 0.093, 17: 0.142, 15: 0.1, 23: 0.098}.get(line["n"], 0.116)
    x = x * gain / np.sqrt(np.mean(blocks[blocks > 0.00014]))
    a = round(line["start"] * R)
    speech[a : a + len(x)] = x
rng = np.random.default_rng(3101)


# Independent, band-limited air and traffic beds. Crossfade across the doorway.
def air(rate):
    n = len(ambience)
    a = np.interp(
        np.arange(n) * (rate / R),
        np.arange(int(n * rate / R) + 2),
        rng.normal(size=int(n * rate / R) + 2),
    )
    return a - a.mean()


t = np.arange(len(ambience)) / R
cafe = np.interp(
    t,
    [0, 19.12, 19.43, 31.41, 31.88, 49.51, 49.9, 58.13, 58.32],
    [0, 0, 1, 1, 0, 0, 1, 1, 0],
)
cabin = np.interp(
    t,
    [0, 1.48, 1.6, 4.85, 5.02, 33.13, 33.33, 43.30, 43.48],
    [0, 0, 1, 1, 0, 0, 1, 1, 0],
)
road = air(540) * 0.006 + air(220) * 0.011 + air(3200) * 0.0015
room = air(890) * 0.005 + air(2800) * 0.0022 + air(260) * 0.004
for ch in range(2):
    ambience[:, ch] = (
        (1 - cafe) * road * (1 - cabin * 0.48) + cafe * room + 0.0021 * air(1150)
    ) * (1 + 0.1 * np.sin(t * 2))
# Let the world come forward in pauses. Smooth the speech envelope
# so the room tone never follows individual syllables.
power = np.sqrt(np.mean(speech.reshape(-1, 240) ** 2, axis=1))
active = np.convolve(np.minimum(1, power / 0.021), np.hanning(39) / 19, mode="same")
lift = 1.24 + 1.9 * (1 - np.minimum(1, 1.55 * active))
ambience *= np.interp(t * 100, np.arange(len(lift)), lift)[:, None]
events = []
fx = np.zeros_like(ambience)
tau = 2 * np.pi


def sound(at, d, kind, level=0.08, pan=0, pitch=1):
    events.append([round(at, 4), kind])
    a = round(at * R)
    t = np.arange(min(round(d * R), len(ambience) - a)) / R
    p = t * pitch
    noise = rng.normal(size=len(t))
    low = np.convolve(noise, np.ones(40) / 6.325, "same")
    bright = np.diff(noise, prepend=0)

    def sine(f):
        return np.sin(tau * f * p)

    def decay(k):
        return np.exp(-k * t)

    if kind == "engine":
        phase = tau * (58 * p + 7 * p * p + 1.5 * np.sin(3 * p))
        y = (
            np.sin(phase)
            + 0.46 * np.sin(2.04 * phase)
            + 0.28 * np.sin(4 * phase)
            + 0.19 * low
        ) * np.minimum(1, 6 * t)
    elif kind == "roll":
        # Rolling tread, with a mid-frequency motor harmonic for small speakers.
        speed = np.sin(np.pi * t / d)
        y = speed**1.3 * (
            0.56 * low
            + 0.08 * noise
            + 0.45 * np.sin(tau * (264 * p - 9 * np.cos(np.pi * t / d)))
        )
    elif kind == "tread":
        # Two contact patches over the same paving seam, with a rubber tail.
        y = (low * 0.64 + noise * 0.16 + sine(383) * 0.67) * decay(43)
        y += (0.32 * sine(672) + 0.15 * low) * decay(18)
    elif kind == "relay":
        y = (0.7 * sine(554) + 0.45 * sine(831) + 0.54 * bright) * decay(58)
        y += 0.28 * low * decay(31)
    elif kind == "bell":
        y = (
            sum(
                sine(f) * decay(k)
                for f, k in [(1620, 5), (2127, 6), (3171, 8), (3927, 10)]
            )
            * 0.48
        )
    elif kind == "coin":
        y = (
            0.65 * sine(1793)
            + 0.89 * sine(2850)
            + 0.54 * sine(4370)
            + 0.46 * sine(5924)
        ) * decay(15) + bright * decay(80) * 0.42
        y += np.where(
            t > 0.058,
            (0.51 * sine(2240) + 0.91 * sine(3460) + 0.42 * sine(4852))
            * decay(7)
            * 1.25,
            0,
        )
    elif kind == "metal":
        y = (0.85 * low + 0.4 * bright + sine(146) + 0.52 * sine(349)) * decay(20)
        y += sum(
            0.37 * sine(f) * decay(k)
            for f, k in [(526, 10), (819, 10), (1164, 12), (2964, 29)]
        )
    elif kind == "step":
        y = (sine(144) + 0.57 * low + 0.11 * bright) * decay(30)
    elif kind == "click":
        y = (sine(1251) + 0.64 * bright + 0.42 * sine(2620)) * decay(93)
    elif kind == "whoosh":
        y = (low + 0.11 * noise) * np.sin(np.pi * t / d) ** 3
    elif kind == "gong":
        y = sum(
            0.48 * np.sin(tau * (f * p - 22 * p * p)) * decay(3)
            for f in [173, 251, 334, 414, 504, 686]
        )
        y += 0.29 * noise * decay(18)
    elif kind == "door":
        y = (
            np.sin(tau * (113 * p - 123 * p * p)) + 0.49 * sine(188) + 0.42 * low
        ) * decay(21)
    elif kind == "dish":
        y = (sine(900) + sine(1954) + 0.63 * sine(2480) + 0.3 * noise) * decay(18)
    else:
        raise KeyError(kind)
    env = np.minimum(1, t * 1000) * np.minimum(1, (d - t) * 26)
    fx[a : a + len(t)] += (level * env * y)[:, None] * [1 - pan, 1 + pan]


def cue(key, *args, dt=0, **kw):
    sound(shots[key] + dt, *args, **kw)


# A cue groups the layers of one action, including both sides of a latch.
cue("arrival", 1.51, "engine", 0.091)
cue("arrival", 0.27, "tread", 0.08, dt=0.34)
cue("overhead", 0.23, "tread", 0.063, dt=0.65)
cue("driver", 3.49, "engine", 0.012, pitch=0.79)
cue("overhead", 1.48, "engine", 0.037)
for key in ["mintExit", "vanExit", "returnVan", "payExit"]:
    a = shots[key]
    sound(a + 0.03, 0.12, "click", 0.066)
    sound(a + 0.085, 0.24, "door", 0.076)
    sound(a + 0.16, 0.25, "whoosh", 0.016)
# His door actually closes on camera only on the way back into the van.
cue("returnVan", 0.36, "door", 0.145, dt=1.10)
cue("returnVan", 0.11, "click", 0.06, dt=1.12)
cue("rant", 0.32, "door", 0.089, dt=0.01)
cue("rant", 0.085, "click", 0.055, dt=0.055)
# Steps start inside, the bell waits until the door is open.
cue("leave", 0.17, "step", 0.045, dt=0.81)
cue("leave", 0.18, "step", 0.049, dt=1.15)
cue("leave", 0.18, "step", 0.059, dt=1.50)
cue("leave", 0.93, "bell", 0.067, -0.22, dt=1.21)
cue("leave", 0.87, "bell", 0.047, 0.22, 1.23, dt=1.356)
for key in ["enter", "rush"]:
    shift = 0.92 if key == "enter" else 0
    for i in range(4):
        cue(
            key,
            0.18,
            "step",
            0.048,
            -0.15 + 0.1 * i,
            1 + i * 0.027,
            dt=shift + 0.21 * i,
        )
    cue(key, 0.93, "bell", 0.067, -0.22, dt=shift + 0.13)
    cue(key, 0.87, "bell", 0.047, 0.22, 1.23, dt=shift + 0.276)
# The steering reversal is silent. Two soft tyre sounds bracket the stop.
length = shots["watch"] - shots["turn"]
cue("turn", length, "engine", 0.077, pitch=0.72)
cue("turn", 0.40 * length, "roll", 0.092, -0.1)
cue("turn", 0.39 * length, "roll", 0.088, 0.09, 0.89, dt=0.61 * length)
# A soft turn signal relay inside the stationary van. No error buzzer.
for i in range(7):
    cue(
        "turn",
        0.17,
        "relay",
        0.070 if i % 2 else 0.086,
        -0.08,
        1 - 0.21 * (i % 2),
        dt=0.27 + i * 0.47,
    )
for dt in [0.71, 2.61]:
    cue("turn", 0.17, "tread", 0.062, dt=dt)
for dt in [0.14, 0.425]:
    cue("watch", 0.105, "step", 0.073, pitch=1.86, dt=dt)
for i, dt in enumerate([0.04, 0.39, 0.7, 0.98, 1.22, 1.42, 1.56]):
    cue("watch", 0.107, "click", 0.074, 0.24, 1 + i % 2 * 0.28, dt=0.45 + dt)
cue("frozen", 1.27, "gong", 0.065, dt=0.62)
for i, key in enumerate(["lock3", "lock4"]):
    pan = -0.33 + i * 0.66
    cue(key, 0.35, "whoosh", 0.061, pan, dt=0.04)
    for dt, v, pitch in [
        (0.14, 0.065, 1.52),
        (0.365, 0.082, 1.31),
        (0.456, 0.162, 0.92),
        (0.536, 0.061, 1.09),
    ]:
        cue(key, 0.43, "metal", v, pan, pitch - 0.09 * i, dt=dt)
for i in range(2):
    cue("meter", 0.61, "coin", 0.139, -0.2 + i * 0.4, 1 + 0.08 * i, dt=0.065 + 0.63 * i)
    cue("meter", 0.16, "door", 0.052, dt=0.162 + 0.63 * i)
for dt in [0.05, 0.34]:
    cue("slump", 0.17, "step", 0.066, -0.17, dt=dt)
cue("slump", 0.14, "click", 0.051, dt=0.94)
cue("slump", 0.37, "bell", 0.025, dt=1.43)
cue("release", 0.29, "metal", 0.092, -0.25, 0.74, dt=0.17)
cue("release", 0.29, "metal", 0.094, 0.25, 0.81, dt=0.31)
cue("park", 1.09, "engine", 0.078, pitch=1.29)
for dt in [0.20, 0.78]:
    cue("park", 0.24, "tread", 0.078, dt=dt)
cue("park", 0.45, "whoosh", 0.053, dt=0.32)
cue("sold", 0.93, "gong", 0.067, pitch=0.84)
cue("serve", 0.42, "dish", 0.071, dt=0.855)
cue("serve", 0.27, "dish", 0.028, pitch=1.21, dt=0.91)
for i, dt in enumerate([1.46, 1.88, 2.30]):
    at = shots["tears"] + dt
    sound(at, 0.43, "metal", 0.066, 0, 0.88 - 0.13 * i)
    sound(at, 0.39, "door", 0.154, pitch=1.22 - 0.15 * i)
cue("line", 0.53, "engine", 0.077)


def rms_db(x):
    return round(float(10 * np.log10(np.mean(x * x))), 3)


summary = {
    "speech": rms_db(speech),
    "environment": rms_db(ambience),
    "effects": rms_db(fx),
    "events": sorted(events),
}
Path(".work/sound.json").write_text(json.dumps(summary, indent=2))
print(summary["speech"], summary["environment"], summary["effects"], len(events))
x = ambience + fx + speech[:, None]
x = 0.89 * np.tanh(x / 0.89)
x[-1200:] *= np.linspace(1, 0, 1200)[:, None]
with wave.open(str(P / "stereo.wav"), "wb") as w:
    w.setparams((2, 2, R, 0, "NONE", ""))
    w.writeframes((x * 32767).astype("<i2").tobytes())


def normalize(effect, output):
    args = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-y",
        "-i",
        str(P / "stereo.wav"),
        "-af",
        effect,
        "-ar",
        "48000",
        *output,
    ]
    log = subprocess.run(args, stderr=subprocess.PIPE, text=True, check=True).stderr
    return json.loads(log[log.rfind("{") :])


normalizer = "loudnorm=I=-14:TP=-2.8:LRA=11:print_format=json"
a = normalize(normalizer, ["-f", "null", "-"])
params = ":".join(
    "measured_" + k + "=" + a["input_" + k] for k in ("i", "lra", "tp", "thresh")
)
b = normalize(
    normalizer + ":" + params + ":offset=" + a["target_offset"] + ":linear=true",
    ["-c:a", "pcm_s24le", str(P / "mix.wav")],
)
print(b)
