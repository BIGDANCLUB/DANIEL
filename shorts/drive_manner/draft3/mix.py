"""Stereo score and synthesized Foley. Input voices keep their 24 kHz time base."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

P = Path(".work")
R = 24000
shots = json.loads(Path("shots.json").read_text())
duration = json.loads(Path("cuts.json").read_text())[-1]
lines = json.loads(Path("timing.json").read_text())
voices = np.load(P / "voices.npz")
music = np.zeros((round(R * duration), 2))
speech = np.zeros(len(music))
for i, line in enumerate(lines):
    x = voices[f"arr_{i}"]
    # Match active speech levels, retain the quieter mutter and loud outburst.
    blocks = np.mean(x.reshape(-1, 240) ** 2, axis=1)
    gain = {1: 0.093, 17: 0.142, 15: 0.1, 23: 0.098}.get(line["n"], 0.116)
    x = x * gain / np.sqrt(np.mean(blocks[blocks > 0.00014]))
    a = round(line["start"] * R)
    speech[a : a + len(x)] = x
rng = np.random.default_rng(3101)


def play(at, seconds, key, vol, pan, kind="key"):
    a = round(R * at)
    t = np.arange(min(round(seconds * R), len(music) - a)) / R
    ph = 2 * np.pi * t * 440 * 2 ** ((key - 69) / 12)
    if kind == "key":
        sound = (
            np.sin(ph)
            + 0.26 * np.sin(3.996 * ph) * np.exp(-16 * t)
            + 0.1 * np.sin(7.042 * ph) * np.exp(-36 * t)
        )
    elif kind == "bass":
        sound = (
            np.sin(ph)
            + 0.48 * np.sin(ph * 2) * np.exp(-6 * t)
            + 0.16 * np.sin(ph * 3) * np.exp(-10 * t)
        )
    elif kind == "brush":
        sound = np.diff(rng.normal(size=len(t) + 1))
    elif kind == "door":
        sound = (
            np.sin(ph - 220 * t * t)
            + 0.75 * np.sin(1.32 * ph)
            + 0.3 * rng.normal(size=len(t))
        )
    env = (
        np.minimum(1, t * 370)
        * np.exp(-4 * t / seconds)
        * np.clip((seconds - t) * 70, 0, 1)
    )
    music[a : a + len(t)] += vol * (env * sound)[:, None] * np.array([1 - pan, 1 + pan])


# Two-bar calls and answers.
chords = [
    (38, 57, 60, 65),
    (43, 59, 62, 65),
    (36, 55, 59, 64),
    (45, 55, 61, 64),
    (38, 57, 60, 65),
    (43, 59, 62, 67),
    (40, 59, 62, 67),
    (45, 55, 60, 64),
]
for bar in range(28):
    root, *chord = chords[bar % 8]
    for half in [0, 1]:
        at = bar * 2 + half
        play(at, 0.93, root + half * 7, 0.039, 0, "bass")
        for key in chord:
            play(at + 0.28, 0.45, key, 0.012, -0.23)
            play(at + 0.79, 0.22, key, 0.006, 0.26)
        play(at + 0.5, 0.165, 0, 0.005, 0.13, "brush")
        play(at + 0.84, 0.10, 0, 0.003, -0.29, "brush")
    if bar % 2:
        for dt, key in zip([0.03, 0.31, 0.82, 1.04, 1.58], [2, 1, 0, 2, 1]):
            play(bar * 2 + dt, 0.41, chord[key] + 12, 0.014, 0.28)
# Staggered echoes keep the little combo going between hits.
for delay in (0.052, 0.113):
    i = round(R * delay)
    music[i:] += 0.11 * music[:-i, ::-1]
fx = np.zeros_like(music)
tau = 2 * np.pi


def sound(at, d, kind, level=0.08, pan=0, pitch=1):
    a = round(at * R)
    t = np.arange(min(round(d * R), len(music) - a)) / R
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
    elif kind == "bell":
        y = (
            sum(
                sine(f) * decay(k)
                for f, k in [(1620, 5), (2127, 6), (3171, 8), (3927, 10)]
            )
            * 0.48
        )
    elif kind == "coin":
        y = (sine(2850) + 0.7 * sine(4370) + 0.46 * sine(5924)) * decay(
            15
        ) + bright * decay(80) * 0.42
        y += np.where(t > 0.058, (sine(3460) + 0.48 * sine(4852)) * decay(7) * 1.25, 0)
    elif kind == "metal":
        y = (0.85 * low + 0.4 * bright + sine(146) + 0.43 * sine(249)) * decay(20)
        y += sum(
            0.37 * sine(f) * decay(k)
            for f, k in [(526, 13), (989, 9), (1806, 8), (3334, 17)]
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


cue("arrival", 1.51, "engine", 0.075)
cue("driver", 3.49, "engine", 0.012, pitch=0.79)
cue("overhead", 1.48, "engine", 0.037)
for key in ["mintExit", "vanExit", "board"]:
    a = shots[key]
    sound(a + 0.03, 0.12, "click", 0.066)
    sound(a + 0.085, 0.24, "door", 0.076)
    sound(a + 0.32, 0.32, "whoosh", 0.023)
for key, delay in [("mintExit", 1.30), ("vanExit", 1.83), ("board", 0.865)]:
    cue(key, 0.36, "door", 0.12, dt=delay)
    cue(key, 0.11, "click", 0.063, dt=delay + 0.023)
for key in ["enter", "outDoor", "rush"]:
    for i in range(4):
        cue(key, 0.18, "step", 0.048, -0.15 + 0.1 * i, 1 + i * 0.027, dt=0.21 * i)
    cue(key, 0.93, "bell", 0.067, -0.22, dt=0.13)
    cue(key, 0.87, "bell", 0.047, 0.22, 1.23, dt=0.276)
for key in [
    "firstSign",
    "paint",
    "rules",
    "outside",
    "oneBay",
    "watch",
    "meter",
    "board",
    "park",
    "line",
]:
    cue(key, 0.245, "whoosh", 0.032, dt=-0.105)
for key in ["case", "lucky", "smile"]:
    for j, k in enumerate([79, 83, 86]):
        play(shots[key] + j * 0.113, 0.55, k, 0.035, 0.18)
cue("leave", 0.16, "click", 0.055, dt=0.018)
cue("turn", 1.56, "engine", 0.04, pitch=0.67)
for i in range(5):
    cue("watch", 0.16, "step", 0.057, pitch=1 + i % 2 * 0.16, dt=0.29 * i)
for i, dt in enumerate([0.04, 0.39, 0.7, 0.98, 1.22, 1.42, 1.59, 1.74, 1.87, 1.99]):
    cue("watch", 0.107, "click", 0.074, 0.24, 1 + i % 2 * 0.28, dt=dt)
cue("frozen", 1.27, "gong", 0.063, dt=0.62)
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
cue("shock", 1.13, "gong", 0.098, pitch=1.17)
for i in range(2):
    cue("meter", 0.61, "coin", 0.133, -0.2 + i * 0.4, 1 + 0.08 * i, dt=0.065 + 0.74 * i)
    cue("meter", 0.16, "door", 0.044, dt=0.162 + 0.74 * i)
cue("slump", 0.14, "click", 0.051, dt=0.94)
cue("slump", 0.37, "bell", 0.025, dt=1.1)
cue("release", 0.29, "metal", 0.092, -0.25, 0.74, dt=0.17)
cue("release", 0.29, "metal", 0.094, 0.25, 0.81, dt=0.31)
cue("park", 1.09, "engine", 0.061, pitch=1.29)
cue("park", 0.45, "whoosh", 0.053, dt=0.32)
cue("sold", 0.93, "gong", 0.067, pitch=0.84)
cue("serve", 0.42, "dish", 0.071, dt=0.855)
cue("serve", 0.27, "dish", 0.028, pitch=1.21, dt=0.91)
for i, dt in enumerate([0.8, 1.14, 1.58]):
    at = shots["tears"] + dt
    for k in [48, 55, 64, 72]:
        play(at, 0.85, k - 2 * i, 0.048, 0.12)
    sound(at, 0.46, "metal", 0.069, 0, 0.65)
    sound(at, 0.43, "door", 0.105)
cue("line", 0.60, "engine", 0.05)
x = music + fx + speech[:, None]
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


normalizer = "loudnorm=I=-14:TP=-1.9:LRA=11:print_format=json"
a = normalize(normalizer, ["-f", "null", "-"])
params = ":".join(
    "measured_" + k + "=" + a["input_" + k] for k in ("i", "lra", "tp", "thresh")
)
b = normalize(
    normalizer + ":" + params + ":offset=" + a["target_offset"] + ":linear=true",
    ["-c:a", "pcm_s24le", str(P / "mix.wav")],
)
print(b)

# A short movement test reuses the opening score without any dialogue.
fx.fill(0)
sound(0.05, 0.26, "step", 0.046)
sound(0.88, 0.31, "whoosh", 0.041)
sound(1.238, 0.36, "door", 0.135)
sound(1.28, 0.14, "click", 0.08)
z = (music + fx)[: round(23 * R / 15)] * 1.65
z[-900:] *= np.linspace(1, 0, 900)[:, None]
with wave.open(str(P / "boarding.wav"), "wb") as w:
    w.setparams((2, 2, R, 0, "NONE", ""))
    w.writeframes((z * 32767).astype("<i2").tobytes())
