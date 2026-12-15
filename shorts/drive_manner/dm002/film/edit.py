"""Compile the approved script and current WAVs into one clock, in centiseconds."""

from pathlib import Path
import json, wave
import numpy as np

work = Path(".work")
work.mkdir(exist_ok=True)
source = Path("../audio")
lines = json.loads((source / "lines.json").read_text())
script = Path("../script_v2.md").read_text()
# Emphasis, line break after the literal prefix, and spoken reading.
readings = """全然 チッ、 ちっ/ぜんぜんすすまねえ
ゴルフ ゴルフ、 ごるふ/おくれちまう
路肩 路肩、 ろかた/あいてんじゃん
路肩 えっ、そこ えっそこ/ろかたですよ
お先 - じゃおさきい
待って - まってられるかよ
なんだ - ななんだ
パンク パンク… ぱんく/うそだろ
おけが - おけがわ
路肩 路肩を ろかたお/はしっていましたね
パンク パンクで ぱんくで/よっただけっす
見てました その前から、 そのまえから/みてましたよ
はい - はい
路肩 あ、さっきの あさっきの/ろかたのくるま
間に合わねぇ ゴルフ… ごるふ/まにあわねえ""".splitlines()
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
    "8": "Mmetal",
    "9": "Mhit",
    "10": "Fjolt",
    "11": "Wstop Mflat",
    "11a": "Wexit",
    "11b": "Wsignal",
    "11c": "Wcall",
    "12": "Warrive",
    "12a": "Wwalk",
    "12b": "Wshake",
    "13": "Fstern",
    "14": "Wexcuse",
    "15": "Hreplay Wwitness",
    "16": "Wslump",
    "17": "Imoving Iside",
    "18": "Wcheck Mlate Ftears",
    "札": "Hresult",
    "19": "Hloop",
}
fractions = {
    "1": [0.54],
    "5": [0.54],
    "11": [0.59],
    "15": [0.44],
    "17": [0.56],
    "18": [0.31, 0.63],
}
beats = {
    "0": 141,
    "4": 151,
    "8": 113,
    "9": 107,
    "11a": 156,
    "11b": 150,
    "11c": 152,
    "12": 142,
    "12b": 111,
    "19": 103,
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
        temporary=line["model"] == "gemini-2.5-pro-preview-tts",
        reveal=reveal,
        mouth=[
            [phon[min(int(p * len(phon)), len(phon) - 1)], round(float(g), 3)]
            for p, g in zip(pos, amp)
        ],
    )
assert list(rows) == [k for k in layout if k not in beats and k != "札"]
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
    pad = 10 if n in ("1", "5", "10", "12a", "13") else 0
    gap = 9 if n in ("13", "14") else 21
    if n == "16":
        gap = 29
    t = clock + pad
    frames = row.pop("mouth")
    for j, (v, a) in enumerate(frames):
        mouth[t + j] = [row["who"], v, a]
    if row["reveal"] is not None:
        row["reveal"] = (row["reveal"] + t) / 100
    row.update(n=n, start=t / 100, end=(t + len(frames)) / 100)
    scene(n, pad + len(frames) + gap)
# Readable end cards also absorb minor differences between alternate takes.
scene("札", max(300, round(4550 - clock - beats["19"])))
scene("19", beats["19"])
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
