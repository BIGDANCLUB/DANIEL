"""カット頭を基準に演奏する第5章の劇伴と効果音。すべて波形から合成。"""

from math import pi, tau

import numpy as np

import committee_audio


def effect(name, start, effects, tone, put, rng):
    from compose import clock, note

    if name == "buzzer":
        t = clock(0.255)
        env = np.minimum(1, t / 0.012) * np.minimum(1, (0.255 - t) / 0.035)
        phase = tau * (142 * t - 48 * t * t)
        for j in range(2):
            buzz = np.tanh(
                2.9 * np.sin(phase * (1 - 0.16 * j)) + 0.78 * np.sin(2.02 * phase)
            )
            put(effects, start + 0.266 * j, 0.144 * env * buzz)
    elif name == "impact":
        tone(effects, start, 118, 0.93, 0.32, 5, 0.002, 0.35, -82)
        tone(effects, start, 67, 1.27, 0.256, 4, 0.004, 0.28, -23)
        t = clock(0.54)
        noise = np.convolve(rng.normal(size=t.size), np.ones(5) / 5, "same")
        put(effects, start, 0.29 * noise * np.exp(-17 * t))
    elif name == "fall":
        for i in range(4):
            tone(
                effects,
                start + 0.044 * i,
                1213 - i * 76,
                0.81,
                0.063,
                2,
                0.012,
                0.21,
                -1140,
            )
    elif name == "rise":
        for i, key in enumerate((72, 77, 81, 84, 89, 93)):
            tone(effects, start + 0.078 * i, note(key), 0.84, 0.096, 5, 0.004, 0.29)
    else:
        raise ValueError(name)


def score(shots, music, effects, tone, put, rng):
    from compose import SR, clock, note

    at = {}
    end = 0
    for shot in shots:
        at[shot.fx] = end
        end += shot.seconds
    at[None] = end
    # Fmaj9 から始め、同じ音型を Dm、Gm へ移す。逆転では上声を先に鳴らす。
    chords = [
        (41, 53, 60, 64, 69, 72),
        (46, 53, 58, 62, 65, 72),
        (48, 55, 60, 64, 67, 74),
        (45, 52, 60, 64, 67, 72),
        (38, 50, 57, 62, 65, 69),
        (43, 50, 58, 62, 65, 70),
        (45, 52, 58, 61, 64, 69),
        (40, 52, 58, 62, 67, 70),
    ]

    def phrase(first, last, bpm, harmony, pattern, level, style):
        start, stop = at[first], at[last]
        bars = max(1, round((stop - start) * bpm / 240))
        bar = (stop - start) / bars
        for i in range(bars):
            pos = start + i * bar
            chord = chords[harmony[i % len(harmony)]]
            if style in ("warm", "sad", "tension", "victory"):
                duration = bar * 1.16
                t = clock(duration)
                pad = np.sin(pi * t / duration) ** 1.3
                for key in chord[1:4]:
                    for q in (0.998, 1.002):
                        put(
                            music,
                            pos,
                            level * 0.22 * pad * np.sin(tau * note(key) * q * t),
                        )
            for j, index in enumerate(pattern):
                when = pos + j * bar / len(pattern)
                if index is None:
                    continue
                key = chord[index]
                bright = style in ("victory", "idol", "happy")
                amp = level * (1.57 if index == 0 else 1)
                tone(
                    music,
                    when,
                    note(key),
                    0.78 if bright else 2.32,
                    amp,
                    4.4 if bright else 1.74,
                    0.012,
                    0.31,
                )
                if style == "tension":
                    tone(music, when, note(chord[0]), 0.49, 0.056, 6, 0.031, 0.43)
                if style == "victory" and j in (0, 4):
                    tone(music, when, 101, 0.31, 0.082, 9, 0.005, 0.44, -139)
                if bright and j in (2, 6):
                    for k in chord[2:5]:
                        tone(music, when, note(k), 0.22, 0.023, 9, 0.003, 0.47)
                if style in ("idol", "victory") and j in (1, 4, 7):
                    tone(
                        music,
                        when + 0.04,
                        note(chord[4 + j % 2] + 12),
                        0.81,
                        0.026,
                        4.6,
                        0.004,
                        0.35,
                    )

    light = (0, 4, 2, 3, 1, 5, 3, 4)
    gentle = (0, 1, 3, None, 4, 2, None, 5)
    spare = (0, None, 2, None, 3, 1, None, None)
    phrase("paint5", "slide", 106, (0, 1, 3, 2), light, 0.041, "happy")
    phrase("slide", "minus50", 118, (0, 3, 1, 2), light, 0.038, "idol")
    phrase("minus50", "sketch", 81, (4, 7, 6, 4, 5, 6), spare, 0.028, "tension")
    phrase("sketch", "assembly", 78, (1, 2, 0, 3, 1, 2, 0), gentle, 0.035, "warm")
    phrase("assembly", "stiff", 112, (1, 2, 0), light, 0.042, "idol")
    phrase("stiff", "broken", 62, (4, 3, 1, 5, 7, 6), spare, 0.032, "sad")
    phrase(
        "broken",
        "shout",
        93,
        (4, 4, 5, 6, 4, 1, 7, 6),
        (0, None, 1, 2, 0, None, 3, None),
        0.031,
        "tension",
    )
    phrase(
        "um",
        "call",
        124,
        (4, 1, 0, 2, 5, 3, 1, 2),
        (0, 5, 3, 4, 1, 4, 3, 2),
        0.048,
        "victory",
    )
    phrase("call", "lost", 90, (5, 7, 6, 4), spare, 0.036, "tension")
    phrase("lost", "soar", 127, (1, 2, 0, 0), light, 0.042, "victory")
    phrase("soar", "hall", 117, (0, 1, 2, 3, 1, 2, 0), light, 0.044, "happy")
    phrase("hall", None, 67, (1, 3, 4, 2, 1, 5, 2, 0), gentle, 0.029, "warm")
    for j, key in enumerate(chords[0]):
        tone(music, end - 1.68 + 0.085 * j, note(key), 2.32, 0.038, 1.4, 0.035)
    # 直前の余韻とエコーも落として、声、振り向きのドン、伴奏の順で戻す。
    stop = round((at["shout"] - 0.22) * SR)
    music[stop - 12000 : stop] *= np.linspace(1, 0, 12000)
    music[stop : round(at["um"] * SR)] = 0
    for f in (
        "slide",
        "pretty",
        "three",
        "compare",
        "stars",
        "stolen",
        "tears",
        "constant",
    ):
        for j, key in enumerate((81, 88, 93, 96, 100)):
            tone(
                effects,
                at[f] + 0.12 + 0.083 * j,
                note(key),
                1.14,
                0.037,
                4.6,
                0.003,
                0.44,
            )
    for i, f in enumerate((782, 1174)):
        tone(effects, at["upgrade"] + 0.09 + 0.095 * i, f, 0.43, 0.122, 7)
    for f in ("pages", "grip", "clench", "time"):
        committee_audio.effect("page", at[f] + 0.3, effects, tone, put, rng)
    for f in ("wow", "price", "gaze", "really", "plunge", "truth"):
        start = at[f] + (0.21 if f != "truth" else 3.7)
        committee_audio.effect("crowd", start, effects, tone, put, rng)
    for j in range(7):
        # 短い息の連なりを声部ごとにずらす。
        hz = rng.uniform(202, 379)
        for beat in range(4):
            pos = at["laugh"] + j * 0.105 + beat * (0.17 + 0.009 * j)
            for partial in (1, 2, 3):
                tone(
                    effects,
                    pos,
                    hz * partial,
                    0.184,
                    0.044 / partial,
                    6,
                    0.035,
                    0.21,
                    -280 * partial,
                )
    for j in range(73):
        t = clock(0.114)
        noise = rng.normal(size=t.size) * np.exp(-42 * t)
        put(effects, at["wow"] + rng.uniform(0, 3.21), 0.047 * noise)
    for j in range(6):
        tone(effects, at["dash"] + j * 0.16, 142, 0.137, 0.071, 22, slide=-360)
