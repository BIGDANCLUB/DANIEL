"""Compile the approved script and current WAVs into one clock, in centiseconds."""

import json
import wave
from itertools import pairwise
from math import gcd
from pathlib import Path

import numpy as np

work = Path(".work")
work.mkdir(exist_ok=True)
source = Path("../audio")
lines = json.loads((source / "lines.json").read_text())
script = Path("../script_v2.md").read_text()
# Emphasis, line break after the literal prefix, and spoken reading.
readings = """おっせぇ - おっせえな
近い - えっちかい
どけ どけって どけって/いってんだよ
きゃーっ - きゃああっ
赤 - ちっあかかよ
話 ちょっと ちょっと/はなしつけてやる
降りろ - おいおりろよ
降りない - おりないおりない
あおられて もしもし、 もしもし/あおられてます
動いてる 車が勝手に くるまがかってに/うごいてる
うそだろ は？… は/うそだろ
待てっ 待て待て まてまて/まてっ
あぁぁ - あああ
ガードレール ガードレールに があどれえるに/あてました
残クレ 俺の… おれの/ざんくれが
ドラレコ あおりも割りこみも、 あおりもわりこみも/どられこにうつってます
両方 事故の件と、 じこのけんと/あおりのけんりょうほううかがいます
両方 りょ、 りょ/りょうほう
返す時 返す時、 かえすとき/どうすんだよ""".splitlines()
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


# The v2.1 addendum assigns these lines outside the original table.
extra = {"6b": "金森", "8b": "水無瀬", "13b": "金森"}
changes = script.split("## v2.1 の変更")[1]
v23 = script.split("## v2.3 の変更")[1]
rows = {}
splits = {}
samples = []
for line, spec in zip(lines, readings, strict=True):
    n = line["n"].lstrip("0")
    title, prefix, kana_text = spec.split()
    text = line["text"]
    person = {"kanamori": "金森", "police": "警察官", "minase": "水無瀬"}[line["who"]]
    if n in ("5", "12"):
        revision = next(x for x in v23.splitlines() if x.startswith(f"- #{n} "))
        assert person in revision and f"「{text}」" in revision
    elif n in extra:
        assert person == extra[n] and f"「{text}」（{line['n']}）" in changes
    else:
        assert next(x for x in script.splitlines() if x.startswith(f"| {n} |")).split(
            "|"
        )[3:5] == [f" {person} ", f" {text} "]
    assert title in text and (prefix == "-" or text.startswith(prefix))
    with wave.open(str(source / line["file"])) as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (24000, 1, 2)
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float) / 32768
    vol = np.sqrt(
        np.mean(np.pad(x, (0, (-len(x)) % 240)).reshape(-1, 240) ** 2, axis=1)
    )
    active = np.flatnonzero(vol > 10 ** (-45 / 20))
    if not len(active):
        raise ValueError(f"#{n} の WAV に声が見つかりません")
    a, b = int(active[0]), int(active[-1]) + 1
    data = np.pad(x[a * 240 : b * 240], (0, max(0, b * 240 - len(x))))
    # Keep every interior pause, including the breaths between shouts in #12.
    v = vol[a:b]
    data[:48] *= np.linspace(0, 1, 48)
    data[-48:] *= np.linspace(1, 0, 48)
    samples.append(data)
    rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / np.percentile(rms, 88)) ** 0.65, 0, 1)
    phon = reading(kana_text.replace("/", ""))
    voiced = v > 10 ** (-45 / 20)
    pos = np.cumsum(voiced) / len(active)
    if line["who"] == "minase":
        # Keep quiet consonants short and shut the lips during actual pauses.
        amp *= np.clip((v - 0.006) / 0.021, 0, 1)
        if n == "5":
            # The loud vowel follows a soft intake of breath and a long pause.
            phon = ["a"]
            amp = np.clip((rms / rms.max() - 0.16) * 1.65, 0, 1) * voiced
    if n in ("12", "16", "17", "17b", "17c", "18"):
        # Find a breath near the break in the text. Short separations between
        # the repeated calls in #12 can be as little as 30 ms.
        first = len(reading(kana_text.split("/")[0]))
        ratio = {"12": 0.5, "17b": 0.31, "17c": 0.45, "18": 0.5}.get(
            n, first / len(phon)
        )
        target = round(len(v) * ratio)
        pauses = [
            int(i + j) // 2 - a
            for i, j in pairwise(active)
            if j - i >= 4 and abs((i + j) / 2 - a - target) <= 0.18 * len(v)
        ]
        splits[n] = min(pauses, key=lambda x: abs(x - target), default=target)
    if prefix != "-":
        text = prefix + "／" + text[len(prefix) :]
    rows[n] = {
        "who": line["who"],
        "caption": text,
        "highlight": title,
        "trim": [a, b],
        "skip": None,
        "mouth": [
            [phon[min(int(p * len(phon)), len(phon) - 1)], round(float(g), 3)]
            for p, g in zip(pos, amp, strict=True)
        ],
    }

assert list(rows) == [
    "1",
    "3",
    "4",
    "5",
    "6b",
    "7",
    "8",
    "8b",
    "9",
    "10",
    "11",
    "12",
    "13b",
    "15",
    "16",
    "17",
    "17b",
    "17c",
    "18",
]
np.savez(work / "voices.npz", *samples)
shots, mouth, cards = [], {}, []
clock = 0


def cut(n, key, duration):
    global clock
    assert duration > 0
    shots.append(
        {
            "n": str(n),
            "name": key[1:],
            "kind": key[0],
            "start": clock / 100,
            "end": (clock + duration) / 100,
        }
    )
    clock += duration


def card(n, name, text, start, end, highlight=""):
    assert end > start and highlight in text
    cards.append(
        {
            "n": str(n),
            "art": name,
            "caption": text,
            "start": start / 100,
            "end": end / 100,
            "highlight": highlight,
        }
    )


def annotated_cut(n, key, duration, name, text):
    card(n, name, text, clock, clock + duration)
    cut(n, key, duration)


def say(n, gap=26, pad=0, hold=0, split=None):
    """Schedule speech and independent, fully visible subtitle pages."""
    row = rows[str(n)]
    t = clock + pad
    frames = row.pop("mouth")
    for j, (v, a) in enumerate(frames):
        mouth[t + j] = [row["who"], v, a]
    end = t + len(frames)
    row.update(n=str(n), start=t / 100, end=end / 100)
    text = row["caption"]
    if split is None:
        card(n, "talk" + str(n), text, t, end + hold, row["highlight"])
    else:
        # Replace the entire page at the recorded pause between clauses.
        first_highlight, second_highlight = split
        pause = max(len(frames) + hold - 250, min(250, splits[str(n)]))
        splits[str(n)] = pause
        left, right = text.split("／")
        if n == "17b":
            right = right.replace("、", "、／", 1)
        card(n, f"talk{n}a", left, t, t + pause, first_highlight)
        card(n, f"talk{n}b", right, t + pause, end + hold, second_highlight)
    return pad + len(frames) + gap


def dialogue(n, keys, splits=(), **options):
    d = say(n, **options)
    edges = [0] + [round(d * r) for r in splits] + [d]
    for k, a, b in zip(keys.split(), edges[:-1], edges[1:], strict=True):
        cut(n, k, b - a)


# Bridge the opening camera change with the same line.
d = say(1, pad=20, gap=30, hold=30)
cut(0, "Irear", 105)
cut(1, "Fanger", d - 105)
cut(2, "Mmirror", 100)
dialogue(3, "Fglance")
dialogue(4, "Icutin", gap=20)
dialogue(5, "Ibrake", gap=23, hold=23)
cut(6, "Wgrade", 70)
dialogue("6b", "Wsignal", gap=0)
annotated_cut(7, "Mneutral", 75, "neutral", "N（ニュートラル）")
dialogue(7, "Wexit", gap=26, hold=16)
annotated_cut(7, "Mfoot", 132, "note", "駐車ブレーキ、かけ忘れ")
dialogue(8, "Iapproach", gap=23)
dialogue("8b", "Mlock Mdial", [0.46], gap=19, hold=10)
dialogue(9, "Fhelp")
dialogue(10, "Ibehind Wempty", [0.5], gap=22)
# The 100 Hz edit, 15 fps preview and 30 fps final share a frame every
# 20 ticks. Fit the pause before #12 (11..30 ticks) to that grid so the
# voice, metal strike, cards and physical contact start at the same instant.
grid = 100 // gcd(100, 15, 30)
end11 = clock + say(11, gap=0)
before_hit = len(rows["12"]["mouth"]) + 18
earliest = end11 + 11 + before_hit
hit = earliest + (-earliest) % grid

# Work back from contact: ten 0.30 s strides, then 0.60 s standing still.
# Keep the run continuous across the switch to the wide shot.
cut(11, "Fturn", hit - 360 - clock)
say(12, pad=hit - before_hit - clock, split=("待て待て", "待てっ"))
cut(12, "Wchase", hit - 120 - clock)
# Stay on the damage through the cry. Borrow time from the phone insert
# first, keeping the ring and the next line clear of the longer voice.
cry = len(rows["13b"]["mouth"])
phone = max(148, cry)
say("13b", pad=hit - clock, hold=min(24, phone - cry))
cut(13, "Himpact", hit + 68 - clock)
card("13b", "hit", "ゴンッ！", hit, clock)
cut(14, "Mcrease", hit + phone - clock)
cut(15, "Mreport", max(65, 238 - phone))
dialogue(15, "Wsafe Fcall", [0.48], gap=27)
dialogue(16, "Wloss", gap=28, split=("俺の", "残クレ"))
# With shorter replacement takes, give the moving patrol car a little
# more time to decelerate. Keep the dialogue gaps and the loop unchanged.
gaps = {"17": 25, "17b": 24, "17c": 26, "18": 53}
loop = 83
remaining = sum(len(rows[n]["mouth"]) + gap for n, gap in gaps.items()) + loop
arrival = max(150, 4500 - clock - remaining)
dialogue(
    17,
    "Mlamp Irearreplay Ifrontreplay Fcalm",
    [0.20, 0.39, 0.59],
    split=("割りこみ", "ドラレコ"),
    gap=gaps["17"],
    hold=gaps["17"] + arrival - 108,
)
# Carry Minase's last subtitle briefly into the approach. Cut on the
# first comma, keeping the officer's gesture continuous across the edit.
cut("17a", "Warrive", arrival)
d = say("17b", split=("事故", "両方"), gap=gaps["17b"])
cut("17b", "Wquestion", splits["17b"])
cut("17b", "Fofficer", d - splits["17b"])
dialogue("17c", "Fstartle", gap=gaps["17c"], hold=14, split=("りょ", "両方"))
# Swap both top cards at the pause in #18. Keep dialogue below them.
d = say(18, split=("返す時", "どうすんだよ"), gap=gaps["18"], hold=gaps["18"])
cut(18, "Wsink", splits["18"])
cut(18, "Ftears", d - splits["18"])
cut(19, "Iloop", loop)
duration = int(np.ceil(clock * 0.15)) / 15
assert 45 <= duration <= 55, duration
shots[-1]["end"] = duration
assert all(round(c["end"] - c["start"], 2) <= 2.5 for c in cards)
assert all(
    a["end"] <= b["start"] or (a["art"], b["art"]) == ("talk13b", "hit")
    for a, b in pairwise(cards)
)
assert all(
    "".join(
        c["caption"]
        for c in cards
        if c["art"].startswith("talk") and c["n"] == l["n"].lstrip("0")
    ).replace("／", "")
    == l["text"]
    for l in lines
)
stats = {
    "duration": duration,
    "cuts": len(shots),
    "close": sum(s["kind"] in "FM" for s in shots),
    "mean": duration / len(shots),
    "voice": sum(len(x) for x in samples) / 24000,
}
for path, obj in [
    ("timing", list(rows.values())),
    ("shots", shots),
    ("captions", cards),
    ("stats", stats),
    (".work/mouth", mouth),
]:
    Path(path + ".json").write_text(
        json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    )
print(stats)
