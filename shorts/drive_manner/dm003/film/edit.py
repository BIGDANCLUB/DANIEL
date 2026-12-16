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
readings = """おっせぇ - おっせえな
近い - えっちかい
どけ どけって どけって/いってんだよ
きゃっ - きゃあっ
話 ちょっと ちょっと/はなしつけてやる
降りろ - おいおりろよ
あおられて もしもし、 もしもし/あおられてます
動いてる 車が勝手に くるまがかってに/うごいてる
うそだろ は？… は/うそだろ
危ないぞ 待てっ… まてっ/あぶないぞ
ガードレール ガードレールに があどれえるに/あてました
残クレ 俺の… おれの/ざんくれが
ドラレコ あおりも割りこみも、 あおりもわりこみも/どられこにうつってます
返す時 返す時、 かえすとき/どうすんだよ""".splitlines()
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
        reveal=reveal,
        mouth=[
            [phon[min(int(p * len(phon)), len(phon) - 1)], round(float(g), 3)]
            for p, g in zip(pos, amp)
        ],
    )

assert list(map(int, rows)) == [1, 3, 4, 5, 7, 8, 9, 10, 11, 12, 15, 16, 17, 18]
np.savez(work / "voices.npz", *samples)
shots, mouth = [], {}
clock = 0


def cut(n, key, duration):
    global clock
    shots.append(
        dict(
            n=str(n),
            name=key[1:],
            kind=key[0],
            start=clock / 100,
            end=(clock + duration) / 100,
        )
    )
    clock += duration


def say(n, keys, gap=22, splits=(), pad=0):
    row = rows[str(n)]
    t = clock + pad
    frames = row.pop("mouth")
    for j, (v, a) in enumerate(frames):
        mouth[t + j] = [row["who"], v, a]
    if row["reveal"] is not None:
        row["reveal"] = (row["reveal"] + t) / 100
    row.update(n=str(n), start=t / 100, end=(t + len(frames)) / 100)
    d = pad + len(frames) + gap
    edges = [0] + [round(d * r) for r in splits] + [d]
    for k, a, b in zip(keys.split(), edges[:-1], edges[1:], strict=True):
        cut(n, k, b - a)


cut(0, "Irear", 154)
say(1, "Fanger", 18, pad=6)
cut(2, "Mmirror", 136)
say(3, "Fglance", 21, pad=6)
say(4, "Icutin", 17)
say(5, "Ibrake", 25)
cut(6, "Wgrade", 156)
cut(6, "Wsignal", 137)
cut(7, "Mneutral", 101)
say(7, "Wexit", 18)
cut(7, "Mfoot", 114)
say(8, "Iapproach", 19)
cut(9, "Mlock", 109)
cut(9, "Mdial", 119)
say(9, "Fhelp")
say(10, "Ibehind Wempty", 19, [0.5])
say(11, "Fturn", 19)
say(12, "Wstep", 22)
cut(13, "Hcrossing", 137)
cut(13, "Himpact", 157)
cut(14, "Mcrease", 151)
cut(15, "Mreport", 96)
say(15, "Wsafe Fcall", 22, [0.44])
say(16, "Wloss", 21)
say(17, "Mlamp Irearreplay Ifrontreplay Fcalm", 23, [0.23, 0.41, 0.6])
say(18, "Wsink Ftears", 23, [0.43])
cut("札", "Wresult", 158)
cut("札", "Wrecord", 158)
cut(19, "Iloop", 131)
duration = int(np.ceil(clock * 0.15)) / 15
assert 45 <= duration <= 59, duration
shots[-1]["end"] = duration
stats = dict(
    duration=duration,
    cuts=len(shots),
    close=sum(s["kind"] in "FM" for s in shots),
    mean=duration / len(shots),
    voice=sum(len(x) for x in samples) / 24000,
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
