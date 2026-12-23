"""Edit on the WAV sample clock. Keep the two inserts independent of speech."""

import json
import re
import subprocess
from pathlib import Path

import numpy as np

R = 24000
work = Path(".work")
work.mkdir(exist_ok=True)
source = Path("../audio")
script = Path("../script_v2.md").read_text()
raw = json.loads((source / "lines.json").read_text())
table = {
    n: (speaker, text)
    for n, speaker, text in re.findall(
        r"^\| (\d+[a-z]?) \| [^|]+ \| ([^|]+) \| ([^|]+) \|$", script, re.MULTILINE
    )
}
records = {str(row["n"]).lstrip("0"): row for row in raw}
assert len(raw) == len(records) == 26


def save(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


# Highlight, kana for vowel weights, optional line break after character k.
readings = """並んで ならんでられるかよ
すごい列 でぐちすごいれつ
焼肉 やきにくのよやくがあんだよ 6
お先 おさきい
並ばない えっならばないの
入れて このへんでいれてもらお
入れて おおいいれてえ
はぁ はあ
はぁ はあ
はぁ はあ
1台 ちっいちだいくらいいいだろ 8
はぁ はあ
入れねぇ なんではいれねえんだよ
まぶし うわっまぶしっ
今入る まてっていまはいるから 5
危ない ほんせんでとまったらあぶない 9
行く わかったいくいくって 5
出口 あっでぐち
戻れねぇ うそだろもどれねえ
12キロ えっじゅうにきろ
出られた やっとでられたあ
店 みせみえてんのに
もう時間 よやくもうじかんだ
並んどきゃ ならんどきゃよかった""".splitlines()
ids = [n for n in table if n not in ("13", "19", "26")]
specs = dict(zip(ids, readings, strict=True))
kana = dict(
    zip(
        "あいうえおかきくけこがぎぐげごさしすせそざじずぜぞたちつてとだぢづでどなにぬねのはひふへほばびぶべぼぱぴぷぺぽまみむめもらりるれろやゆよわんっ",
        "aiueo" * 13 + "auoann",
        strict=True,
    )
)


def phone(reading):
    out = []
    for c in reading:
        if c in "ゃゅょ":
            out[-1] = {"ゃ": "a", "ゅ": "u", "ょ": "o"}[c]
        else:
            out.append(kana[c])
    return out


# name, relative edit length, start and end on exit3d's road clock.
cuts = {
    "1": [("opening", 57, 0.72, 1.75), ("tail", 43, 1.75, 2.55)],
    "2": [("mint", 39, 2.55, 3.1), ("minase", 61, 3.1, 3.98)],
    "3": [("front", 43, 3.98, 4.4), ("grip", 27, 4.4, 4.62), ("watch", 30, 4.62, 4.9)],
    "4": [("fly", 100, 4.9, 5.59)],
    "5": [("window", 46, 5.60, 6.38), ("notice", 54, 6.38, 7.1)],
    "6": [("brakes", 56, 7.1, 9.3), ("amber", 44, 11.67, 12.87)],
    "7": [("plead", 75, 13.2, 14.69), ("sedanMirror", 25, 13.07, 13.75)],
    "8": [("mob1", 1, 14.16, 15.11)],
    "9": [("mob2", 1, 15.72, 16.81)],
    "10": [("mob3", 1, 14.61, 15.53)],
    "11": [
        ("temper", 42, 18.52, 19.34),
        ("leftMirror", 24, 19.34, 19.79),
        ("creep", 34, 19.79, 20.52),
    ],
    "12": [
        ("blink1", 33, 20.29, 20.67),
        ("blink2", 31, 20.67, 21.02),
        ("blink3", 36, 21.02, 21.53),
    ],
    "12b": [("roll", 59, 21.84, 24.1), ("rage", 41, 24.1, 25.07)],
    "13": [
        ("wheelStop", 19, 25.07, 25.98),
        ("stop", 35, 25.98, 26.71),
        ("delay", 21, 26.71, 27.33),
        ("approach", 25, 27.33, 28.42),
    ],
    "14": [
        ("flashA", 26, 28.32, 28.625),
        ("mirror", 19, 28.625, 28.765),
        ("squint", 55, 28.765, 29.04),
    ],
    "15": [
        ("cab", 31, 29.04, 29.56),
        ("flashB", 16, 29.56, 29.89),
        ("lineStop", 22, 30.68, 31.84),
        ("panic", 31, 31.84, 32.22),
    ],
    "16": [
        ("worried", 48, 30.01, 30.65),
        ("warning", 34, 30.65, 31.33),
        ("flashC", 18, 30.5, 30.92),
    ],
    "17": [
        ("flashD", 13, 31.28, 31.65),
        ("flashE", 13, 32.04, 32.39),
        ("flashF", 13, 32.77, 33.10),
        ("flashG", 13, 33.51, 33.85),
        ("frantic", 22, 33.85, 34.65),
        ("hazards", 26, 34.69, 35.35),
    ],
    "18": [
        ("stopped", 25, 35.92, 36.19),
        ("go", 37, 36.19, 38.18),
        ("miss", 38, 38.19, 39.58),
    ],
    "19": [
        ("leave", 32, 39.82, 41.38),
        ("fork", 40, 41.38, 42.98),
        ("ramp", 28, 42.98, 43.59),
    ],
    "20": [("shock", 45, 43.59, 44.31), ("despair", 55, 44.31, 45.31)],
    "21": [("distance", 42, 84.24, 84.59), ("twelve", 58, 84.64, 84.83)],
    "22": [("mintExit", 50, 75.38, 76.5), ("relief", 50, 78.15, 79.2)],
    "23": [("shop", 54, 88.55, 89.12), ("passShop", 46, 89.124, 89.85)],
    "24": [
        ("later", 34, 91.59, 92.42),
        ("regret", 37, 92.42, 93.23),
        ("tears", 29, 93.23, 93.87),
    ],
    "25": [("lonely", 38, 93.87, 94.82), ("alone", 62, 94.82, 96.98)],
    "26": [("opening", 1, 0, 0.72)],
}
shots = []
captions = []
voices = []
mouth = {}
arrays = {}


def shot(n, start, end):
    entries = cuts[n]
    total = sum(e[1] for e in entries)
    j = 0
    for name, length, a, b in entries:
        tick = lambda k: round(start + (end - start) * k / total, 5)
        shots.append(
            {
                "n": n,
                "name": name,
                "start": tick(j),
                "end": tick(j + length),
                "src": [a, b],
            }
        )
        j += length


def cap(n, a, b, art, text, highlight=""):
    assert 0 < b - a <= 2.467, (n, a, b)
    captions.append(
        {
            "n": n,
            "start": round(a, 5),
            "end": round(b, 5),
            "art": art,
            "caption": text,
            "highlight": highlight,
        }
    )


def audio(n, key, start, reading):
    spec = records[key]
    who = spec["who"]
    assert spec["text"] == table[n][1].split("（")[0], key
    speaker = {
        "kanamori": "金森",
        "minase": "水無瀬",
        "mob1": "モブ1",
        "mob2": "モブ2",
        "mob3": "モブ3",
    }[who]
    assert speaker in table[n][0] or (
        n == "12" and who == "mob" + str("acd".index(key[-1]) + 1)
    )
    wav = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(source / spec["file"]),
            "-ar",
            str(R),
            "-ac",
            "1",
            "-f",
            "s16le",
            "-",
        ]
    )
    x = np.frombuffer(wav, "<i2") / 32768.0
    samples = len(x)
    padded = np.pad(x, (0, -samples % 240))
    power = np.sqrt(np.mean(padded.reshape(-1, 240) ** 2, axis=1))
    live = np.flatnonzero(power > min(0.004, 0.035 * power.max()))
    a, b = int(live[0]), int(live[-1]) + 1
    v = power[a:b]
    x = padded[a * 240 : b * 240].copy()
    x[:36] *= np.linspace(0, 1, 36)
    x[-36:] *= np.linspace(1, 0, 36)
    arrays[key] = x
    end = round(start + len(x) / R, 4)
    voices.append(
        {
            "n": key,
            "group": n,
            "who": who,
            "file": spec["file"],
            "text": spec["text"],
            "start": start,
            "end": end,
            "rawSeconds": round(samples / R, 6),
            "trim10ms": [a, b],
        }
    )
    vowels = phone(reading)
    ref = np.percentile(v, 86)
    rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / ref) ** 0.62, 0, 1) * np.clip((v / ref - 0.037) * 10, 0, 1)
    pos = np.cumsum(v > ref * 0.06)
    pos = pos / max(1, pos[-1])
    mouth[key] = [
        [vowels[min(len(vowels) - 1, int(p * len(vowels)))], round(float(g), 3)]
        for g, p in zip(amp, pos)
    ]
    return end


t = 0.2
for n in ids:
    if n in ("14", "20"):
        card = "13" if n == "14" else "19"
        # Each insert has an action lead-in and a reaction after the card.
        duration = 3.64 if card == "13" else 3.48
        shot(card, t, t + duration)
        cap(card, t + 0.49, t + 2.89, "note" + card, table[card][1])
        t = round(t + duration, 4)
    word, reading, *br = specs[n].split()
    txt = table[n][1].split("（")[0]
    assert word in txt
    if br:
        j = int(br[0])
        txt = txt[:j] + "／" + txt[j:]
    keys = [("12a", 0), ("12c", 0.28), ("12d", 0.58)] if n == "12" else [(n, 0)]
    end = max(audio(n, k, round(t + delay, 4), reading) for k, delay in keys)
    gap = 0.15 if n in ("8", "9", "10", "12") else 0.14
    next_t = round(end + gap, 4)
    cap(
        n,
        t,
        min(end + (0.116 if n == "25" else 0.028), t + 2.46),
        "talk" + n,
        txt,
        word,
    )
    if n == "21":
        cap(n, t, end + 0.06, "note21", "次の出口まで12km")
    if n == "25":
        cap(
            n,
            t,
            min(end + 0.116, t + 2.46),
            "result",
            "並ばず出口を通過 → 次の出口まで12km",
        )
        next_t = round(end + 0.116, 4)
    shot(n, 0 if n == "1" else t, next_t)
    t = next_t
# Both output rates share the same final edit point. Avoid rounding a
# repeating decimal up to an extra frame when #21 is replaced.
duration = round((end + 1.04) * 15) / 15
shot("26", t, duration)
shots[-1]["end"] = duration
assert set(records) == set(arrays)
assert 50 <= shots[-1]["end"] <= 59, shots[-1]
for c in shots:
    assert 0 < c["end"] - c["start"] < 2
save("shots.json", shots)
save("timing.json", voices)
save("captions.json", captions)
save(work / "mouth.json", mouth)
np.savez(work / "voices.npz", **arrays)
print(len(shots), "cuts", shots[-1]["end"], "seconds")
