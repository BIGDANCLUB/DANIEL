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
    gain = 0.109 if line["who"] == "kowamote" else 0.116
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
    "shop",
    "grin",
    "sight",
    "hum",
    "approach",
    "shock",
    "again",
    "quiet",
    "bow",
    "glance",
    "mirror",
    "monitor",
    "sweat",
    "despair",
    "watch",
    "resolve",
    "startle",
    "recheck",
    "same",
    "relief",
    "tears",
    "look",
]:
    a, b = (shots[name][key] for key in ["start", "end"])
    inside += np.clip((t - a + 0.05) * 10, 0, 1) - np.clip((t - b + 0.05) * 10, 0, 1)
moving = np.clip((shots["noses"]["end"] - t) * 0.81, 0, 1)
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


def clip(at, kind, level):
    with wave.open("../../oneway3d/out/" + kind + ".wav") as wav:
        assert wav.getparams()[:3] == (1, 2, 48000)
        raw = np.frombuffer(wav.readframes(wav.getnframes()), "<i2").astype(float)
    a = round(R * at)
    samples = (raw[::2] + raw[1::2]) / 65536
    fx[a : a + len(samples)] += level * samples[:, None]
    events.append([round(at, 4), kind])


for name in ["avenue", "turn", "approach", "reverse", "wall", "depart", "legal"]:
    cue(name, 0, "roll", 0.022)
    cue(name, 0, "engine", 0.012, pitch=0.88)
for i in range(17):
    sound(
        0.03 + 0.36 * i,
        0.15,
        "relay",
        0.044 if i % 2 == 0 else 0.032,
        pan=-0.18,
        pitch=1.14 - 0.27 * (i % 2),
    )
cue("noses", 0.13, "brake", 0.053, 0.73, pitch=0.78)
clip(shots["noses"]["start"] + 0.17, "horn", 0.26)
cue("window", 0.01, "roll", 0.018, 0.85, pitch=1.21)
cue("shock", 0.02, "air", 0.037, 0.42)
cue("arrow", 0.1, "bird", 0.01, 0.23, pan=0.25)
cue("mirror", 0, "relay", 0.045, 0.14)
cue("engage", 0.3, "relay", 0.065, 0.14)
cue("intrude", 0, "roll", 0.034)
cue("flash", 0, "brake", 0.06, 1.41, pitch=0.82)
cue("startle", 0.12, "air", 0.042, 0.4)
cue("disengage", 0.33, "relay", 0.055, 0.14)
cue("recover", 0, "engine", 0.019)
cue("recover", 0, "roll", 0.032)
cue("release", 0, "engine", 0.021)
for name in ["flow", "last"]:
    cue(name, 0.01, "whoosh", 0.046, 1.03, pan=0.33)
    cue(name, 0.31, "roll", 0.035, 1.13, pan=-0.3)
cue("flow", 0.52, "whoosh", 0.049, 0.97, pan=-0.25)
cue("bike", 0.19, "whoosh", 0.026, 1.12, pan=0.3, pitch=1.57)
cue("staff", 0.1, "bird", 0.013, 0.25, pan=-0.21)
cue("staff", 0.37, "bird", 0.011, 0.22, pan=-0.24, pitch=0.88)
cue("lamp", 0.33, "relay", 0.051, 0.15)
cue("loop", 0.1, "roll", 0.012)
for a in np.concatenate(
    [
        np.arange(shots["monitor"]["start"], shots["flow"]["start"] - 0.18, 0.89),
        np.arange(
            shots["engage"]["start"] + 0.12, shots["disengage"]["start"] - 0.04, 0.89
        ),
        np.arange(shots["guide"]["start"] - 0.26, shots["lamp"]["start"] - 0.08, 0.89),
    ]
):
    name = next(key for key, s in shots.items() if s["start"] <= a < s["end"])
    clip(
        a,
        "reverse",
        (0.058 if name in ("monitor", "startle", "recheck") else 0.021),
    )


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
    normalizer
    + ":"
    + params
    + ":offset="
    + a["target_offset"]
    + ":linear=true"
    # Safety limiter: keep true peak under -1 dBTP even when a take has a sharp transient.
    + ",alimiter=limit=0.7:attack=1:release=50:level=false:latency=1",
    ["-c:a", "pcm_s24le", str(P / "mix.wav")],
)
print(b)
# Compensate for the small residual reported by the second loudnorm pass.
summary["gainDb"] = round(-14 - float(b["output_i"]), 2)
(P / "sound.json").write_text(json.dumps(summary, indent=2) + "\n")
