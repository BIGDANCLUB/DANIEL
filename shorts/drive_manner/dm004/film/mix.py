"""Original location ambience and synthesized Foley. Input voices keep their 24 kHz time base."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

P = Path(".work")
R = 24000
shots = {a["name"]: a for a in json.loads(Path("shots.json").read_text())}
duration = shots["loop"]["end"]
lines = json.loads(Path("timing.json").read_text())
voices = np.load(P / "voices.npz")
ambience = np.zeros((round(R * duration), 2))
speech = np.zeros(len(ambience))
for i, line in enumerate(lines):
    x = voices[f"arr_{i}"]
    # Match active speech levels, retain the quieter mutter and loud outburst.
    blocks = np.mean(x.reshape(-1, 240) ** 2, axis=1)
    gain = {
        1: 0.108,
        4: 0.128,
        6: 0.112,
        9: 0.136,
        14: 0.111,
        15: 0.109,
        "13a": 0.098,
        "13b": 0.109,
        "13c": 0.117,
        20: 0.109,
        22: 0.111,
    }.get(line["n"], 0.116)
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
inside = np.zeros_like(t)
for name in [
    "check",
    "surprise",
    "grin",
    "smirk",
    "shock",
    "recheck",
    "pass",
    "shoulder",
]:
    a, b = (shots[name][key] for key in ["start", "end"])
    inside += np.clip((t - a + 0.05) * 10, 0, 1) - np.clip((t - b + 0.05) * 10, 0, 1)
moving = np.clip((shots["impact"]["end"] - t) * 0.81, 0, 1)
road = (air(540) * 0.0065 + air(185) * 0.008 + air(3200) * 0.0028) * (
    0.64 + 0.41 * moving
)
road += 0.0025 * np.sin(2 * np.pi * (84 * t + 0.15 * np.sin(10 * t)))
for ch in range(2):
    ambience[:, ch] = (
        (road + 0.003 * air(900) + 0.002 * air(4700))
        * (1 - 0.45 * inside)
        * (1 + 0.1 * np.sin(2 * t))
    )
# Let the world come forward in pauses. Smooth the speech envelope
# so the room tone never follows individual syllables.
power = np.sqrt(
    np.mean(np.pad(speech, (0, (-len(speech)) % 240)).reshape(-1, 240) ** 2, axis=1)
)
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
        phase = tau * (58 * p - 2.2 * p * p + 0.26 * np.sin(5 * p))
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
    elif kind == "air":
        y = (
            (0.092 * bright + 0.24 * noise + 0.22 * low)
            * np.minimum(1, 14 * t)
            * decay(1.9)
        )
    elif kind == "brake":
        speed = np.clip(1 - p / d, 0, 1)
        phase = tau * (1040 * p - 212 * p * p + 2 * np.sin(11 * p))
        y = (
            np.sin(np.pi * t / d) ** 1.1
            * (
                (0.26 * np.sin(phase) + 0.087 * np.sin(phase * 2.02))
                * (0.6 + 0.4 * sine(8))
                + 0.5 * low
                + 0.12 * noise
            )
            * speed**0.37
        )
    elif kind == "bird":
        phase = tau * (2530 * p + 110 * np.sin(p * 22) / 11)
        y = (np.sin(phase) + 0.09 * np.sin(2.08 * phase)) * np.sin(np.pi * t / d) ** 2
    elif kind == "impact":
        # One attack with low body noise, sheet-metal flex and decaying panel resonance.
        y = (0.78 * low + 0.17 * bright + sine(109) + 0.64 * sine(193)) * decay(14)
        y += (0.39 * low + 0.35 * sine(186) + 0.28 * sine(371)) * decay(6.2)
        y += sum(
            g * sine(f) * decay(k)
            for f, g, k in [
                (488, 0.35, 4.8),
                (809, 0.21, 5.4),
                (1476, 0.19, 4.9),
                (2588, 0.085, 14),
                (319, 0.125, 2.55),
            ]
        )
    elif kind == "ring":
        y = (
            (sine(400) + 0.39 * sine(416))
            * (0.8 + 0.2 * sine(16))
            * np.minimum(1, t * 40)
        )
    elif kind == "whoosh":
        y = (low + 0.11 * noise) * np.sin(np.pi * t / d) ** 3
    else:
        raise KeyError(kind)
    env = np.minimum(1, t * 1000) * np.minimum(1, (d - t) * 26)
    fx[a : a + len(t)] += (level * env * y)[:, None] * [1 - pan, 1 + pan]


def cue(key, pos, kind, level, length=None, pan=0, pitch=1):
    shot = shots[key]
    duration = (shot["sceneEnd"] if key == "pass" else shot["end"]) - shot["start"]
    sound(
        shot["start"] + pos * duration,
        length or duration * (1 - pos),
        kind,
        level,
        pan,
        pitch,
    )


for name in ["above", "zip", "close", "slow", "warn", "park", "merge", "pass", "loop"]:
    cue(name, 0, "roll", 0.026)
    cue(name, 0, "engine", 0.014, pitch=0.94)
for name, count in [("check", 12), ("warn", 6), ("recheck", 4)]:
    for j in range(count):
        sound(
            shots[name]["start"] + 0.36 * j,
            0.16,
            "relay",
            0.063 if j % 2 == 0 else 0.046,
            pan=0.16 if name != "warn" else 0,
            pitch=1.14 - 0.27 * (j % 2),
        )
cue("close", 0.01, "engine", 0.028, pitch=1.36)
cue("slow", 0.1, "brake", 0.027, 0.6, pitch=0.76)
cue("stop", 0.18, "brake", 0.041, 1.03, pitch=0.8)
hit = next(
    c["start"] for c in json.loads(Path("captions.json").read_text()) if c["n"] == 8
)
sound(hit, 0.72, "impact", 0.185, pitch=0.83)
cue("shock", 0, "air", 0.03, 0.35)
cue("park", 0.72, "brake", 0.035, 0.54, pitch=0.85)
cue("triangle", 0.16, "bird", 0.013, 0.23, pan=-0.24)
cue("triangle", 0.42, "bird", 0.011, 0.15, pan=-0.22, pitch=0.86)
cue("safe", 0.32, "whoosh", 0.021, 1.24, pan=0.32)
cue("exit", 0.055, "tread", 0.059, 0.23, pitch=0.68)
cue("exit", 0.45, "tread", 0.038, 0.21, pitch=0.54)
cue("exit", 0.64, "tread", 0.042, 0.23, pitch=0.6)
cue("question", 0.38, "relay", 0.015, 0.11, pitch=2.28)
sound(shots["call"]["start"] - 0.09, 0.2, "ring", 0.029)
cue("loss", 0.12, "air", 0.043, 0.53)
cue("pass", 0, "whoosh", 0.034, 1.43, pan=-0.45)
cue("cop", 0.1, "bird", 0.012, 0.17, pan=0.4)
cue("drop", 0.14, "whoosh", 0.031, 0.33)
cue("regret", 0.48, "air", 0.031, 0.6)
cue("loop", 0.27, "tread", 0.036, 0.16)


def rms_db(x):
    return round(float(10 * np.log10(np.mean(x * x))), 3)


summary = {
    "speech": rms_db(speech),
    "environment": rms_db(ambience),
    "effects": rms_db(fx),
    "events": sorted(events),
}
print(summary["speech"], summary["environment"], summary["effects"], len(events))
x = ambience + fx + speech[:, None]
x = 0.89 * np.tanh(x / 0.89)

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
# Compensate for the small residual reported by the second loudnorm pass.
summary["gainDb"] = round(-14 - float(b["output_i"]), 2)
(P / "sound.json").write_text(json.dumps(summary, indent=2) + "\n")
