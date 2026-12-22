"""第7章。拍は台詞合わせ後の区間に収め、告白の息継ぎも音楽の外に置く。"""

from math import pi, tau

import numpy as np

from compose import SR, clock, note
from keepsake_audio import CHORDS, effect


def score(shots, music, effects, tone, put, rng, opening):
    at = {}
    end = 0
    for s in shots:
        at[s.fx] = end
        end += s.seconds
    at["stop"] = at["cutoff"] + 0.48
    at["lights"] = at["infinity"] + 3.14
    at["finish"] = end - 0.56

    def phrase(first, last, bpm, pattern, mode, amp):
        start = at[first]
        length = at[last] - start
        n = max(1, round(length * bpm / 240))
        bar = length / n
        for i in range(n):
            pos = start + i * bar
            chord = (opening if mode == "return" else CHORDS)[pattern[i % len(pattern)]]
            if mode in ("bright", "friends"):
                for beat, k in enumerate((0, 2, 3, 4, 1, 2, 4, 3)):
                    when = pos + beat * bar / 8
                    tone(
                        music,
                        when,
                        note(chord[k]),
                        0.54,
                        amp * (1.6 if beat % 4 == 0 else 1),
                        6.7,
                        0.008,
                        0.28,
                    )
                    if beat in (2, 6):
                        for key in chord[2:5]:
                            tone(music, when, note(key), 0.19, 0.4 * amp, 9)
                    if beat in (0, 3, 5):
                        tone(
                            music,
                            when,
                            note(chord[4 - beat % 3] + 12),
                            0.61,
                            amp * 0.65,
                            4,
                            0.021,
                            0.09,
                            -4,
                        )
                continue
            for j, key in enumerate(chord):
                freq = note(key)
                if mode == "quiet" and j % 2:
                    continue
                t = clock(bar * 1.38)
                swell = np.sin(pi * t / (bar * 1.38)) ** 1.7
                pad = sum(
                    np.sin(tau * t * freq * d + 0.086 * np.sin(31 * t))
                    for d in (0.998, 1.002)
                )
                put(music, pos, pad * swell * amp * (0.21 if mode != "quiet" else 0.1))
                tone(
                    music,
                    pos + 0.055 * j,
                    freq,
                    bar * 1.32,
                    amp / (1 + 0.13 * j),
                    1.09,
                    0.006,
                    0.34,
                )
            if mode == "return":
                # Same answering notes and syncopation as the opening.
                for j, key in enumerate((chord[-2] + 12, chord[-1], chord[2] + 12)):
                    tone(
                        music,
                        pos + bar * (0.47 + 0.138 * j),
                        note(key),
                        2.3,
                        0.51 * amp,
                        2,
                    )
            if mode in ("sky", "final"):
                for j in range(12):
                    key = chord[(0, 1, 2, 3, 4, 5, 4, 3, 2, 1, 3, 4)[j]]
                    tone(
                        music,
                        pos + j * bar / 12,
                        note(key + 12),
                        1.63,
                        amp * 0.45,
                        3,
                        0.011,
                        0.09,
                    )
                if mode == "final":
                    for j in (0, 2):
                        tone(
                            music,
                            pos + bar * j / 4,
                            note(chord[0] - 12),
                            1.4,
                            amp * 1.1,
                            2,
                            0.04,
                        )
        k = round(at[last] * SR)
        fade = round((0.012 if first == "morning7" else 0.68) * SR)
        music[k - fade : k] *= np.linspace(1, 0, fade)
        music[k:] = 0

    phrase("morning7", "stop", 126, [0, 3, 1, 2, 4, 5, 2, 0], "bright", 0.044)
    music[:SR] *= np.linspace(0, 1, SR)
    phrase("closed", "flicker", 54, [4, 3, 4, 5], "quiet", 0.012)
    phrase("alone", "noodles", 64, [4, 3, 5], "quiet", 0.036)
    phrase("noodles", "notice7", 96, [1, 2, 3, 4], "friends", 0.029)
    phrase("notice7", "ear", 65, [4, 1, 5, 2], "quiet", 0.025)
    phrase("ear", "blackout", 74, [1, 2, 0], "open", 0.034)
    phrase("galaxy", "message7", 77, [0, 1, 4, 3, 1, 2, 0], "sky", 0.044)
    phrase("answer", "tremble", 58, [4, 3, 1, 0, 5, 2], "quiet", 0.017)
    phrase("lights", "bloom7", 77, range(8), "return", 0.064)
    phrase("bloom7", "finish", 99, [1, 2, 3, 4, 5, 2, 0], "final", 0.079)

    def air(a, b, level):
        # Broad gusts shaped with two different moving averages.
        for start in np.arange(a, b, 4):
            t = clock(min(6, b - start))
            noise = rng.normal(size=len(t))
            band = np.convolve(noise, np.ones(68) / 8.24, "same") - np.convolve(
                noise, np.ones(192) / 23, "same"
            )
            env = np.minimum(1, t / 2) * np.minimum(1, (t[-1] - t) / 2)
            put(
                effects,
                start,
                band * level * env * (0.8 + 0.18 * np.sin(t * 4.2 + start)),
            )

    air(0, at["stop"], 0.007)
    air(at["alone"], at["notice7"], 0.004)
    air(at["door7"], at["rise7"], 0.012)
    for anchor, duration, level in (
        ("morning7", at["stop"], 0.009),
        ("alone", 9, 0.003),
        ("galaxy", 6, 0.006),
    ):
        for k in range(round(13 * duration)):
            when = at[anchor] + rng.uniform(0, duration - 0.63)
            tone(
                effects,
                when,
                rng.uniform(179, 483),
                0.59,
                level,
                3,
                0.084,
                0.43,
                rng.uniform(-136, 165),
            )
    t = clock(0.088)
    put(effects, at["stop"], 0.33 * rng.normal(size=t.size) * np.exp(-62 * t))
    tone(effects, at["stop"], 137, 0.13, 0.21, 31, slide=-543)
    for a in [at["erase"] + 0.41 + 0.94 * j for j in range(4)] + [at["flicker"] + 2.26]:
        t = clock(0.59)
        put(
            effects,
            a,
            0.044
            * rng.normal(size=len(t))
            * np.sin(pi * t / 0.59) ** 2
            * np.exp(-5 * t),
        )
        tone(effects, a, 1440, 0.56, 0.063, 6, 0.02, 0.05, -1980)
    for j in range(172):
        tone(
            effects,
            at["sand"] + 0.51 + rng.random() * 2.42,
            rng.uniform(879, 3130),
            0.083,
            0.013,
            39,
        )
    for f in ("run7", "stairs", "closer"):
        for j in range(7 if f != "closer" else 2):
            when = at[f] + 0.19 + j * (0.64 if f == "closer" else 0.28)
            tone(effects, when, 172 + 29 * (j % 2), 0.18, 0.079, 19, 0.004, 0.25, -318)
    tone(effects, at["door7"] + 0.19, 282, 0.34, 0.084, 9, slide=-310)
    for i in range(18):
        tone(
            effects,
            at["galaxy"] + 0.62 + i * 0.205,
            note((74, 81, 84, 89, 93, 96)[i % 6]),
            2.28,
            0.025,
            1.58,
            0.063,
            0.12,
        )
    for _ in range(520):
        t = clock(0.094)
        dt = rng.uniform(-0.64, 4.59)
        put(
            effects,
            at["applause"] + dt,
            0.023
            * rng.normal(size=len(t))
            * np.exp(-49 * t)
            * min(1, (4.59 - dt) / 1.64),
        )
    for f, times in (
        ("bloom7", (0.24, 1.04, 2.36)),
        ("last7", (0.24, 1.04, 2.36, 3.75, 4.44)),
        ("end7", (0.57, 1.51)),
    ):
        for dt in times:
            effect("boom", at[f] + dt, effects, tone, put, rng)
    effects[round(at["bloom7"] * SR) :] *= 0.55
    effects[round((end - 1) * SR) :] *= np.linspace(
        1, 0, len(effects) - round((end - 1) * SR)
    )
