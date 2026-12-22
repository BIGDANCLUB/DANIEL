"""第1章の朝の分散和音と屋上の応答句を、台詞の実尺に合わせて変奏。"""

from math import pi, tau

import numpy as np

from compose import SR, clock, note
from keepsake_audio import CHORDS


def score(shots, music, effects, tone, put, rng, opening):
    at = {}
    start = 0
    for s in shots:
        at[s.fx] = start
        if s.fx == "simple":
            at["rest"] = start + s.captions[0][1] + 0.19
        start += s.seconds
    at["snap"] = at["ice"] + 0.22
    at["notify"] = at["download"] + 0.25
    at["blush"] = at["scarlet"] + 0.28
    morning = [
        (50, 57, 62, 65, 69),
        (46, 53, 62, 65, 72),
        (48, 55, 60, 64, 67),
        (53, 60, 64, 67, 69),
    ]

    def phrase(first, last, bpm, style, level):
        length = at[last] - at[first]
        bars = max(1, round(length * bpm / 240))
        bar = length / bars
        for i in range(bars):
            pos = at[first] + i * bar
            if style == "morning":
                chord = morning[i % 4]
                for j, n in enumerate((2, 1, 3, 4, 1, 2, 4, 3)):
                    t = pos + j * bar / 8
                    if j % 4 == 0:
                        tone(music, t, note(chord[0]), 0.87, level * 1.45, 3)
                    tone(music, t, note(chord[n]), 0.64, level, 5, 0.008, 0.28)
                    if j in (0, 3, 6):
                        tone(
                            music,
                            t,
                            note(chord[n] + 12),
                            0.8,
                            level * 0.72,
                            4,
                            0.011,
                            0.16,
                        )
                    if j in (2, 6):
                        for k in chord[2:4]:
                            tone(music, t, note(k), 0.28, 0.42 * level, 8)
            elif style == "class":
                chord = CHORDS[(0, 1, 2, 3, 4, 5, 2, 0)[i % 8]]
                for j, n in enumerate((0, 3, 4, 1, 5, 3)):
                    t = pos + bar * (0, 2, 3, 4, 6, 7)[j] / 8
                    tone(
                        music,
                        t,
                        note(chord[n]),
                        0.39,
                        level * (1.6 if n < 2 else 0.86),
                        8,
                        0.003,
                        0.46,
                        -12 if j % 2 else 4,
                    )
                    if j in (1, 4):
                        tone(music, t, note(chord[2]), 0.25, level * 0.54, 10)
                        a = clock(0.08)
                        put(music, t, 0.011 * rng.normal(size=len(a)) * np.exp(-48 * a))
            else:
                reprise = style == "return"
                chord = (
                    opening[i % 8]
                    if reprise
                    else CHORDS[(0, 3, 4, 1, 5, 2, 1, 0)[i % 8]]
                )
                for j, n in enumerate(chord):
                    freq = note(n)
                    tone(
                        music,
                        pos + 0.055 * j,
                        freq,
                        1.34 * bar,
                        level / (1 + 0.14 * j),
                        1.1,
                        0.007,
                        0.28,
                    )
                    a = clock(bar * 1.38)
                    swell = np.sin(pi * a / (bar * 1.38)) ** 2
                    put(
                        music,
                        pos,
                        0.19
                        * level
                        * swell
                        * (
                            np.sin(tau * a * freq * 0.998)
                            + np.sin(tau * a * freq * 1.002)
                        ),
                    )
                for j, n in enumerate((chord[-2] + 12, chord[-1], chord[2] + 12)):
                    t = pos + bar * (0.47 + 0.138 * j)
                    tone(music, t, note(n), 1.66, level * 0.61, 2.4, 0.01, 0.13)
                    if reprise:
                        tone(music, t, note(n + 12), 0.87, level * 0.24, 4)
        end = round(at[last] * SR)
        fade = round((0.018 if last in ("snap", "notify") else 0.54) * SR)
        music[end - fade : end] *= np.linspace(1, 0, fade)
        music[end:] = 0

    phrase("again", "approach", 122, "morning", 0.043)
    phrase("approach", "snap", 145, "class", 0.047)
    phrase("tumble", "chime", 142, "class", 0.036)
    phrase("lost", "lunch", 127, "class", 0.034)
    phrase("lunch", "rest", 76, "sky", 0.042)
    phrase("hey", "notify", 93, "sky", 0.032)
    phrase("blush", "continue", 84, "return", 0.061)
    for j, key in enumerate((41, 48, 53, 57, 60, 65, 72, 81)):
        tone(
            music, at["continue"] + 0.08 * j, note(key), 3.26, 0.059, 1.08, 0.009, 0.16
        )

    # 氷の細い亀裂、椅子のきしみ、湯気。
    for i in range(10):
        t = at["snap"] + 0.005 * i**1.76
        a = clock(0.084)
        put(effects, t, 0.089 * rng.normal(size=len(a)) * np.exp(-99 * a))
        tone(effects, t, 1270 + 223 * i, 0.57, 0.066, 10, 0.001, 0.21, 1540)
    tone(effects, at["tumble"] + 0.31, 619, 0.58, 0.085, 2, 0.015, 0.46, -862)
    for dt in (1, 1.138):
        tone(effects, at["tumble"] + dt, 122, 0.41, 0.145, 11, 0.004, 0.57, -152)
    for pos in (at["extra"] + 1.08, at["taste"] + 1.43):
        for hz in (847, 1298):
            tone(effects, pos, hz, 0.29, 0.047, 11, 0.001)
    for pos in (at["blush"], at["peek"] + 1.51):
        tone(effects, pos, 362, 0.38, 0.084, 6, 0.003, 0.34, 1446)
        a = clock(0.71)
        put(effects, pos, 0.026 * rng.normal(size=len(a)) * np.exp(-6 * a))
    a = clock(at["hey"] - at["rest"])
    wind = np.convolve(rng.normal(size=len(a)), np.ones(96) / 9.8, "same")
    put(effects, at["rest"], 0.009 * wind * np.sin(pi * a / a[-1]) ** 2)
    # 鈴は打点ひとつ。暗転前に残響まで収める。
    for ratio, amp in ((1, 1), (1.012, 0.61), (1.83, 0.49), (2.64, 0.27), (3.75, 0.13)):
        tone(
            effects,
            at["ring"] + 0.38,
            1492 * ratio,
            2.49,
            0.103 * amp,
            2.3 * ratio,
            0.001,
            0.028,
        )
