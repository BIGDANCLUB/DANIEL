"""Compile the approved script and current WAVs into one clock, in centiseconds."""

from pathlib import Path
import json, wave
import numpy as np

work = Path(".work")
work.mkdir(exist_ok=True)
source = Path("../audio")
lines = json.loads((source / "lines.json").read_text())
script = Path("../script_v3.md").read_text()
# Emphasis, line break after the literal prefix, and spoken reading.
readings = """全然 チッ、 ちっ/ぜんぜんすすまねえ
ゴルフ ゴルフ、 ごるふ/おくれちまう
路肩 路肩、 ろかた/あいてんじゃん
路肩 えっ、そこ えっそこ/ろかたですよ
お先 - じゃおさきい
待って - まってられるかよ
落ちてる げっ、なんか げっなんか/おちてる
入れて ちょっと ちょっと/いれてくれよ
入れ また また/はいれねえのかよ
よけられる これ、 これ/よけられるだろ
パンク パンク… ぱんく/うそだろ
おけが - おけがわ
路肩 路肩を ろかたお/はしっていましたね
破片 破片を はへんお/よけただけっす
見てました その前から、 そのまえから/みてましたよ
反則金 こちら、 こちら/はんそくきんのしょるいです
はい - はい
路肩 あ、さっきの あさっきの/ろかたのくるま
反則金 遅刻だし、 ちこくだし/はんそくきんまで""".splitlines()
kana = dict(
    zip(
        "あいうえおかきくけこがぎぐげごさしすせそざじずぜぞたちつてとだぢづでどなにぬねのはひふへほばびぶべぼぱぴぷぺぽまみむめもらりるれろやゆよわんっ",
        "aiueo" * 13 + "auoann",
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


# One or more cameras per row, with split positions expressed as fractions.
layout = {
    "0": "Hjam",
    "1": "Fdelay Mearly",
    "2": "Mgolf",
    "3": "Fscheme",
    "4": "Hcross",
    "5": "Ipass Fshock",
    "6": "Fsmirk",
    "7": "Wrun",
    "8": "Iglass Mmetal",
    "9": "Fmirror Wright",
    "10": "Wqueue",
    "11": "Wnext Fgrip",
    "12": "Mmiddle Hhold",
    "13": "Fchoose",
    "14": "Wtight",
    "15": "Mhit",
    "16": "Fjolt",
    "17": "Wstop Wsignal Wcall",
    "18": "Warrive Wwalk",
    "19": "Fstern",
    "20": "Wexcuse",
    "21": "Hreplay Wwitness",
    "22": "Wgive",
    "23": "Wslump",
    "24": "Imoving Iside",
    "25": "Wcheck Mlate Mpaper Ftears",
    "札": "Hresult",
    "26": "Hloop",
}
fractions = {
    "1": [0.54],
    "5": [0.54],
    "8": [0.62],
    "9": [0.44],
    "11": [0.42],
    "12": [0.35],
    "17": [0.52, 0.75],
    "21": [0.44],
    "24": [0.56],
    "25": [0.28, 0.49, 0.69],
}
beats = {
    "0": 141,
    "4": 151,
    "10": 136,
    "12": 195,
    "14": 143,
    "15": 95,
    "17": 492,
    "26": 89,
}
rows = {}
samples = []
for line, spec in zip(lines, readings, strict=True):
    n = line["n"].lstrip("0")
    title, prefix, kana_text = spec.split()
    text = line["text"]
    person = {"kanamori": "金森", "police": "警察官", "minase": "水無瀬"}[line["who"]]
    assert next(x for x in script.splitlines() if x.startswith(f"| {n} |")).split("|")[
        3:5
    ] == [f" {person} ", f" {text} "]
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
    v = vol[a:b]
    data = np.pad(x[a * 240 : b * 240], (0, max(0, b * 240 - len(x))))
    data[:48] *= np.linspace(0, 1, 48)
    data[-48:] *= np.linspace(1, 0, 48)
    samples.append(data)
    rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / np.percentile(rms, 88)) ** 0.65, 0, 1)
    phon = reading(kana_text.replace("/", ""))
    pos = np.cumsum(v > 10 ** (-45 / 20)) / len(active)
    reveal = None
    if prefix != "-":
        target = len(reading(kana_text.split("/")[0])) / len(phon)
        # Prefer the nearest breath if there is a pause between clauses.
        ix = np.arange(len(v))
        score = np.abs(pos - target) + 0.13 * amp + 0.18 * abs(ix / len(ix) - target)
        reveal = int(np.clip(np.argmin(score), len(v) * 0.18, len(v) * 0.71))
        text = prefix + "／" + text[len(prefix) :]
    rows[n] = dict(
        who=line["who"],
        caption=text,
        highlight=title,
        trim=[a, b],
        temporary=line.get(
            "temporary", line.get("model") == "gemini-2.5-pro-preview-tts"
        ),
        reveal=reveal,
        mouth=[
            [phon[min(int(p * len(phon)), len(phon) - 1)], round(float(g), 3)]
            for p, g in zip(pos, amp)
        ],
    )
assert list(rows) == [k for k in layout if k not in beats and k != "札"]
# Longer takes can borrow time from pauses and action without stretching a WAV.
pads = {"1": 10, "5": 10, "9": 7, "16": 6, "18": 111}
gaps = dict.fromkeys(rows, 21)
gaps.update({"19": 13, "20": 12, "21": 16, "23": 28})
beats["札"] = 350
excess = (
    sum(len(r["mouth"]) for r in rows.values())
    + sum(pads.values())
    + sum(gaps.values())
    + sum(beats.values())
    - 5900
)
for group, floors in [
    (gaps, dict.fromkeys(rows, 10)),
    (
        beats,
        {
            "0": 77,
            "4": 103,
            "10": 90,
            "12": 148,
            "14": 98,
            "15": 69,
            "17": 382,
            "札": 284,
            "26": 53,
        },
    ),
    (pads, {"1": 4, "5": 4, "9": 0, "16": 0, "18": 83}),
]:
    while excess > 0 and any(group[k] > low for k, low in floors.items()):
        for k, low in floors.items():
            if group[k] > low and excess > 0:
                group[k] -= 1
                excess -= 1
if excess > 0:
    raise ValueError(f"声をそのまま使うと59秒を{excess / 100:.2f}秒超えます")
np.savez(work / "voices.npz", *samples)
shots = []
clock = 0
mouth = {}


def scene(n, d):
    global clock
    edges = [clock] + [clock + round(d * k) for k in fractions.get(n, [])] + [clock + d]
    for name, a, b in zip(layout[n].split(), edges[:-1], edges[1:], strict=True):
        shots.append(dict(n=n, name=name[1:], kind=name[0], start=a / 100, end=b / 100))
    clock += d


for n in list(layout)[:-2]:
    if n in beats:
        scene(n, beats[n])
        continue
    row = rows[n]
    pad = pads.get(n, 0)
    gap = gaps[n]
    if n == "18":
        fractions[n] = [
            1 - (len(row["mouth"]) + gap + 10) / (pad + len(row["mouth"]) + gap)
        ]
    t = clock + pad
    frames = row.pop("mouth")
    for j, (v, a) in enumerate(frames):
        mouth[t + j] = [row["who"], v, a]
    if row["reveal"] is not None:
        row["reveal"] = (row["reveal"] + t) / 100
    row.update(n=n, start=t / 100, end=(t + len(frames)) / 100)
    scene(n, pad + len(frames) + gap)
# Readable end cards also absorb minor differences between alternate takes.
scene("札", max(beats["札"], 4550 - clock - beats["26"]))
scene("26", beats["26"])
duration = int(np.ceil(clock * 0.15)) / 15
assert 45 <= duration <= 59, duration
shots[-1]["end"] = duration
stats = dict(
    duration=duration,
    cuts=len(shots),
    close=sum(s["kind"] in "FM" for s in shots),
    mean=duration / len(shots),
    temporary=[n for n, r in rows.items() if r["temporary"]],
)
for path, obj in [
    ("timing", list(rows.values())),
    ("shots", shots),
    ("stats", stats),
    (".work/mouth", mouth),
]:
    Path(path + ".json").write_text(
        json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    )
print(stats)
