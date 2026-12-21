"""WAV analysis, script validation and edit decisions. Times are in 10 ms units."""

import json
import re
import wave
from itertools import pairwise
from pathlib import Path

import numpy as np

work = Path(".work")
work.mkdir(exist_ok=True)
source = Path("../audio")
script = Path("../script_v2.md").read_text()
lines = json.loads((source / "lines.json").read_text())
readings = """近すぎ うしろのくるまちかすぎ
どいて おっそはやくどいてよ
ちんたら ちんたらはしってんじゃないよ
きゃっ きゃっ
降りなさい ちょっとおりなさいよ
ロック どあろっく
子供 こっちはこどもがのってんのに
危ない あぶないうんてんしないでよ
私 えわたし
止められ くるまをとめられました
あおば公園 あおばこうえんのまえです
おまわりさん おまわりさん
子供 こっちはこどもがのってんの
向こう わるいのはむこう
映像 えいぞうみせてもらえますか
止まってます まえにはいってとまってますね
どうして どうしてとまったんですか
泣いたら はこどもがないたらどうすんの
トロい だいたいあのこがとろいから
理由 あのとまったりゆうを
聞いてんの きいてんの
子供 こっちはこどもが""".splitlines()
kana = dict(
    zip(
        "あいうえおかきくけこがぎぐげごさしすせそざじずぜぞたちつてとだぢづでどなにぬねのはひふへほばびぶべぼぱぴぷぺぽまみむめもらりるれろやゆよわんっ",
        "aiueo" * 13 + "auoann",
        strict=True,
    )
)


def reading(s):
    r = []
    for c in s:
        if c in "ゃゅょ":
            r[-1] = {"ゃ": "a", "ゅ": "u", "ょ": "o"}[c]
        else:
            r.append(kana.get(c, "o") if c == "を" else kana[c])
    return r


def read(line):
    with wave.open(str(source / line["file"])) as wav:
        assert (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (
            24000,
            1,
            2,
        )
        x = np.frombuffer(wav.readframes(wav.getnframes()), "<i2")
        assert abs(len(x) / 24000 - line["sec"]) < 0.011
        return x


def write(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def table(section):
    return {
        idx: (person, text)
        for idx, _, person, text in re.findall(
            r"^\| ([0-9]+[①②③a-z]?) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$",
            section,
            re.MULTILINE,
        )
    }


dialogue = table(script)


def label(n):
    return n.translate(str.maketrans("ab", "①②"))


samples = []
rows = {}
for line, spec in zip(lines, readings, strict=True):
    n = line["n"].lstrip("0")
    word, kana_text = spec.split()
    who = line["who"]
    person = {"kirara": "キララ", "minase": "水無瀬", "police": "警察官"}[who]
    text = line["text"]
    assert dialogue[label(n)] == (person, text), n
    assert word in text
    x = read(line).astype(float) / 32768
    x = np.pad(x, (0, (-len(x)) % 240))
    power = np.sqrt(np.mean(x.reshape(-1, 240) ** 2, axis=1))
    live = np.flatnonzero(power > 10 ** (-45 / 20))
    a, b = int(live[0]), int(live[-1]) + 1
    data = x[a * 240 : b * 240].copy()
    data[:48] *= np.linspace(0, 1, 48)
    data[-48:] *= np.linspace(1, 0, 48)
    samples.append(data)
    v = power[a:b]
    rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / np.percentile(rms, 88)) ** 0.65, 0, 1) * np.clip(
        (v - 0.0057) / 0.016, 0, 1
    )
    phon = reading(kana_text.replace("/", ""))
    pos = np.cumsum(v > 0.0057) / max(1, np.sum(v > 0.0057))
    rows[n] = {
        "who": who,
        "file": line["file"],
        "text": text,
        "highlight": word,
        "trim": [a, b],
        "length": b - a,
        "mouth": [
            [phon[min(int(p * len(phon)), len(phon) - 1)], round(float(g), 3)]
            for p, g in zip(pos, amp)
        ],
    }
np.savez(work / "voices.npz", *samples)
# Durations of the six visual beats in hundredths. Each entry below is a
# camera cut, its relative time and the action's interval on the aori3d clock.
notes = {"3": 226, "5": 262, "12": 184, "13": 259, "17a": 220, "17b": 246}
layout = {
    "1": [("mirror", 0, 0, 1.82), ("uneasy", 0.59, 1.82, 2.05)],
    "2": [
        ("wheel", 0, 2.05, 2.13),
        ("impatient", 0.22, 2.13, 2.39),
        ("family", 0.62, 2.39, 2.63),
    ],
    "3": [("rear", 0, 2.63, 4.12), ("pass", 0.65, 4.12, 5.55)],
    "4": [("beside", 0, 5.55, 6.36), ("glare", 0.38, 6.36, 7.35)],
    "5": [("merge", 0, 7.35, 9.18), ("brake", 0.49, 9.18, 10.51)],
    "6": [("flinch", 0, 10.51, 10.99), ("gap", 0.51, 10.99, 11.62)],
    "7": [
        ("exit", 0, 11.82, 13.65),
        ("round", 0.45, 15.6, 17.8),
        ("stride", 0.69, 19.63, 21.52),
    ],
    "8": [("check", 0, 21.52, 21.75), ("lock", 0.49, 21.75, 22.02)],
    "9a": [("accuse", 0, 22.02, 22.5), ("finger", 0.48, 22.5, 22.87)],
    "9b": [("pane", 0, 22.87, 23.26)],
    "10": [("me", 0, 23.26, 23.64)],
    "11a": [("call", 0, 23.64, 23.97), ("report", 0.57, 23.97, 24.19)],
    "11b": [("park", 0, 24.19, 24.48)],
    "12": [("rec", 0, 24.48, 24.96)],
    "13": [
        ("patrol", 0, 25.17, 26.69),
        ("walk", 0.4, 27.18, 29.13),
        ("watch", 0.74, 29.13, 30.12),
    ],
    "14a": [("rush", 0, 30.12, 30.6)],
    "14b": [("wagon", 0, 30.6, 31.31), ("defend", 0.52, 31.31, 31.92)],
    "15": [("blame", 0, 31.92, 32.6)],
    "16": [("ask", 0, 32.6, 33.29), ("nod", 0.63, 33.29, 34.25)],
    "17a": [("rearRecord", 0, 0.24, 5.43)],
    "17b": [("frontRecord", 0, 7.69, 11.45)],
    "18a": [("turn", 0, 35, 35.99), ("fact", 0.43, 35.99, 37.51)],
    "18b": [("why", 0, 37.51, 38.57), ("pen", 0.68, 38.57, 39.29)],
    "19": [
        ("fold", 0, 39.29, 40.39),
        ("snub", 0.47, 40.39, 41.35),
        ("asleep", 0.78, 41.35, 41.85),
    ],
    "20": [("point", 0, 41.85, 43.04), ("freeze", 0.67, 43.04, 43.72)],
    "21": [("sigh", 0, 43.72, 44.56), ("retry", 0.4, 44.56, 46.03)],
    "22a": [("interrupt", 0, 46.03, 46.9)],
    "22b": [("look", 0, 46.9, 47.7), ("wide", 0.31, 47.7, 48.86)],
    "24": [("loop", 0, 0, 0.01)],
}
# Only line wraps, no delayed text.
wraps = {
    "1": 5,
    "2": 4,
    "4": 8,
    "7": 5,
    "9a": 7,
    "9b": 3,
    "11a": 2,
    "11b": 5,
    "14b": 7,
    "16": 3,
    "18a": 6,
    "18b": 4,
    "19": 5,
    "20": 5,
    "21": 3,
}
assert list(rows) == [i for i in layout if i not in notes and i != "24"]
cursor = 0
shots = []
cards = []
timing = []
mouth = {}
for n, parts in layout.items():
    base = cursor
    if n in rows:
        row = rows[n]
        start = cursor + (20 if n == "1" else 13 if n == "7" else 10)
        end = start + row["length"]
        cursor = end + (11 if n == "21" else 14)
        if n == "22b":
            cursor = end + 96
        timing.append(
            dict(
                n=n,
                start=start / 100,
                end=end / 100,
                **{k: row[k] for k in ["trim", "who", "file", "text"]}
            )
        )
        mouth.update({start + j: [row["who"], *v] for j, v in enumerate(row["mouth"])})
        text = row["text"]
        if n in wraps:
            j = wraps[n]
            text = text[:j] + "／" + text[j:]
        cards.append(
            dict(
                n=n,
                art="talk" + n,
                caption=text,
                highlight=row["highlight"],
                start=start / 100,
                end=min(start + 244, end + (61 if n == "22b" else 11)) / 100,
            )
        )
    elif n in notes:
        cursor += notes[n]
        who, text = dialogue[label(n)]
        assert who == "札"
        a = base + max(2, (notes[n] - 244) // 2)
        cards.append(
            dict(
                n=n,
                art="note" + n,
                caption=text,
                start=a / 100,
                end=min(cursor - 2, a + 244) / 100,
            )
        )
    else:
        cursor = round((cursor + 40) / 20) * 20

    def when(f):
        return round(base + (cursor - base) * f) / 100

    for (name, r, f, g), (_, e, *_) in pairwise(parts + [("", 1)]):
        shots.append(dict(n=n, name=name, start=when(r), end=when(e), src=[f, g]))
assert dialogue["23"] == ("札", "答えは返ってこない…")
print(cursor / 100, len(shots))
assert 5000 <= cursor <= 5900
for p, obj in [
    ("timing", timing),
    ("captions", cards),
    ("shots", shots),
    (".work/mouth", mouth),
]:
    write(p + ".json", obj)
