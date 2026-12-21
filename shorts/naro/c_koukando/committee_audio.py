"""第4章の劇伴と効果音。小節の境界を音声合わせ後のカット頭に置く。"""

from math import pi, tau

import numpy as np


def score(shots, music, effects, tone, put, rng):
    from compose import SR, clock, note

    starts = {}
    end = 0
    for s in shots:
        starts[s.fx] = end
        end += s.seconds
    starts[None] = end
    # Fmaj9, Am7, Bbmaj7, Cadd9, Dm9, Gm9, C7sus, F6
    chords = [
        (41, 53, 60, 64, 69, 72),
        (45, 52, 60, 64, 67, 72),
        (46, 53, 58, 62, 65, 69),
        (48, 55, 60, 64, 67, 74),
        (50, 57, 62, 65, 69, 76),
        (43, 50, 58, 62, 65, 69),
        (48, 55, 58, 62, 65, 67),
        (41, 53, 60, 62, 65, 69),
    ]

    def piano(start, stop, bar, progression, level, pattern, strings=False):
        for i, at in enumerate(np.arange(starts[start], starts[stop] - 0.28, bar)):
            chord = chords[progression[i % len(progression)]]
            for j, index in enumerate(pattern):
                when = at + j * bar / len(pattern)
                if index is None or when >= starts[stop]:
                    continue
                key = chord[index]
                tone(
                    music,
                    when,
                    note(key),
                    2.56,
                    level * (1.42 if j == 0 else 1),
                    1.67,
                    0.015,
                )
                if strings and j in (2, 5):
                    tone(
                        music, when + 0.022, note(key + 12), 1.5, level * 0.63, 2, 0.019
                    )
            if strings:
                duration = min(bar * 1.32, starts[stop] + 0.61 - at)
                t = clock(duration)
                env = np.sin(pi * t / duration) ** 1.85
                for key in chord[1:5]:
                    for detune in (0.997, 1.003):
                        put(
                            music,
                            at,
                            0.0068 * env * np.sin(tau * note(key) * t * detune),
                        )

    def pluck(start, stop, step, progression, lead, bright=False):
        for j, at in enumerate(
            np.arange(starts[start] + 0.24, starts[stop] - 0.24, step)
        ):
            chord = chords[progression[j // 8 % len(progression)]]
            if j % 4 == 0:
                tone(music, at, note(chord[j % 8 // 4]), 0.67, 0.078, 5, 0.003, 0.51)
            if j % 4 == 2:
                for key in chord[2:5]:
                    tone(music, at, note(key), 0.22, 0.027, 9, 0.008, 0.38)
            key = lead[j % len(lead)]
            if key is not None:
                tone(
                    music,
                    at + 0.024,
                    note(chord[key] + 12),
                    0.68,
                    0.043,
                    5.5,
                    0.008,
                    0.13,
                    slide=-8,
                )
            if bright:
                t = clock(0.13)
                put(music, at, 0.017 * rng.normal(size=t.size) * np.exp(-36 * t))
                if j % 4 == 0:
                    tone(music, at, 124, 0.25, 0.066, 14, slide=-285)
                if j % 8 in (3, 6):
                    tone(music, at + 0.021, note(chord[3]), 0.67, 0.045, 4)

    pluck(
        "lottery",
        "second",
        0.235,
        (0, 1, 2, 3, 4, 1, 5, 6),
        (3, None, 2, 4, None, 3, None, 1, None, 2, 4, None, 5, 4, None, None),
    )
    # One beat of silence before the room erupts.
    pluck("uproar", "wave", 0.207, (4, 1, 5, 6), (5, 4, 2, None, 4, 2, 1, None))
    piano("wave", "room", 3.1, (0, 7), 0.031, (0, 1, 3, 4, 5, None, 3, 2))
    piano(
        "room",
        "stretch",
        4.22,
        (2, 1, 4, 5, 0, 3),
        0.029,
        (0, None, 2, None, 4, 3, None, 2),
    )
    for j, at in enumerate(np.arange(starts["room"] + 0.28, starts["hello4"], 1)):
        tone(effects, at, 1742 if j % 2 else 1260, 0.067, 0.101, 57, 0.001)
        tone(effects, at + 0.012, 512, 0.057, 0.069, 53, 0.001)
    pluck(
        "stretch", "freeze", 0.277, (0, 2, 5, 3), (4, None, 3, None, None, 2, 3, None)
    )
    pluck(
        "red",
        "proper",
        0.205,
        (0, 7, 2, 3, 1, 4, 5, 3),
        (4, None, 5, 4, None, 2, None, None, 2, None, 4, None, 3, None, None, 2),
    )
    piano("proper", "relief", 3.97, (2, 1, 5, 6), 0.023, (0, None, 3, 4, None, 2))
    piano(
        "relief", "days", 3.42, (0, 1, 2, 7), 0.035, (0, 1, 3, 5, None, 4, 3, 2), True
    )
    pluck(
        "days",
        "night",
        0.227,
        (0, 1, 2, 3, 4, 1, 5, 6),
        (2, 3, 4, None, 5, 4, None, 3, 4, None, 3, 2, None, 3, 4, None),
        True,
    )
    piano(
        "night", "cold", 4.75, (4, 1, 2, 5), 0.026, (0, None, 3, None, 5, None, None, 2)
    )
    piano(
        "stop4",
        "stand",
        4.02,
        (4, 1, 2, 5, 4, 1, 6),
        0.029,
        (0, 1, None, 3, None, 2, None, 4),
        True,
    )
    piano("turn", "bloom", 4.1, (5, 2, 6), 0.029, (0, None, 3, None, 4, None))
    piano(
        "bloom",
        None,
        3.57,
        (0, 2, 1, 4, 2, 3, 0),
        0.037,
        (0, 1, 3, 4, None, 5, 3, 2),
        True,
    )
    for j, key in enumerate(chords[0]):
        tone(music, end - 1.5 + j * 0.067, note(key), 2.42, 0.038, 1.45, 0.016)
    for cue in ("cascade", "beats", "secret", "still", "hands"):
        pos = round(starts[cue] * SR)
        t = clock(next(s.seconds for s in shots if s.fx == cue))
        music[pos : pos + t.size] *= 1 - 0.69 * np.sin(pi * t / t[-1]) ** 2


def effect(name, start, effects, tone, put, rng):
    from compose import clock

    if name == "crowd":
        # A swelling, pitched murmur, with a different pitch contour per desk.
        for j in range(36):
            at = start + rng.uniform(0, 0.47)
            freq = rng.uniform(121, 340)
            duration = rng.uniform(0.43, 1.32)
            slide = rng.uniform(-33, 95)
            for harmonic in (1, 2, 3):
                tone(
                    effects,
                    at,
                    harmonic * freq,
                    duration,
                    0.023 / harmonic,
                    2,
                    0.108,
                    0.17,
                    harmonic * slide,
                )
        t = clock(1.37)
        noise = np.convolve(rng.normal(size=t.size), np.ones(39) / 39, "same")
        put(effects, start, 0.19 * noise * np.sin(pi * t / 1.37) ** 2)
    elif name == "puff":
        tone(effects, start, 374, 0.31, 0.123, 7, slide=534)
        tone(effects, start + 0.14, 611, 0.4, 0.103, 7, slide=-774)
    elif name == "chair":
        for at in (start, start + 0.124):
            for hz in (124, 217, 562):
                tone(effects, at, hz, 0.26, 0.117, 17, 0.002, 0.53, -84)
        t = clock(0.32)
        put(effects, start, 0.086 * np.exp(-13 * t) * rng.normal(size=t.size))
    elif name == "page":
        t = clock(0.57)
        noise = np.convolve(rng.normal(size=t.size), np.ones(11) / 11, "same")
        put(effects, start, 0.21 * noise * np.sin(pi * t / 0.57) ** 3)
    else:
        raise ValueError(name)
