"""Original brushed percussion, bass and mallets over draft 1 voices and Foley."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

P = Path(".work")
P.mkdir(exist_ok=True)
R = 24000
with wave.open("../audio/mix.wav") as w:
    assert w.getframerate() == R and w.getnchannels() == 1 and w.getnframes() == R * 50
    original = np.frombuffer(w.readframes(R * 50), dtype="<i2") / 32768.0
music = np.zeros((len(original), 2))
rng = np.random.default_rng(451)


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


# Two-bar calls and answers, clipped just before the reveal.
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
for bar in range(23):
    start = 2 * bar
    root, *chord = chords[bar % 8]
    for i in (0, 1):
        at = start + i
        if at >= 45 or at in (14, 30, 41):
            continue
        play(at, 0.55, root if i == 0 else root + 7, 0.052, 0, "bass")
        for n in chord:
            play(at + 0.31, 0.29, n, 0.012, -0.26)
        play(at + 0.5, 0.135, 0, 0.005, 0.15, "brush")
        play(at + 0.82, 0.097, 0, 0.0025, 0.35, "brush")
    if bar % 2 == 1 and start not in (14, 30, 42):
        for dt, key in zip(
            (0.04, 0.34, 0.82, 1.03, 1.58),
            [chord[2] + 12, chord[1] + 12, chord[0] + 12, chord[2] + 12, chord[1] + 12],
        ):
            play(start + dt, 0.38, key, 0.016, 0.21)
for at, n in [
    (15.1, 72),
    (15.43, 76),
    (15.59, 79),
    (16.05, 83),
    (32.52, 60),
    (33, 64),
    (33.3, 67),
    (35, 71),
    (45, 84),
    (45.3, 88),
    (47.28, 53),
    (48.54, 47),
    (48.83, 43),
    (49.14, 36),
]:
    play(at, 0.69, n, 0.038, 0.11)
for offset in (0.053, 0.108):
    d = int(R * offset)
    music[d:] += 0.088 * music[:-d, ::-1]
for dt in (13.01, 13.723, 32.89, 32.934):
    play(dt, 0.185, 40, 0.062, 0.13, "door")
x = original[:, None] + music
x[-1920:] *= np.linspace(1, 0, 1920)[:, None]
with wave.open(str(P / "stereo.wav"), "wb") as w:
    w.setparams((2, 2, R, 0, "NONE", ""))
    w.writeframes((np.clip(x, -0.998, 0.998) * 32767).astype("<i2").tobytes())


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


fx = "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json"
a = normalize(fx, ["-f", "null", "-"])
params = ":".join(
    "measured_" + k + "=" + a["input_" + k] for k in ("i", "lra", "tp", "thresh")
)
b = normalize(
    fx + ":" + params + ":offset=" + a["target_offset"] + ":linear=true",
    ["-c:a", "pcm_s24le", str(P / "mix.wav")],
)
print(b)
