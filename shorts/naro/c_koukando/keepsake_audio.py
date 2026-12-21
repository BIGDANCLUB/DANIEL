"""星の三音を夕方の鍵盤、縁日の笛、花火の弦で受け渡す。すべて合成音。"""

from math import pi, tau

import numpy as np

from compose import SR, clock, note


def effect(name, start, effects, tone, put, rng):
    if name == "bell":
        # Two impacts of the clapper, with slightly detuned brass partials.
        for dt, level in ((0, 0.089), (0.106, 0.058)):
            for ratio, amp in (
                (1, 1),
                (1.012, 0.62),
                (1.83, 0.48),
                (2.64, 0.29),
                (3.75, 0.14),
            ):
                tone(
                    effects,
                    start + dt,
                    1492 * ratio,
                    2.02,
                    level * amp,
                    2.46 * ratio,
                    0.001,
                    0.028,
                )
    elif name == "boom":
        t = clock(2.65)
        noise = rng.normal(size=len(t))
        body = np.convolve(noise, np.ones(96) / 9.8, "same")
        crack = np.exp(-29 * t) * noise
        echo = (body + 0.17 * noise) * np.exp(-2.39 * t)
        put(effects, start, 0.19 * (crack + echo) * np.minimum(1, t / 0.004))
        tone(effects, start, 115, 0.73, 0.235, 6, 0.005, 0.42, -129)
        tone(effects, start + 0.16, 59, 1.16, 0.153, 3.8, 0.018, 0.04, -20)
        for i in range(57):
            t = clock(0.053)
            put(
                effects,
                start + rng.uniform(0.23, 1.33),
                0.047 * rng.normal(size=len(t)) * np.exp(-88 * t),
            )
    elif name == "ping6":
        for dt, hz in ((0, 988), (0.112, 1480), (0.215, 932)):
            tone(effects, start + dt, hz, 1.4, 0.109, 5, 0.003, 0.082)
        tone(effects, start + 0.16, 231, 2.86, 0.041, 1.52, 0.046, 0.19, -9)
    else:
        raise ValueError(name)


# Fmaj9 is also the final chord in part 5.
CHORDS = [
    (41, 53, 60, 64, 69, 72),
    (46, 53, 58, 62, 65, 72),
    (48, 55, 60, 64, 67, 74),
    (45, 52, 60, 64, 67, 72),
    (38, 50, 57, 62, 65, 69),
    (43, 50, 58, 62, 65, 70),
]


def score(shots, music, effects, tone, put, rng):
    at = {}
    end = 0
    for s in shots:
        at[s.fx] = end
        end += s.seconds

    def phrase(first, last, bpm, changes, mode):
        length = at[last] - at[first]
        bars = round(length * bpm / 240)
        bar = length / bars
        wide = mode == "sky"
        light = mode == "light"
        for i in range(bars):
            start = at[first] + bar * i
            chord = CHORDS[changes[i % len(changes)]]
            if not light:
                t = clock(bar * 1.27)
                env = np.sin(pi * t / (bar * 1.27)) ** 1.64
                for k in chord[1 : 5 if wide else 4]:
                    freq = note(k)
                    phase = tau * t * freq + 0.06 * np.sin(5 * tau * t)
                    strings = (
                        np.sin(phase)
                        + 0.84 * np.sin(phase * 1.003)
                        + 0.14 * np.sin(phase * 2)
                    )
                    put(music, start, (0.017 if wide else 0.008) * env * strings)
            pattern = {
                "evening": (0, None, 2, None, 4, 3, None, 2),
                "sky": (0, 1, 2, 4, 5, 4, 3, 2),
                "memory": (0, 1, 3, None, 4, 2, 3, None),
                "light": (0, None, 3, 4, None, 1, 3, None),
                "home": (0, None, 2, 3, None, 4, None, None),
            }[mode]
            for j, k in enumerate(pattern):
                if k is None:
                    continue
                when = start + j * bar / 8
                tone(
                    music,
                    when,
                    note(chord[k]),
                    0.59 if light else 2.86,
                    0.053 if k == 0 else 0.033,
                    6.2 if light else 1.62,
                    0.011,
                    0.26,
                )
                if light and j in (2, 6):
                    tone(
                        music, when + 0.027, note(chord[5]), 0.35, 0.021, 9, 0.01, 0.37
                    )
            if i % 2 == 0 or wide:
                for j, k in enumerate((4, 5, 3) if i % 4 == 0 else (5, 3, 4)):
                    freq = note(
                        chord[k] + (12 if light or wide or mode == "home" else 0)
                    )
                    tone(
                        music,
                        start + bar * (0.12, 0.39, 0.57)[j],
                        freq,
                        0.48 if light else 2.3,
                        0.025 if light else 0.031,
                        4.65 if light else 1.95,
                        0.022,
                        0.13,
                    )

    phrase("tidy", "sunstar", 65, [0, 1, 3, 4, 1, 5, 2, 0], "evening")
    # A short flute response over damped drums and a small metal bell.
    bars = round((at["launch"] - at["lanterns"]) / 2.32)
    bar = (at["launch"] - at["lanterns"]) / bars
    flute = [
        (74, 77, 79, 81, 79, 77),
        (81, 84, 86, 81, 79, 74),
        (77, 79, 81, 86, 84, 81),
        (79, 77, 74, 72, 74, 74),
    ]
    for i in range(bars):
        pos = at["lanterns"] + i * bar
        for j in (0, 3, 4, 6, 7):
            when = pos + j * bar / 8
            tone(
                music,
                when,
                123 if j in (0, 4) else 196,
                0.232,
                0.079 if j == 0 else 0.054,
                14,
                0.004,
                0.49,
                -314,
            )
            if j in (3, 7):
                tone(music, when, 2180, 0.248, 0.013, 15, 0.002, 0.14)
        if i % 3 != 2:
            for j, k in zip((0, 1, 2, 3.5, 5, 6), flute[i % 4]):
                t = clock(bar * (0.118 if j in (0, 1, 5) else 0.18))
                phase = (
                    tau * note(k) * t
                    + 0.135 * np.sin(tau * 5.8 * t)
                    - 0.84 * np.exp(-67 * t)
                )
                sound = 0.034 * (
                    np.sin(phase)
                    + 0.16 * np.sin(phase * 2)
                    + 0.023 * rng.normal(size=len(t))
                )
                put(
                    music,
                    pos + j * bar / 8,
                    sound * np.sin(pi * t / (t[-1] + 1 / SR)) ** 0.61,
                )
    phrase("river", "goodbye", 74, [1, 2, 3, 4, 5, 0, 1, 2], "sky")
    phrase("return6", "ticks", 66, [4, 1, 0, 3, 5, 1, 2, 0], "memory")
    phrase("dots6", "giveback", 107, [0, 3, 1, 2], "light")
    phrase("giveback", "trial", 64, [1, 2, 3, 4, 5, 2, 0], "home")
    # Decay before the phone lights up.
    i = round(at["trial"] * SR)
    music[i - SR : i] *= np.linspace(1, 0, SR)
    music[i:] = 0
    for j in range(3):
        tone(
            effects,
            at["ticks"] + 0.21 + j,
            1220 - 350 * (j % 2),
            0.092,
            0.088,
            67,
            0.001,
            0.72,
        )
    for f in ("walk6", "run6", "trip", "balance"):
        duration = next(s.seconds for s in shots if s.fx == f)
        for dt in np.arange(0.19, duration * 0.88, 0.32 if f == "run6" else 0.61):
            tone(effects, at[f] + dt, 241, 0.108, 0.042, 28, 0.004, 0.26, -430)
    for f in ("sunstar", "goodbye"):
        for j, k in enumerate((69, 72, 77, 81, 84, 89)):
            tone(
                effects,
                at[f] + 1.5 + 0.158 * j,
                note(k),
                2.21,
                0.032,
                1.86,
                0.042,
                0.17,
            )
    tone(effects, at["launch"] + 0.05, 388, 2.4, 0.03, 0.36, 0.12, 0.13, 435)
    for f in ("wonderboy", "pretty6", "drowned"):
        effect("boom", at[f] + 0.59, effects, tone, put, rng)
        # Keep distant fireworks behind the voices.
        i = round((at[f] + 0.59) * SR)
        effects[i : i + 2 * SR] *= 0.32
