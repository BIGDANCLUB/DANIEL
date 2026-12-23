"""DM-008 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
import json, subprocess
from pathlib import Path
import numpy as np
R = 24000
work = Path(".work"); work.mkdir(exist_ok=True)
src = Path("../audio")
rec = {r["n"].lstrip("0"): r for r in json.loads((src / "lines.json").read_text())}
save = lambda p, o: Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1) + "\n")

# 番号：読み（口の形）｜強調する言葉｜改行の位置｜画（名前:長さ）
CUES = """
1|えっとおれない|通れない||overhead:58 pov:42 driver:50
2|||1.75|sign:34 flash:33 empty:33
3|うんてんしゅさんいませんか|いませんか|6|check:55 call:45
4|||1.45|photo:55 mark:45
5|ちょっとなにしてんの|何してんの|5|entry:56 walk:44
6a|あっうんてんしゅさんですか|運転手さん||overP:62 cop:38
6b|ここちゅうしゃきんしですよ|駐車禁止||copWide:55 sign:45
7|こどものむかえなんだけど|迎え|5|mother:52 angry:48
8|ああああああん|||back:55 childSide:45
9|ほらないちゃったじゃん|泣いちゃった|3|finger:55 angry:45
10|うしろのくるまがとおれないんです|通れない|6|copWide:46 queue:54
11|すみませんとおりたくて|通りたくて|6|driver:55 driverNear:45
12|ちょっとくらいまてないの|待てない|7|side:52 angry:48
13|さきにおくるまのいどうを|お車の移動|3|writing:42 cop:58
14a|まださんじゅっぷんよ|30分||wave:55 angry:45
14b|ままともとはなしてただけ|ママ友|4|side:56 pair:44
15|おしゃべりだったんだ|おしゃべり||driverNear:55 driverSide:45
16|そうげいようあいてますよ|空いてます|4|copLot:44 parking:56
17|とおいのあるけっての|歩けっての|4|site:36 together:32 wave:32
18|ああああああん|||childSide:52 grip:48
19|こどものむかえもゆるされないわけ|許されない|6|sky:40 angry:30 pair:30
20|おくるまをうつしてください|移して|4|copWide:50 wagon:50
21|だからしょうしかがすすむんでしょ|少子化|3|wave:40 angry:30 pairLow:30
22|しょしょうしか|少子化||cop:54 copNear:46
23|あんたこそだてのてきよ|子育ての敵|4|point:32 finger:38 angry:30
24|ああああああん|||heels:48 back:52
25|あのおこさんが|お子さん||cop:52 copWide:48
26|あんたがなかせたんでしょ|泣かせた|4|mother:42 angry:58
27|こえいちばんおおきいの|いちばん|2|driver:50 driverNear:50
28|きいてんの|聞いてんの||angry:45 pair:55
""".strip().splitlines()
kana = dict(
    zip(
        "あいうえおかきくけこがぎぐげごさしすせそざじずぜぞたちつてとだぢづでどなにぬねのはひふへほばびぶべぼぱぴぷぺぽまみむめもらりるれろやゆよわんっ",
        "aiueo" * 13 + "auoann",
        strict=True,
    )
)


kana['を'] = 'o'
def phone(reading):
    out = []
    for c in reading:
        if c in "ゃゅょ":
            out[-1] = {"ゃ": "a", "ゅ": "u", "ょ": "o"}[c]
        else:
            out.append(kana[c])
    return out



CARD = {"2": "ここに停めて 30分", "4": "放置駐車を確認中"}
shots, caps, voices, mouth, arr = [], [], [], {}, {}
def put(n, body, a, b):
    parts = [p.split(":") for p in body.split()]; tot = sum(int(k) for _, k in parts); j = 0
    for name, k in parts:
        f = lambda v: round(a + (b - a) * v / tot, 5)
        shots.append(dict(n=n, name=name, start=f(j), end=f(j + int(k)), cue=[a, b])); j += int(k)
def cap(n, a, b, art, text, hi=""):
    assert 0 < b - a <= 2.47, (n, a, b); caps.append(dict(n=n, start=round(a, 5), end=round(b, 5), art=art, caption=text, highlight=hi))
t = .2
for row in CUES:
    n, yomi, hi, br, body = row.split("|"); a0 = 0 if n == "1" else t
    if n in CARD:
        d = float(br); put(n, body, t, t + d); cap(n, t + .08, t + d - .04, "note" + n, CARD[n]); t = round(t + d, 4); continue
    r = rec[n]; x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36); end = round(t + len(y) / R, 4); v = pw[a:b]
    voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b]))
    if r["who"] != "child": arr[n] = y
    ph = phone(yomi); ref = np.percentile(v, 86); rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / ref) ** .62, 0, 1) * np.clip((v / ref - .037) * 10, 0, 1); pos = np.cumsum(v > ref * .06); pos = pos / max(1, pos[-1])
    mouth[n] = [[ph[min(len(ph) - 1, int(q * len(ph)))], round(float(g), 3)] for g, q in zip(amp, pos)]
    txt = r["text"]; assert hi in txt, n
    if br: txt = txt[:int(br)] + "／" + txt[int(br):]
    nxt = round(end + .10, 4)
    if n == "28": nxt = round(end + .20, 4)
    cap(n, t, min(end + .03, t + 2.46), "talk" + n, txt, hi)
    if n == "17": cap(n, t + .05, end, "note17", "門のすぐ横")
    put(n, body, a0, nxt); t = nxt
    if n == "28": cap(n, shots[-1]["start"], end + .85, "result", "話は、終わらない…")
T = np.ceil((end + 1.0) * 15) / 15
put("28", "end:1", t, T); shots[-1]["cue"] = [t, T]
assert 50 <= T <= 59, T
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; g = max(b["start"] - a["end"] for a, b in zip(caps, caps[1:]))
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "gap", round(g, 2))
