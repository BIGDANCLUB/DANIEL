"""Original Foley. No samples except the verified narration."""

import numpy as np
from kid import W, cos, pi
import json
from timeline import D, data, sec
import subprocess, hashlib, wave, re

hz = 48000


def fxtrack():
    n = round(D * hz)
    fx = np.zeros((n, 2), np.float32)
    rng = np.random.default_rng(3003)
    cues = []

    def play(kind, t, d, g, source, pan=0, attack=0.004, fall=4, wobble=0):
        x = np.arange(round(d * hz)) / hz
        if isinstance(source, tuple):
            noise = rng.standard_normal(len(x))

            def smooth(r):
                a = np.cumsum(np.pad(noise, (r // 2, r - r // 2), "wrap"))
                return (a[r:] - a[:-r]) / r

            a = smooth(source[0]) - smooth(source[1])
            a /= a.std()
        else:
            phase = (
                2
                * pi
                * np.cumsum(
                    np.linspace(*source, len(x)) + wobble * np.sin(2 * pi * 11 * x)
                )
                / hz
            )
            a = np.sin(phase) + 0.134 * np.sin(phase * 2)
        env = (
            np.minimum(1, x / attack)
            * np.exp(-fall * x / d)
            * np.minimum(1, (d - x) / 0.014)
        )
        if not fall:
            env *= np.sin(pi * x / d) ** 1.54
        if kind == "snore":
            env *= 0.63 + 0.37 * np.sin(2 * pi * (22 * x - 5 * x * x))
        i = round(t * hz)
        fx[i : i + len(x)] += ((a * env * g)[:, None] * np.sqrt([1 - pan, 1 + pan]))[
            : n - i
        ]
        cues.append([kind, round(t, 3), d, g])

    for key, offset, d in [
        ("dive", 0.03, 0.87),
        ("base", 0, 0.4),
        ("cover", 0.14, 1.34),
        ("socks", 0, 0.43),
        ("drop", 0, 0.68),
        ("dress", 0.39, 1.19),
        ("invite", 0.12, 1.04),
        ("tuck", 0.13, 0.94),
        ("warm", 0.61, 0.63),
        ("loop", 1.01, 0.34),
    ]:
        for j in range(4):
            play(
                "cloth",
                sec(key) + offset + j * d / 6,
                d * 0.54,
                0.019,
                (10 + 5 * j, 85),
                0.24 - j * 0.13,
                0.08,
                0,
            )
    for key, offset in [
        ("base", 0.34),
        ("base", 1.27),
        ("black", 0.12),
        ("dress", 1.56),
    ]:
        for j, freq in enumerate([1639, 2471]):
            play(
                "spark",
                sec(key) + offset + 0.084 * j,
                0.387,
                0.021,
                [freq, freq * 0.993],
                0.17 * j,
                0.006,
                5,
            )
    for a, b, level in [
        ("leak", "beacon", 0.053),
        ("click", "phones", 0.092),
        ("decoy", "still", 0.022),
    ]:
        for t in np.arange(
            sec(a) + 0.082, sec(b) - 0.04, 0.241 if a != "click" else 0.176
        ):
            if a == "decoy" and t > sec(a) + 0.86:
                break
            vol = level * (0.69 if sec("hall") < t < sec("phones") else 1)
            pan = 0.28 * cos(t * 18)
            play("click", t, 0.04, vol, (4, 18), pan, 0.001)
            play("key up", t + 0.046, 0.047, vol * 0.54, [1369, 709], pan, 0.001)
            play("key down", t, 0.067, vol * 0.8, [641, 539], pan, 0.001)
    for t, f, g in [
        (4.55, 421, 1337),
        (4.68, 1057, 966),
        (5.96, 694, 849),
        (6.53, 492, 1326),
        (7.21, 840, 486),
        (26.53, 671, 1123),
        (27.16, 509, 640),
        (28.24, 1105, 178),
        (28.86, 312, 144),
        (56.35, 431, 266),
    ]:
        play("game", t, 0.345 if g < 200 else 0.134, 0.042, [f, g], -0.13, 0.006, 2, 12)
    for t in [sec("feet") + 0.59, sec("feet") + 1.20]:
        play("slipper", t, 0.21, 0.055, (43, 311), 0.28, 0.019)
        play("floor", t, 0.249, 0.081, [147, 89], 0.3, 0.014)
    for t in [sec("door") + 0.07, 46.18]:
        play("latch", t, 0.111, 0.061, (13, 69), 0.33)
        play(
            "door",
            t + 0.043,
            0.45,
            0.035,
            [373, 531] if t < 25 else [523, 302],
            0.29,
            0.06,
            0,
            31,
        )
    for t in [16.02, 22.47, 32.01, 39.98, 46.49, 48.08]:
        play("soft landing", t, 0.198, 0.04, (29, 182), -0.09, 0.012)
        play("bump", t, 0.186, 0.054, [245, 127], -0.079, 0.009)
    for t in np.arange(38.792, 39.878, 0.153):
        play("paw", t, 0.091, 0.027, (20, 68), -0.143, 0.009)
    for t in [0.22, 18.11, 39.96, 41.68, 43.47, 48.57, 50.42, 52.32, 54.15, 57.27]:
        vol = 0.047 if 39 < t < 42 else 0.026
        play("breath", t, 0.67, vol, (25, 121), -0.16, 0.033, 0)
        play("snore", t + 0.22, 0.54, vol * 1.87, [144, 89], -0.14, 0.021, 0, 7)
        play("breath", t + 0.78, 0.62, vol * 0.65, (12, 72), 0.05, 0.043, 0)
    for t in [23.32, 24.55]:
        play("breath", t, 0.77, 0.013, (15, 95), -0.23, 0.06, 0)
    (W / "cues.json").write_text(json.dumps(cues, indent=1))
    return fx


def mix():
    src = W / "voice/Orus.wav"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == data["sha256"]
    with wave.open(str(src)) as f:
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
    fx = fxtrack()
    rms = np.sqrt((x.reshape(-1, 240) ** 2).mean(1))
    duck = np.maximum.reduce([np.roll(rms, i) for i in range(-5, 8)])
    fx *= np.repeat(
        10 ** (-3 * np.clip((20 * np.log10(duck + 1e-7) + 53) / 31, 0, 1) / 20), 480
    )[:, None]
    ff = ["ffmpeg", "-hide_banner", "-nostats", "-y"]
    cmd = ff + [
        "-i",
        str(src),
        "-f",
        "f32le",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-i",
        "-",
        "-filter_complex",
        "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[v];[v][1:a]amix=inputs=2:normalize=0:duration=first",
        "-c:a",
        "pcm_f32le",
        str(W / "premix.wav"),
    ]
    subprocess.run(cmd, input=fx.tobytes(), stderr=subprocess.PIPE, check=True)

    def levels(path):
        log = subprocess.run(
            ff
            + [
                "-i",
                str(path),
                "-af",
                "ebur128=peak=true:framelog=verbose",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stderr
        (W / (path.stem + "_levels.txt")).write_text(log)
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])

    gain = -14 - levels(W / "premix.wav")
    for _ in range(4):
        subprocess.run(
            ff
            + [
                "-loglevel",
                "error",
                "-i",
                str(W / "premix.wav"),
                "-af",
                f"volume={gain}dB,aresample=192000,alimiter=limit=0.77:level=0:latency=1,aresample=48000",
                "-c:a",
                "pcm_s16le",
                str(W / "mix.wav"),
            ],
            check=True,
        )
        err = -14 - levels(W / "mix.wav")
        print(gain, err)
        if abs(err) < 0.1:
            break
        gain += err


if __name__ == "__main__":
    mix()
