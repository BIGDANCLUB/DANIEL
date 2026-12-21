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
    gain = {"20b": 0.099, "20c": 0.128, "6": 0.137}.get(line["n"], 0.116)
    x = x * gain / np.sqrt(np.mean(blocks[blocks > 0.00014]))
    if line["n"] == "9b":
        # Soft glass roll-off. Symmetric FIR keeps lips and consonants aligned.
        n = np.arange(-48, 49)
        kernel = np.sinc(2 * 2600 / R * n) * np.hanning(len(n))
        x = 0.78 * np.convolve(x, kernel / kernel.sum(), "same") + 0.06 * x
    if line["n"] == "22b":
        x *= np.linspace(1, 0.35, len(x)) ** 1.3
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
for (
    name
) in "mirror uneasy wheel impatient family flinch check lock pane recoil me call report park rec nod watch asleep loop".split():
    a, b = (shots[name][key] for key in ["start", "end"])
    inside += np.clip((t - a + 0.05) * 10, 0, 1) - np.clip((t - b + 0.05) * 10, 0, 1)
moving = np.clip((shots["gap"]["end"] - t) * 0.81, 0, 1)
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
    elif kind == "window":
        # Geared motor ramps up, then slows against the rubber stop.
        climb = np.sin(np.pi * t / d)
        phase = tau * (166 * p - 8 * np.cos(np.pi * t / d))
        y = (
            0.39 * low + 0.07 * noise + 0.51 * np.sin(phase) + 0.27 * np.sin(phase * 3)
        ) * climb**0.55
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


sound(0.01, shots["brake"]["end"], "engine", 0.010)
for i in range(5):
    sound(
        shots["signal"]["start"] + 0.36 * i,
        0.092,
        "relay",
        0.043,
        -0.18,
        1.26 if i % 2 else 0.96,
    )
cue("lower", 0.03, "window", 0.02, 0.73, 0.13)
cue("shut", 0.08, "window", 0.026, 0.56, 0.13, 0.88)
cue("shut", 0.86, "relay", 0.037, 0.105, 0.13, 0.48)
cue("bow", 0.23, "air", 0.016, 0.48, 0.14, 0.68)
for name in ["mirror", "rear", "pass", "beside", "merge", "loop"]:
    cue(name, 0, "roll", 0.019)
for i in range(3):
    cue("wheel", 0.11 + i * 0.36, "relay", 0.034, 0.085, pan=0.2, pitch=0.51)
cue("pass", 0.29, "whoosh", 0.025, 1.6, 0.42)
cue("brake", 0.56, "brake", 0.068, 1.79, 0, 0.89)
cue("flinch", 0.04, "air", 0.022, 0.44)
cue("exit", 0.01, "relay", 0.072, 0.17)
cue("round", 0.01, "tread", 0.067, 0.15, pitch=0.63)
for n in ["stride", "walk"]:
    for x in [0.04, 0.57]:
        cue(n, x, "tread", 0.04, 0.19, pitch=0.82)
for x, p in [(0.27, 0.81), (0.45, 1.26)]:
    cue("lock", x, "relay", 0.103, 0.12, pitch=p)
cue("rec", 0.26, "whoosh", 0.024, 1.15, -0.25)
cue("patrol", 0, "roll", 0.015, 1.05)
for name in ["watch", "fold", "wide"]:
    cue(name, 0.04, "bird", 0.011, 0.2, 0.25, 0.89)
    cue(name, 0.3, "bird", 0.008, 0.16, 0.23, 1.04)
for name in ["rearRecord", "frontRecord"]:
    cue(name, 0.01, "relay", 0.028, 0.12)
    cue(name, 0.05, "roll", 0.012)
cue("frontRecord", 0.81, "brake", 0.028, 0.88)
cue("sigh", 0.24, "air", 0.029, 0.56, pitch=0.64)
cue("wide", 0.12, "air", 0.021, 0.63, pitch=0.77)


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
    normalizer + ":" + params + ":offset=" + a["target_offset"] + ":linear=true"
    # Safety limiter: keep true peak under -1 dBTP even when a take has a sharp transient.
    + ",alimiter=limit=0.7:attack=1:release=50:level=false:latency=1",
    ["-c:a", "pcm_s24le", str(P / "mix.wav")],
)
print(b)
# Compensate for the small residual reported by the second loudnorm pass.
summary["gainDb"] = round(-14 - float(b["output_i"]), 2)
(P / "sound.json").write_text(json.dumps(summary, indent=2) + "\n")
