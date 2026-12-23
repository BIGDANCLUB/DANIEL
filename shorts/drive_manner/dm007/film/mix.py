"""A continuous highway bed, original Foley and sample-aligned dialogue."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

R = 24000
P = Path(".work")
timeline = json.loads(Path("shots.json").read_text())
shots = {c["name"]: c for c in timeline}
lines = json.loads(Path("timing.json").read_text())
duration = timeline[-1]["end"]
voices = np.load(P / "voices.npz")
ambience = np.zeros((round(duration * R), 2))
speech = np.zeros_like(ambience)
for line in lines:
    key = line["n"]
    x = voices[key]
    energy = np.mean(x.reshape(-1, 240) ** 2, axis=1)
    active = energy[energy > np.percentile(energy, 93) * 0.027]
    target = {
        "1": 0.124,
        "2": 0.11,
        "7": 0.111,
        "8": 0.135,
        "9": 0.129,
        "10": 0.134,
        "11": 0.122,
        "12b": 0.123,
        "14": 0.127,
        "17": 0.124,
        "20": 0.127,
        "23": 0.108,
        "24": 0.101,
        "25": 0.108,
    }.get(key, 0.116)
    together = line["group"] == "12"
    gain = (0.089 if together else target) / np.sqrt(active.mean())
    pan = {"12a": -0.28, "12d": 0.28}.get(key, 0)
    a = round(line["start"] * R)
    speech[a : a + len(x)] += x[:, None] * gain * [1 - pan, 1 + pan]
rng = np.random.default_rng(7007)
t = np.arange(len(ambience)) / R
tau = 2 * np.pi


def air(rate):
    count = int(rate * duration) + 3
    return np.interp(t * rate, np.arange(count), rng.normal(size=count))


def gate(a, b, fade=0.06):
    return np.clip((t - a + fade) / (2 * fade), 0, 1) - np.clip(
        (t - b + fade) / (2 * fade), 0, 1
    )


def at(key):
    return shots[key]["start"]


interior = [
    "minase",
    "front",
    "grip",
    "watch",
    "window",
    "notice",
    "plead",
    "sedanMirror",
    "mob1",
    "mob2",
    "mob3",
    "temper",
    "leftMirror",
    "blink1",
    "blink2",
    "blink3",
    "rage",
    "approach",
    "mirror",
    "squint",
    "cab",
    "panic",
    "worried",
    "warning",
    "frantic",
    "miss",
    "shock",
    "despair",
    "relief",
    "passShop",
    "later",
    "regret",
    "tears",
]
inside = sum(gate(at(k), shots[k]["end"]) for k in interior)
running = 1 - gate(at("amber"), at("go"), 0.89)
phase = (
    tau
    * np.cumsum(55 + 42 * running + 1.15 * np.sin(4.4 * t) + 1.6 * np.sin(1.65 * t))
    / R
)
rumble = np.sin(phase) + 0.43 * np.sin(2 * phase) + 0.18 * np.sin(3 * phase)
road = (0.009 * air(210) + 0.0057 * air(930) + 0.0037 * air(3200)) * (
    0.62 + 0.42 * running
)
for channel in range(2):
    ambience[:, channel] = (road + 0.0051 * air(500) + 0.0028 * air(4700)) * (
        1 - 0.56 * inside
    ) + 0.0037 * rumble
# The end of a 15 fps frame need not line up with a 10 ms analysis block.
blocks = np.pad(speech, ((0, -len(speech) % 240), (0, 0)))
power = np.sqrt(np.mean(blocks.reshape(-1, 240, 2) ** 2, axis=(1, 2)))
active = np.convolve(np.minimum(1, power / 0.028), np.hanning(39) / 19, mode="same")
lift = 1.04 + 1.13 * (1 - np.minimum(1, 1.58 * active))
ambience *= np.interp(t * 100, np.arange(len(lift)), lift)[:, None]
events = []
fx = np.zeros_like(ambience)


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
    elif kind == "horn":
        y = (
            sine(323)
            + 0.67 * sine(401)
            + 0.45 * sine(646)
            + 0.41 * sine(802)
            + 0.26 * sine(969)
            + 0.15 * sine(1604)
        )
        y *= np.minimum(1, 160 * t) * np.minimum(1, 22 * (d - t))
    elif kind == "pass":
        shift = tau * (144 * p - 29 * p * p / d)
        y = (
            0.55 * low + 0.13 * noise + 0.41 * np.sin(shift) + 0.16 * np.sin(2 * shift)
        ) * np.sin(np.pi * t / d) ** 2
    elif kind == "rev":
        phase = tau * (57 * p + 22 * p * p + 1.3 * np.sin(2 * p))
        y = (
            np.sin(phase)
            + 0.52 * np.sin(phase * 2)
            + 0.24 * np.sin(phase * 3)
            + 0.26 * low
        ) * np.sin(np.pi * t / d) ** 0.65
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
    elif kind == "whoosh":
        y = (low + 0.11 * noise) * np.sin(np.pi * t / d) ** 3
    else:
        raise KeyError(kind)
    env = np.minimum(1, t * 1000) * np.minimum(1, (d - t) * 26)
    fx[a : a + len(t)] += (level * env * y)[:, None] * [1 - pan, 1 + pan]


def cue(key, pos, kind, level, length=None, pan=0, pitch=1):
    shot = shots[key]
    duration = shot["end"] - shot["start"]
    sound(
        shot["start"] + pos * duration,
        length or duration * (1 - pos),
        kind,
        level,
        pan,
        pitch,
    )


# Tyres, joints, indicator relay, brakes. No music or external sound clips.
sound(0.01, 2.22, "engine", 0.012)
sound(0.56, 1.4, "pass", 0.019, 0.36)
cue("fly", 0, "rev", 0.015, 1.48)
cue("window", 0, "pass", 0.035, 1.04, 0.36)
cue("brakes", 0.04, "brake", 0.024, 1.11, pitch=0.53)
for key, pts in {
    "amber": [0.04, 0.48],
    "plead": [0.11, 0.55, 0.88],
    "temper": [0.14, 0.47, 0.81],
    "leftMirror": [0.20, 0.82],
    "rage": [0.25, 0.79],
    "squint": [0.32, 0.84],
    "panic": [0.28, 0.79],
    "frantic": [0.15],
}.items():
    for i, x in enumerate(pts):
        cue(key, x, "relay", 0.031, 0.088, pan=-0.16, pitch=1.22 if i % 2 else 0.91)
cue("roll", 0, "roll", 0.012)
cue("wheelStop", 0.02, "brake", 0.048, 0.71, pitch=0.79)
cue("stop", 0.25, "pass", 0.038, 1.08, 0.39)
cue("delay", 0.18, "engine", 0.017, 1.27, pitch=0.83)
cue("approach", 0, "brake", 0.049, 1.07, pitch=0.91)
cue("flashA", 0.01, "air", 0.044, 0.35)
cue("cab", 0.02, "brake", 0.048, 0.69, pitch=0.64)
# One short warning to the braking car ahead, only in B's forward shot.
cue("cab", 0.29, "horn", 0.063, 0.138, 0.045)
cue("lineStop", 0.03, "air", 0.038, 0.68, -0.32)
for i, id in enumerate("BCDEFG"):
    cue(
        "flash" + id,
        0.02,
        "whoosh",
        0.017,
        0.25,
        0.22 * (-1) ** i,
        pitch=0.75 + 0.06 * i,
    )
cue("hazards", 0.19, "brake", 0.027, 0.47, pitch=0.75)
cue("go", 0.04, "rev", 0.026, 1.78)
cue("miss", 0.52, "pass", 0.022, 1.28, -0.21)
cue("leave", 0.28, "tread", 0.023, 0.24, pitch=0.63)
cue("leave", 0.49, "tread", 0.018, 0.22, pitch=0.73)
cue("fork", 0.18, "pass", 0.038, 1.29, 0.34)
cue("ramp", 0.16, "roll", 0.017, 1.12)
cue("distance", 0.16, "pass", 0.017, 1.14, -0.24)
cue("mintExit", 0.08, "roll", 0.016, 0.93)
cue("shop", 0.08, "pass", 0.021, 1.18, -0.28)
cue("later", 0.04, "relay", 0.032, 0.19, pitch=1.61)
cue("alone", 0.11, "engine", 0.012, 1.28)
cue("opening", 0.04, "pass", 0.019, 0.87, 0.2)


def rms_db(x):
    return round(float(10 * np.log10(np.mean(x * x))), 3)


summary = {
    "speech": rms_db(speech),
    "environment": rms_db(ambience),
    "effects": rms_db(fx),
    "events": sorted(events),
}
print(summary["speech"], summary["environment"], summary["effects"], len(events))
x = ambience + fx + speech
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
    normalizer + ":" + params + ":offset=" + a["target_offset"] + ":linear=true"
    # Safety limiter: keep true peak under -1 dBTP even when a take has a sharp transient.
    + ",alimiter=limit=0.7:attack=1:release=50:level=false:latency=1",
    ["-c:a", "pcm_s24le", str(P / "mix.wav")],
)
print(b)
# Compensate for the small residual reported by the second loudnorm pass.
summary["gainDb"] = round(-14 - float(b["output_i"]), 2)
(P / "sound.json").write_text(json.dumps(summary, indent=2) + "\n")
