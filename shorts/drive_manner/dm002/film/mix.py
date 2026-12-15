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
    gain = {"1": 0.104, "23": 0.095, "8": 0.123}.get(line["n"], 0.116)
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
for (
    name
) in "delay early scheme golf pass shock smirk glass mirror grip middle choose jolt moving side".split():
    a, b = (shots[name][key] for key in ["start", "end"])
    inside += np.clip((t - a + 0.05) * 10, 0, 1) - np.clip((t - b + 0.05) * 10, 0, 1)
road = air(540) * 0.008 + air(240) * 0.0095 + air(3200) * 0.0032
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
    elif kind == "air":
        y = (
            (0.092 * bright + 0.24 * noise + 0.22 * low)
            * np.minimum(1, 14 * t)
            * decay(1.9)
        )
    elif kind == "siren":
        phase = tau * (775 * p - 48 * np.sin(7.1 * p))
        y = (np.sin(phase) + 0.14 * np.sin(2 * phase)) * np.sin(np.pi * t / d) ** 0.7
    elif kind == "ring":
        y = (
            (sine(400) + 0.39 * sine(416))
            * (0.8 + 0.2 * sine(16))
            * np.minimum(1, t * 40)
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
    elif kind == "door":
        y = (
            np.sin(tau * (113 * p - 123 * p * p)) + 0.49 * sine(188) + 0.42 * low
        ) * decay(21)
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


for name in (
    "jam",
    "loop",
    "cross",
    "replay",
    "pass",
    "run",
    "stop",
    "arrive",
    "moving",
    "result",
):
    cue(name, 0, "roll", 0.032 if name in ("pass", "run", "replay") else 0.044)
for name in ("jam", "cross", "pass", "stop", "loop"):
    cue(name, 0, "engine", 0.029 if name != "pass" else 0.017, pitch=0.78)
for name in ("early", "middle", "late"):
    cue(name, 0.1, "click", 0.068, 0.102)
    cue(name, 0.69, "click", 0.056, 0.093, pitch=0.91)
cue("golf", 0.16, "metal", 0.021, 0.32, pan=0.18, pitch=1.82)
cue("cross", 0.2, "relay", 0.061, 0.105)
cue("run", 0.45, "tread", 0.049, 0.17)
cue("glass", 0, "roll", 0.031)
cue("tight", 0, "roll", 0.043)
turn = shots["right"]
start = turn["start"] + 0.27 * (turn["end"] - turn["start"])
for j, at in enumerate(np.arange(start, shots["hold"]["end"] - 0.21, 0.36)):
    sound(at, 0.106, "relay", 0.076, pan=0.16, pitch=1 if j % 2 == 0 else 0.83)
for name in ("queue", "next", "hold"):
    cue(name, 0, "roll", 0.049, pan=0.18)
cue("grip", 0.36, "whoosh", 0.024, 0.37)
cue("give", 0.47, "whoosh", 0.022, 0.42, pitch=1.6)
cue("paper", 0.03, "whoosh", 0.023, 0.32)
cue("hit", 0.347, "metal", 0.15, 0.42)
cue("hit", 0.374, "door", 0.143, 0.28)
cue("hit", 0.47, "air", 0.08, 1.19)
cue("jolt", 0.03, "tread", 0.082, 0.18)

for t0 in np.arange(shots["stop"]["start"], shots["call"]["start"], 0.36):
    sound(t0, 0.123, "relay", 0.069 if t0 < shots["signal"]["start"] else 0.034)
cue("stop", 0.41, "door", 0.073, 0.25)
cue("stop", 0.84, "step", 0.071, 0.25)
cue("signal", 0.02, "air", 0.047)
cue("signal", 0.28, "whoosh", 0.052)
cue("call", 0.11, "ring", 0.049, 0.91)
cue("arrive", 0.01, "siren", 0.072)
cue("walk", 0.12, "step", 0.056, 0.2)
cue("walk", 0.62, "step", 0.049, 0.21)

cue("witness", 0.02, "door", 0.056, 0.35, pitch=0.82)
cue("moving", 0.57, "tread", 0.057, 0.147)
cue("side", 0.1, "roll", 0.034)
for i in range(2):
    cue("result", 0.32 * i, "metal", 0.065, 0.4, pitch=0.83 - 0.13 * i)
    cue("result", 0.32 * i, "door", 0.15, 0.37, pitch=1.17 - 0.15 * i)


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
