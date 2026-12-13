"""Original synthetic foley timed to the picture. No stock sound and no music."""

import wave, subprocess
from timeline import *


def synth():
    rate = mix.RATE
    count = mix.samples(D)
    src = WORK / "voice/Orus.wav"
    with wave.open(str(src)) as f:
        voice = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
    fx = np.zeros((count, 2), np.float32)
    rng = np.random.default_rng(237)
    events = []

    def play(t, seconds, amp, band, pan=0, attack=0.004, tail=5):
        n = mix.samples(seconds)
        a = np.arange(n) / rate
        if isinstance(band, tuple):
            white = rng.normal(size=n)

            def smooth(k):
                return np.convolve(white, np.ones(k) / k, "same")

            wavelet = smooth(band[0]) - smooth(band[1])
            wavelet /= wavelet.std()
        else:
            wavelet = np.sin(
                2 * pi * a * (band[0] + 0.5 * a * (band[1] - band[0]) / seconds)
            )
        env = (
            np.minimum(1, a / attack)
            * np.exp(-tail * a / seconds)
            * np.minimum(1, (seconds - a) / 0.01)
        )
        i = mix.samples(t)
        fx[i : i + n] += ((wavelet * env * amp)[:, None] * np.sqrt([1 - pan, 1 + pan]))[
            : count - i
        ]

    def series(kind, a, b, period):
        events.append([kind, float(a), float(b)])
        for t in np.arange(a, b, period):
            pan = 0.21 * sin(t * 5)
            amp = rng.uniform(0.78, 1.06)
            if kind in ("bars", "wood"):
                play(t, 0.074, 0.024 * amp, (4, 19), pan, 0.002)
                play(t + 0.026, 0.054, 0.029 * amp, (8, 42), pan, 0.001)
                for f in ([1784, 2860] if kind == "bars" else [314, 646]):
                    play(t + 0.012, 0.133, 0.018 * amp, [f, f * 0.96], pan, 0.001)
            elif kind == "dig":
                play(t, 0.124, 0.032, (7, 46), pan, 0.015)
                play(t + 0.01, 0.066, 0.015, [830, 528], pan, 0.002)
            elif kind == "wheel":
                play(t, 0.076, 0.014 * amp, (11, 48), pan, 0.002)
                play(t, 0.084, 0.012 * amp, [385, 300], pan, 0.001)
            elif kind == "sand":
                play(t, 0.19, 0.011 * amp, (2, 14), pan, 0.044, 2)
                play(t, 0.083, 0.018 * amp, (8, 27), pan, 0.007)
            else:
                play(t, 0.24, 0.019 * amp, (4, 35), pan, 0.027, 3)
                play(t + 0.013, 0.052, 0.013 * amp, (3, 10), pan, 0.002)

    for key in ["first", "gnaw", "again", "stress"]:
        series("bars", st(key) + 0.18, end(key) - 0.22, 0.225)
    for name in ["scratch", "arch"]:
        series("bars", st(name) + 0.019, st(name) + 0.36, 0.224)
    for key in ("scratch", "tunnel", "more"):
        series("dig", st(key) + 0.2, end(key) - 0.11, 0.229)
    for key in ("replace", "nest", "fill", "shelter", "cheeks", "move", "free"):
        series("paper", st(key) + 0.12, end(key) - 0.3, 0.184)
    for key in ("spin", "land", "arch", "strain", "straight", "wheel"):
        series("wheel", st(key), end(key) - 0.1, 0.115)
    series("wood", st("bitewood"), end("toys") - 0.2, 0.221)
    series("sand", st("roll"), end("roll") - 0.2, 0.082)
    for key in ("base", "swap", "grow", "shelter", "roof", "sand", "wood", "move"):
        t = st(key) + 0.65 * (end(key) - st(key))
        play(t, 0.192, 0.046, [204, 163])
        play(t + 0.041, 0.076, 0.028, (10, 50))
    for key in ("water", "alone", "reject"):
        play(st(key), 0.192, 0.03, [524, 256])
    # Match the first episode's 10 ms voice detector and 3 dB effects duck.
    rms = np.sqrt((voice.reshape(-1, 240) ** 2).mean(axis=1))
    duck = np.clip((20 * np.log10(rms + 1e-7) + 54) / 30, 0, 1)
    duck = np.maximum.reduce([np.roll(duck, k) for k in range(-4, 8)])
    fx *= np.repeat(10 ** (-3 * duck / 20), 480)[:, None]
    for l in ROWS:
        for w, token in zip(l["words"], l["text"].split()):
            if token.endswith((".", "!", "?")):
                i = mix.samples(w["end"])
                a = max(0, i - 8400)
                b = min(i + 3300, count)
                fx[a:b] *= np.interp(
                    np.arange(a, b) - i, [-8400, -7000, 1000, 3300], [1, 0, 0, 1]
                )[:, None]
    (WORK / "cues.json").write_text(json.dumps(events, indent=2))
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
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
            "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,aresample=192000,alimiter=limit=0.77:level=0:latency=1,aresample=48000",
            "-c:a",
            "pcm_s16le",
            str(WORK / "mix.wav"),
        ],
        input=fx.tobytes(),
        check=True,
    )


if __name__ == "__main__":
    synth()
