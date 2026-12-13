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

    final = WORK.parent / "hamster_v3"
    final.mkdir(exist_ok=True)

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

    # Keep the same short impulse and pair of inharmonic modes for every bite.
    def hit(kind, t, gain=1):
        nonlocal rng
        frame = round(t * 30)
        t = frame / 30
        events.append([frame, kind, round(t, 5)])
        pan = 0.14 * sin(t * 5)
        if kind == "bars":
            stream = rng
            rng = np.random.default_rng(211)
            play(t, 0.041, 0.04 * gain, (3, 17), pan, 0.001)
            play(t + 0.024, 0.049, 0.028 * gain, (5, 21), pan, 0.001)
            for freq, amp in [(1778, 0.038), (2860, 0.023), (4072, 0.012)]:
                play(
                    t + 0.002, 0.147, amp * gain, [freq, freq * 0.994], pan, 0.001, 4.1
                )
            rng = stream
        elif kind == "wood":
            play(t, 0.069, 0.043 * gain, (10, 47), pan, 0.0015)
            play(t + 0.023, 0.047, 0.035 * gain, (6, 29), pan, 0.001)
            play(t + 0.002, 0.083, 0.047 * gain, [395, 240], pan, 0.002)
            play(t + 0.017, 0.06, 0.022 * gain, [758, 613], pan, 0.001)
        elif kind == "dig":
            play(t, 0.124, 0.032 * gain, (7, 46), pan, 0.012)
            play(t + 0.01, 0.066, 0.015 * gain, [830, 528], pan, 0.002)
        elif kind == "wire":
            play(t, 0.062, 0.016 * gain, (4, 31), pan, 0.001)
            play(t, 0.108, 0.018 * gain, [1352, 1290], pan, 0.001)
            play(t, 0.058, 0.009 * gain, [2560, 2440], pan, 0.001)
        elif kind == "large":
            play(t, 0.116, 0.014 * gain, (16, 62), pan, 0.008)
            play(t, 0.105, 0.012 * gain, [254, 213], pan, 0.005)
        elif kind == "solid":
            play(t, 0.076, 0.016 * gain, (11, 48), pan, 0.002)
            play(t, 0.084, 0.014 * gain, [385, 300], pan, 0.001)
        elif kind == "sand":
            play(t, 0.19, 0.013 * gain, (2, 14), pan, 0.029, 2.75)
            play(t, 0.083, 0.017 * gain, (8, 27), pan, 0.007)
        elif kind == "paper":
            play(t, 0.207, 0.020 * gain, (4, 35), pan, 0.022, 3)
            play(t + 0.013, 0.052, 0.015 * gain, (3, 10), pan, 0.002)
        elif kind == "place":
            play(t, 0.16, 0.064 * gain, [222, 117], pan, 0.002)
            play(t, 0.068, 0.031 * gain, (10, 50), pan, 0.001)
        elif kind == "swish":
            play(t, 0.27, 0.019 * gain, (15, 72), pan, 0.081, 2.2)
        elif kind == "slip":
            play(t, 0.105, 0.026, [989, 834], pan, 0.001)
            play(t, 0.052, 0.025, (4, 17), pan, 0.001)

    def point(key, fraction):
        return st(key) + fraction * (end(key) - st(key))

    def periodic(kind, start, stop, hz, phase=0):
        import math

        for j in range(math.ceil(start * hz - phase), math.ceil(stop * hz - phase)):
            sec = (j + phase) / hz
            if round(sec * 30) / 30 >= start and sec < stop - 0.03:
                hit(kind, sec, rng.uniform(0.91, 1.03))

    # One anticipatory metallic bite. The next comes only after the cotton fix.
    hit("bars", BITE_HIT, 1.12)
    hit("swish", stamp("shop", 7), 0.85)
    hit("place", st("first") - 0.16, 0.8)
    hit("place", stamp("first", 1) + 0.12, 0.75)
    for key in ("gnaw", "again", "stress", "scratch", "arch"):
        periodic(
            "bars",
            st(key),
            st(key) + 0.425 if key in ("scratch", "arch") else end(key),
            4.4,
            0.25,
        )
    periodic("wood", st("bitewood"), end("toys"), 4.4, 0.25)
    periodic("dig", st("scratch") + 0.425, end("scratch"), 4.4, 0.5)
    periodic("dig", st("tunnel"), point("tunnel", 0.79), 4.4, 0.5)
    periodic("dig", stamp("free", 3), stamp("free", 4), 4.4, 0.5)
    periodic("paper", point("emerge", 0.17), point("emerge", 0.73), 4.2)
    periodic("paper", st("pace"), point("blocked", 0.34), 2 * 2.2 * 1.58)
    hit("bars", point("blocked", 0.34), 0.49)
    hit("swish", point("install", 0.09), 0.83)
    hit("place", point("install", 0.75))
    hit("wire", point("install", 0.765), 0.92)
    for key in (
        "dash",
        "exercise",
        "spin",
        "land",
        "solid",
        "arch",
        "strain",
        "straight",
        "bigger",
        "wheel",
        "free",
    ):
        periodic(
            (
                "wire"
                if key in ("dash", "exercise", "spin")
                else "solid" if key in ("land", "solid", "arch", "strain") else "large"
            ),
            st(key) + (0.425 if key == "arch" else 0),
            stamp("free", 3) if key == "free" else end(key),
            6.5,
        )
    for key, a, b in [
        ("snag", 0.335, 0.76),
        ("replace", 0.29, 0.96),
        ("nest", 0, 0.55),
        ("fill", 0, 0.76),
        ("cheeks", 0.704, 1),
        ("move", 0, 0.84),
    ]:
        periodic("paper", point(key, a), point(key, b), 5.7)
    periodic("paper", stamp("free", 4), stamp("free", 7), 4.4)
    for a, b in [(0, 0.268), (0.335, 0.616)]:
        periodic("sand", point("roll", a), point("roll", b), 12.0)
    hit("slip", point("fall", 0.23))
    for key, f in [
        ("base", 0.88),
        ("swap", 0.79),
        ("grow", 0.504),
        ("shelter", 0.503),
        ("shelter", 0.884),
        ("roof", 0.234),
        ("sand", 0.504),
        ("wood", 0.766),
        ("move", 0.84),
    ]:
        hit("place", point(key, f))
    for key, f in [
        ("replace", 0.105),
        ("swap", 0.16),
        ("friend", 0.27),
        ("alone", 0.22),
        ("ball", 0.24),
        ("reject", 0.75),
        ("water", 0.48),
    ]:
        hit("swish", point(key, f))
    # Protect sentence releases separately from the broadband voice detector.
    rms = np.sqrt((voice.reshape(-1, 240) ** 2).mean(axis=1))
    duck = np.clip((20 * np.log10(rms + 1e-7) + 54) / 30, 0, 1)
    duck = np.maximum.reduce([np.roll(duck, k) for k in range(-4, 8)])
    fx *= np.repeat(10 ** (-4.5 * duck / 20), 480)[:, None]
    for l in ROWS:
        for w, token in zip(l["words"], l["text"].split()):
            if token.endswith((".", "!", "?")):
                i = mix.samples(w["end"])
                a = max(0, i - 8400)
                b = min(i + 3300, count)
                fx[a:b] *= np.interp(
                    np.arange(a, b) - i, [-8400, -7000, 1000, 3300], [1, 0, 0, 1]
                )[:, None]
    (final / "cues.json").write_text(json.dumps(sorted(events), indent=2))
    # Record actual post-duck peaks, including muted sentence endings.
    stats = []
    for frame, kind, t in sorted(events):
        chunk = fx[1600 * frame : 1600 * (frame + 2)]
        stats.append(
            [frame, kind, round(float(20 * np.log10(abs(chunk).max() + 1e-8)), 1)]
        )
    (final / "fx_peaks.json").write_text(json.dumps(stats, indent=2))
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
            "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,volume=0.53dB,aresample=192000,alimiter=limit=0.766:level=0:latency=1,aresample=48000",
            "-c:a",
            "pcm_s16le",
            str(final / "mix.wav"),
        ],
        input=fx.tobytes(),
        check=True,
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(final / "mix.wav"),
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(final / "master.m4a"),
        ],
        check=True,
    )
    result = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(final / "master.m4a"),
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        check=True,
    )
    print(result.stderr.decode().split("Summary:")[-1])


if __name__ == "__main__":
    synth()
