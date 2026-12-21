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
readings = """近道 いっぽうつうこうだけどここぬけりゃちかみちなんだよなあ
標識 ひょうしきしらねえよ
楽勝 らくしょうらくしょう
あの車 げあのくるま
また またあなたですか
ひぃっ ひい
一方通行 ここいっぽうつうこうですよ
すみません すすみません
見えねぇ うしろみえねえ
切れねぇ うくるまきれねえ
行っちまえ ええいいっちまえ
うわぁっ うわあっすすんません
自転車 あじてんしゃ
誘導 うすすみませんゆうどうお
確認 もういちどかくにん
戻れた やっともどれた
二度と もうにどとちかみちしねえ""".splitlines()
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


# The base table still includes the v2 takes. Apply the written v2.2 errata
# before validating both the voice manifest and the cards against the script.
base, changes = script.split("## v2.2 の変更")


def table(section):
    return {
        idx: (person, text)
        for idx, _, person, text in re.findall(
            r"^\| ([0-9]+[①②③a-z]?) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$",
            section,
            re.MULTILINE,
        )
    }


dialogue = table(base)
dialogue.update(table(changes))
dialogue["8"] = ("金森", re.search(r"#8 .*?「([^」]+)」", changes)[1])
for idx in ("15", "16"):
    assert f"#{idx}「{dialogue.pop(idx)[1]}」" in changes


def label(n):
    return (
        str(n)
        if str(n).startswith("14")
        else str(n).translate(str.maketrans("abc", "①②③"))
    )


# Only discard non-verbal lead-ins. Keep the breath of #8 and both new takes.
skip = {2: 124, 7: 91, "18c": 90}
samples = []
rows = {}
for line, spec in zip(lines, readings, strict=True):
    n = int(line["n"]) if line["n"].isdigit() else line["n"]
    word, kana_text = spec.split()
    who = line["who"]
    person = {"kanamori": "金森", "kowamote": "こわもて"}[who]
    text = line["text"]
    assert dialogue[label(n)] == (person, text), n
    assert word in text
    x = read(line).astype(float) / 32768
    x = np.pad(x, (0, (-len(x)) % 240))
    power = np.sqrt(np.mean(x.reshape(-1, 240) ** 2, axis=1))
    live = np.flatnonzero(power > 10 ** (-45 / 20))
    a, b = int(live[0]), int(live[-1]) + 1
    # Omit non-verbal takes before the first word (laugh, exhale, grunt, sigh).
    a = max(a, skip.get(n, 0))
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
# Mark the audible phrase changes in the supplied takes, measured from WAV start.
splits = {
    1: ("一方通行だけど、", 185),
    2: ("標識？", 221),
    14: ("車、", 164),
    "14b": ("ええい、", 100),
    "14c": ("うわぁっ！", 67),
    "17c": ("すみません、", 242),
    19: ("もう二度と、", 207),
}
notes = {
    3: ("一方通行を逆走", 230),
    6: ("プッ！", 112),
    "11a": ("後ろと左右を確認", 244),
    "11b": ("ゆっくり後退", 183),
    13: ("大通りの手前で停止", 179),
    "14n": ("確認せずにバック", 165),
    "14p": ("パッシング！", 148),
    "17a": ("車が途切れた…", 187),
    "18b": ("大通りへのバックは危険", 228),
}
# Scene clock to the motion timeline of oneway3d. Ellipses occur on cuts only.
layout = {
    1: [
        ("avenue", 0, 0.36, 1.25),
        ("shop", 0.32, 1.45, 2.02),
        ("grin", 0.58, 2.02, 2.22),
    ],
    2: [("sight", 0, 2.22, 2.43), ("sign", 0.48, 2.43, 2.64)],
    3: [("turn", 0, 2.65, 5.82), ("wrong", 0.69, 5.82, 6.36)],
    4: [("hum", 0, 6.36, 7.86)],
    5: [("approach", 0, 7.86, 9.48)],
    6: [("noses", 0, 9.48, 10.37), ("gap", 0.66, 10.37, 10.98)],
    7: [("window", 0, 11, 12.42), ("again", 0.5, 12.42, 13.95)],
    8: [("shock", 0, 13.95, 14.86)],
    9: [("quiet", 0, 14.86, 16.1), ("arrow", 0.54, 16.1, 16.43)],
    10: [("bow", 0, 16.44, 17.43)],
    "11a": [
        ("glance", 0, 17.45, 18.52),
        ("mirror", 0.42, 18.53, 18.55),
        ("passenger", 0.59, 18.55, 18.62),
        ("monitor", 0.76, 18.63, 18.99),
    ],
    "11b": [("reverse", 0, 19, 20.39), ("waits", 0.56, 20.39, 21.52)],
    12: [("wall", 0, 25.92, 27.32)],
    13: [("flow", 0, 27.32, 29.41)],
    14: [("sweat", 0, 29.41, 30.39), ("despair", 0.54, 30.39, 31.41)],
    "14b": [
        ("watch", 0, 31.41, 32.27),
        ("resolve", 0.26, 32.27, 34.05),
        ("engage", 0.82, 34.05, 34.65),
    ],
    "14n": [("intrude", 0, 34.65, 35.17)],
    "14p": [("flash", 0, 35.17, 35.49), ("clearance", 0.7, 35.49, 35.58)],
    "14c": [
        ("startle", 0, 35.58, 35.63),
        ("disengage", 0.31, 35.63, 35.68),
        ("recover", 0.49, 35.68, 35.85),
    ],
    "17a": [("release", 0, 35.85, 36.05), ("last", 0.32, 36.05, 36.91)],
    "17b": [("bike", 0, 36.91, 38.58)],
    "17c": [("plea", 0, 38.58, 38.78), ("staff", 0.64, 38.78, 38.92)],
    "18a": [("recheck", 0, 38.92, 39.1)],
    "18b": [("guide", 0, 39.1, 40.58), ("aligned", 0.61, 47.92, 48.05)],
    "18c": [
        ("lamp", 0, 48.05, 48.38),
        ("same", 0.31, 48.38, 48.49),
        ("relief", 0.65, 48.49, 48.53),
    ],
    19: [
        ("tears", 0, 48.53, 48.54),
        ("depart", 0.24, 48.54, 50.03),
        ("look", 0.5, 51.19, 51.89),
        ("legal", 0.64, 53.55, 55.41),
    ],
    21: [("loop", 0, 0, 0.36)],
}
assert list(rows) == [n for n in layout if n not in notes and n != 21]
shots, cards, timing, mouth = [], [], [], {}


def card(n, art, caption, a, b, highlight=""):
    assert 0 < b - a <= 246, (n, a, b)
    cards.append(
        {
            "n": n,
            "art": art,
            "caption": caption,
            "start": a / 100,
            "end": b / 100,
            "highlight": highlight,
        }
    )


cursor = 0
for n, cuts in layout.items():
    start = cursor
    if n in rows:
        row = rows[n]
        a = start + (20 if n == 1 else 12)
        b = a + row["length"]
        cursor = b + (87 if n == 19 else 12)
        timing.append(
            dict(
                n=n,
                start=a / 100,
                end=b / 100,
                **{k: row[k] for k in ["who", "text", "trim", "file"]},
            )
        )
        mouth.update(
            {a + i: [row["who"], k, g] for i, (k, g) in enumerate(row["mouth"])}
        )
        cap, word = row["text"], row["highlight"]
        if n in splits:
            prefix, offset = splits[n]
            assert cap.startswith(prefix)
            cut = a + offset - row["trim"][0]
            card(n, f"talk{n}_a", prefix, a, cut, word)
            card(
                n,
                f"talk{n}_b",
                cap[len(prefix) :],
                cut,
                min(b + (59 if n == 19 else 8), cut + 246),
                word,
            )
        else:
            card(n, f"talk{n}", cap, a, min(b + 8, a + 246), word)
    elif n in notes:
        cap, d = notes[n]
        assert dialogue[label(n)] == ("札", cap), n
        cursor += d
        show = start + (17 if n == 6 else max(4, (d - 244) // 2))
        card(n, f"note{n}", cap, show, min(cursor - 3, show + 244))
    else:
        cursor = round((cursor + 43) / 20) * 20

    def when(x, start=start, cursor=cursor):
        return round(start + x * (cursor - start)) / 100

    for (name, r, f, g), (_, end, *_) in pairwise(cuts + [("", 1)]):
        shots.append(
            {
                "n": n if name not in ["look", "legal"] else 20,
                "name": name,
                "start": when(r),
                "end": when(end),
                "src": [f, g],
            }
        )
print(cursor / 100, len(shots), [(s["n"], s["start"], s["end"]) for s in timing])
assert 5000 <= cursor <= 5900
assert len({c["art"] for c in cards}) == len(cards)
for p, o in [
    ("timing", timing),
    ("captions", cards),
    ("shots", shots),
    (".work/mouth", mouth),
]:
    write(p + ".json", o)
