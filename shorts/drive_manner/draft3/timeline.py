"""Audio clock in 10 ms blocks. The supplied takes are never time-stretched."""

import json
import wave
from pathlib import Path

import numpy as np

work = Path(".work")
work.mkdir(exist_ok=True)
src = Path("../audio_v3")
lines = json.loads((src / "lines.json").read_text())
script = Path("../scripts_v3.md").read_text()
# Subtitle line breaks, emphasis and reading, in script order.
copy = """隣に停められて/傷ついたら、/たまんねぇし… 傷 となりにとめられてきずついたらたまんねえし
2台分、使っとこ 2台分 にだいぶんつかっとこ
あの、そこ/2台分ですよ！ 2台分 あのそこにだいぶんですよ
は？知ってるけど？ 知ってる はしってるけど
残クレで買ったんだよ。/返す時、金かかったら/どうすんだ！ 残クレ ざんくれでかったんだよかえすときかねかかったらどうすんだ
ここ、5分で/板が上がりますよ？ 5分 ここごふんでいたがあがりますよ
5分もかかんねぇって 5分 ごふんもかかんねえって
限定プリン、あと1個！/ラッキー あと1個 げんていぷりんあといっこらっきい
あの黒いお車、/お客様のですか？ 黒いお車 あのくろいおくるまおきゃくさまのですか
俺のだけど？ 俺の おれのだけど
恐れ入りますが、/1枠に停め直して/ください 1枠 おそれいりますがひとわくにとめなおしてください
チッ、しょうがねぇ、/戻るか 戻るか ちっしょうがねえもどるか
まずい、あと1分！ あと1分 まずいあといっぷん
…5分、たっちゃった 5分 ごふんたっちゃった
うそだろぉ！？ うそ うそだろお
両方で…/800円かよ 800円 りょうほうではっぴゃくえんかよ
プ、プリンは！？ プリン ぷぷりんわ
申し訳ございません、/ちょうど売り切れました 売り切れ もうしわけございませんちょうどうりきれました
いただきまーす♪ いただきまーす いただきまあす
俺のプリン… プリン おれのぷりん""".splitlines()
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


clock: float = 0
shots = {}
timeline = []
samples = []
mouth = []


def cut(name, offset=0):
    shots[name] = round(clock + offset, 3)


def foley(name, seconds):
    global clock
    cut(name)
    clock += seconds


foley("arrival", 0.8)
foley("firstSign", 0.73)
names = [
    "driver",
    "overhead",
    "mintExit",
    "vanExit",
    "paint",
    "pointing",
    "wave",
    "case",
    "window",
    "smug",
    "no",
    "leave",
    "watch",
    "frozen",
    "shock",
    "slump",
    "rush",
    "bow",
    "smile",
    "tears",
]
splits = {
    1: [("driverSide", 1.58)],
    3: [("warning", 1.31)],
    5: [("rant", 1.43), ("reaction", 3.15)],
    6: [("rules", 1.2)],
    7: [("enter", 0.92)],
    8: [("last", 1.02), ("lucky", 2.18)],
    9: [("outside", 1.37)],
    11: [("oneBay", 1.23)],
    12: [("outDoor", 1.21)],
    15: [("dread", 1.45)],
    19: [("board", 2.05)],
    21: [("sold", 1.15), ("serve", 2.02)],
}
for line, caption, name in zip(lines, copy, names, strict=True):
    n = line["n"]
    cap, hi, yomi = caption.split()
    assert (
        cap.replace("/", "") == line["text"]
        and f"| {n} |" in script
        and line["text"] in script
    )
    with wave.open(str(src / line["file"])) as w:
        assert (w.getframerate(), w.getsampwidth(), w.getnchannels()) == (24000, 2, 1)
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    power = np.sqrt(np.mean(x[: len(x) // 240 * 240].reshape(-1, 240) ** 2, axis=1))
    valid = np.flatnonzero(power > 10 ** (-45 / 20))
    lo = valid[0]
    hi_block = valid[-1] + 1
    x = x[lo * 240 : hi_block * 240].copy()
    power = power[lo:hi_block]
    # RMS drives aperture. Only active blocks advance the mora clock.
    rms = np.sqrt(np.convolve(power**2, np.ones(5) / 5, "same"))
    prog = np.cumsum(power > 10 ** (-45 / 20)) / len(valid)
    phon = reading(yomi)
    amp = np.clip((rms / np.percentile(rms, 88)) ** 0.65, 0, 1)
    for j, (p, a) in enumerate(zip(prog, amp)):
        mouth.append(
            [
                round(clock + j / 100, 3),
                line["who"],
                phon[min(int(p * len(phon)), len(phon) - 1)],
                round(float(a), 3),
            ]
        )
    x[:48] *= np.linspace(0, 1, 48)
    x[-48:] *= np.linspace(1, 0, 48)
    samples.append(x)
    cut(name, 0.31 if name == "smile" else 0)
    for key, at in splits.get(n, []):
        cut(key, at)
    end = clock + len(x) / 24000
    gap = 0.06 if n in [3, 4, 9, 10] else 0.14
    if n in [12, 15, 17, 19, 23]:
        gap = 0
    timeline.append(
        {
            "n": n,
            "who": line["who"],
            "start": round(clock, 3),
            "end": round(end, 3),
            "gap": gap,
            "caption": cap.replace("/", "／"),
            "highlight": hi,
            "trim_ms": [int(lo * 10), int((len(power) + lo) * 10)],
        }
    )
    clock = end + gap
    if n == 12:
        foley("turn", 1.53)
    if n == 15:
        foley("lock3", 0.68)
        foley("lock4", 0.72)
    if n == 17:
        foley("meter", 1.48)
    if n == 19:
        foley("release", 0.47)
        foley("park", 1.10)
    if n == 23:
        cut("line", 1.04)
        clock = np.ceil((clock + 1.63) * 15) / 15

cuts = list(shots.values()) + [round(float(clock), 6)]
assert sorted(set(cuts)) == cuts
for key, obj in [
    ("cuts", cuts),
    ("shots", shots),
    ("timing", timeline),
    (".work/mouth", mouth),
]:
    Path(key + ".json").write_text(
        json.dumps(obj, ensure_ascii=False, indent=2 if key != ".work/mouth" else None)
        + "\n"
    )
np.savez(work / "voices.npz", *samples)
# v3.2 keeps the dialogue, music and sound effects on the v3.1 clock.
# Only the picture edit changes. Retain the original cue sheet for mix.py.
revision = {}
for key, start in shots.items():
    if key == "turn":
        revision["returnVan"] = 32.1
        start = 33.3
    if key == "watch":
        revision["tap"] = 34.25
        start = 34.83
    if key == "slump":
        revision["payExit"] = 42.62
        start = 43.68
    if key != "board":
        revision[key] = start
edit = [*revision.values(), cuts[-1]]
assert sorted(set(edit)) == edit
for key, obj in [("shots_b", revision), ("cuts_b", edit)]:
    Path(key + ".json").write_text(json.dumps(obj, indent=2) + "\n")
print(clock, len(revision), clock / len(revision), revision)
