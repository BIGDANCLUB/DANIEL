"""Compile the approved script and current WAVs into one clock, in centiseconds."""

import json
import wave
from itertools import pairwise
from pathlib import Path

import numpy as np

work = Path(".work")
work.mkdir(exist_ok=True)
source = Path("../audio")
lines = json.loads((source / "lines.json").read_text())
script = Path("../script_v2.md").read_text()
# Emphasis, line break after the literal prefix, and spoken reading.
readings = """合流？ ごうりゅう/いれるかよ
入れて いれてもらえるかな
入れねぇ いれねえよ
詰める えっそこつめるの
行けねぇ ほらいけねえだろ
うわっ うわっ
ひっ ひっ
前 まえみてました
見てません みみてませんでした
追突 ついとつしました
また傷 うそだろ/またきずが
修理代 こうきゅうしゃのしゅうりだい/いくらすんだよ
ありがとう ありがとうございます
交互 いちだいずつこうごにね
車間 しゃかんつめすぎでしたね
入れたく いれたくなかっただけで
よそ見 よそみもきけんです
車間 しゃかんあけときゃ""".splitlines()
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
            r.append(kana[c])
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


samples = []
rows = {}
for line, spec in zip(lines, readings, strict=True):
    n = int(line["n"]) if line["n"].isdigit() else line["n"]
    word, kana_text = spec.split()
    who = line["who"]
    person = {"kanamori": "金森", "minase": "水無瀬", "police": "警察官", "kowamote": "こわもての男"}[who]
    text = line["text"]
    if n == "15b":
        assert who == "kanamori" and f"「{text}」" in script.split("## v2.2")[1]
    else:
        assert next(x for x in script.splitlines() if x.startswith(f"| {n} |")).split("|")[
            3:5
        ] == [f" {person} ", f" {text} "]
    assert word in text
    x = read(line).astype(float) / 32768
    x = np.pad(x, (0, (-len(x)) % 240))
    power = np.sqrt(np.mean(x.reshape(-1, 240) ** 2, axis=1))
    live = np.flatnonzero(power > 10 ** (-45 / 20))
    a, b = int(live[0]), int(live[-1]) + 1
    if n in (4, "15b"):
        # Retain the entire new take, including its quiet release.
        a, b = 0, len(power)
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
    # Both bursts of breath in 「ひっ…」 use the same vowel. The stop
    # is already captured by the WAV envelope and has no duration of its own.
    if n == "13a":
        phon = reading("ひ")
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
    if b - a > 246:
        ratio = {1: 0.57, 15: 0.48, "15b": 0.5}[n]
        target = int((b - a) * ratio)
        pauses = [
            int(i + j) // 2 - a
            for i, j in pairwise(live)
            if j - i >= 4 and abs((i + j) / 2 - a - target) < 0.11 * (b - a)
        ]
        rows[n]["split"] = min(pauses, key=lambda x: abs(x - target), default=target)
np.savez(work / "voices.npz", *samples)
assert list(rows) == [1, 2, 4, 5, 6, 9, "13a", "13b", "13c", 14, 15, "15b", 16, 17, 19, 20, 21, 22]
notes = {
    3: ("渋滞時は先頭で／1台ずつ交互に（ファスナー合流）", 269),
    7: ("前の車が停止", 159),
    8: ("ゴツッ", 114),
    10: ("後ろに知らせる", 212),
    11: ("広い路肩に退避", 221),
    12: ("後方に三角表示板", 177),
    13: ("全員、柵の外へ", 301),
}
scenes = [
    "above",
    "check",
    "zip",
    "close",
    "surprise",
    "grin",
    "stop",
    "impact",
    "shock",
    "warn",
    "park",
    "triangle",
    "exit",
    "stare",
    "question",
    "attention",
    "call",
    "dent",
    "scratch",
    "recheck",
    "pass",
    "cop",
    "excuse",
    "firm",
    "drop",
    "loop",
]
inserts = {
    5: [("slow", 0.78)],
    6: [("smirk", 0.55)],
    10: [("flash", 0.48)],
    13: [("safe", 0.71)],
    "13a": [("flinch", 0.57)],
    "13c": [("confess", 0.48)],
    14: [("phone", 0.4)],
    15: [("scuff", 0.21), ("loss", 0.43), ("despair", 0.72)],
    "15b": [("pale", 0.33)],
    16: [("merge", 0.32)],
    17: [("shoulder", 0.61)],
    22: [("regret", 0.42)],
}
shots, cards, timing, mouth = [], [], [], {}


def card(n, art, cap, a, b, highlight=""):
    assert b - a <= 246, (n, b - a)
    cards.append(
        {
            "n": n,
            "art": art,
            "caption": cap,
            "start": a / 100,
            "end": b / 100,
            "highlight": highlight,
        }
    )


cursor = 0
order = [*range(1, 14), "13a", "13b", "13c", 14, 15, "15b", 16, 17, *range(19, 24)]
for n, name in zip(order, scenes, strict=True):
    start = cursor
    if n in rows:
        row = rows[n]
        a = start + ({1: 20, 4: 15, 9: 0, "13a": 83, 14: 13, 16: 15}.get(n, 11))
        b = a + row["length"]
        cursor = b + (12 if n != 22 else 6)
        timing.append(
            {
                "n": n,
                "who": row["who"],
                "text": row["text"],
                "trim": row["trim"],
                "start": a / 100,
                "end": b / 100,
                "file": row["file"],
            }
        )
        mouth.update(
            {a + i: [row["who"], k, g] for i, (k, g) in enumerate(row["mouth"])}
        )
        cap = row["text"]
        if "split" in row:
            prefix = {1: "合流？", 15: "ウソだろ、", "15b": "高級車の修理代、"}[n]
            assert cap.startswith(prefix)
            cut = a + row["split"]
            card(n, f"talk{n}a", prefix, a, cut, row["highlight"])
            card(n, f"talk{n}b", cap[len(prefix) :], cut, b + 5, row["highlight"])
        else:
            card(n, f"talk{n}", cap, a, min(cursor, b + 6, a + 246), row["highlight"])
    elif n in notes:
        cap, length = notes[n]
        cursor += length
        show = start + (51 if n == 13 else 8)
        if n == 8:
            show = round((start + 54) / 20) * 20
            cursor = show + 56
        card(n, "note" + str(n), cap, show, min(show + 246, cursor - 4))
    else:
        cursor = round((cursor + 94) / 20) * 20
    keys = [(name, 0)] + inserts.get(n, []) + [("", 1)]

    def when(r, start=start, cursor=cursor):
        return round(start + r * (cursor - start)) / 100

    for (k, x), (_, y) in pairwise(keys):
        shots.append(
            {
                "n": n,
                "name": k,
                "start": when(x),
                "end": when(y),
                "sceneStart": start / 100,
                "sceneEnd": cursor / 100,
            }
        )
assert 5000 <= cursor <= 5900, cursor
for p, o in [
    ("timing", timing),
    ("captions", cards),
    ("shots", shots),
    (".work/mouth", mouth),
]:
    write(p + ".json", o)
print(cursor / 100, len(shots), [(x["n"], x["start"], x["end"]) for x in timing])
