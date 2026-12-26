"""DM-011 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|はていしゃもきんし|停車も禁止||sign:32 kGate:40 signK:28|0
2|ごきんじょからくじょうがきまして|苦情|6|tGate:38 signK:30 tClose:32|0
3|じゃちゅうしゃじょうならいいんでしょ|駐車場なら||kGate:55 lotPlan:45|0
4|でさあきいてよお|聞いてよ||trio:42 kChat:58|0
4b|うちのだんながさあ|旦那||trioSide:45 kMid:55|0
5|ええまじでえ|マジで||aFace:55 bFace:45|0
5b|それやばあい|ヤバ〜い||pals:1|0
6|あれいっぱい|いっぱい||come:50 mWin:50|0
7|おむかえまにあわない|間に合わない||mFront:55 queue:45|0
7b|とめるところないじゃない|ない||mPov:50 mFront:50|0
8||||plan:1|0
9|あのおむかえがすんだかたは|済んだ方|3|tBack:34 tMid:36 trioSide:30|0
10|いまいいとこなんだけど|いいとこ||kClose:1|0
10b|もうよんじゅっぷんです|40分||tClose:55 trioSide:45|0
11|おまわりさんたすけてください|助けて|7|tMid:38 queueLow:30 tClose:32|0
11b|ちゅうしゃじょうがあかないんです|空かない|5|trio:34 tMid:36 queue:30|0
12|またあなたですか|また||pMid:55 face3:45|0
13|はちゅうしゃじょうにとめてるじゃん|駐車場|2|kMid:36 pClose:26 kClose:38|0
14|えっまあそれは|それは||pClose:1|0
15|とめろっていったのあんたでしょ|あんた|10|kPoint:50 kClose:50|0
16|いいいましたけど|言いました||pMid:55 pClose:45|0
17|とめてなにがわるいの|何が悪い||kClose:50 pals:50|0
17b|ちゃんとるうるまもってますけどお|ルール|5|kSide:36 pMid:26 kMid:38|0
18|みなさんとめられなくて|停められなくて||pMid:50 queueLow:50|0
18b|ここわえんのしきちなので|園の敷地|4|pClose:40 pt:30 tClose:30|0
19|じゃあちゅうしゃじょうふやしなよ|増やしなよ||kMid:52 kClose:48|0
19b|そおだそおだ|そーだ||pals:1|0
20|せせんせいどうします|先生||pt:55 pClose:45|0
21|えっわたしですか|私||tClose:1|0
22|でさっきのつづきなんだけどお|続き|6|trioSide:45 kChat:55|0
22b|なになにい|なになに||aFace:50 bFace:50|0
23|もうかえってよおお|帰って||mFront:42 end:58|0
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



shots, caps, voices, mouth, arr = [], [], [], {}, {}
def put(n, body, a, b):
    parts = [p.split(":") for p in body.split()]; tot = sum(int(k) for _, k in parts); j = 0
    for name, k in parts:
        f = lambda v: round(a + (b - a) * v / tot, 5)
        shots.append(dict(n=n, name=name, start=f(j), end=f(j + int(k)), cue=[a, b])); j += int(k)
def cap(n, a, b, art, text, hi="", row=0):
    assert 0 < b - a <= 2.47, (n, a, b); caps.append(dict(n=n, start=round(a, 5), end=round(b, 5), art=art, caption=text, highlight=hi, row=row, who=rec.get(n, {}).get("who", "")))
GAP = .09; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    if n == "8":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + .95, 4); voices.append(dict(n="8", who="", start=t, end=end, cue=dict(n="8", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .2 if not i else round(end + (GAP if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R, 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
    ph = phone(yomi); ref = np.percentile(v, 86); rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / ref) ** .62, 0, 1) * np.clip((v / ref - .037) * 10, 0, 1); pos = np.cumsum(v > ref * .06); pos = pos / max(1, pos[-1])
    mouth[n] = [[ph[min(len(ph) - 1, int(q * len(ph)))], round(float(g), 3)] for g, q in zip(amp, pos)]
    txt = r["text"]; assert hi in txt, n
    if br: txt = txt[:int(br)] + "／" + txt[int(br):]
    if prev: prev["t1"] = t if over < 0 or over == 0 else t   # 画は次の声の頭で切りかえる
    prev = dict(n=n, body=body, t0=0 if not i else t, t1=None); voices[-1]["cue"] = prev
    cap(n, t, min(end + .03, t + 2.46), "talk" + n, txt, hi, 1 if over > 0 else 0)
    if over > 0: caps[-2]["up"] = True
T = np.ceil((end + .95) * 15) / 15; prev["t1"] = round(end + .10, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
cap("2", vt["2"]["start"] + .05, vt["2"]["end"], "note2", "苦情が殺到")
cap("5b", vt["5b"]["start"] + .05, vt["5b"]["end"], "note5b", "40分経過")
q = [s for s in shots if s["name"] == "plan"][0]; cap("8", q["start"] + .02, q["end"], "note8", "結局、大渋滞")
c = [s for s in shots if s["n"] == "23" and s["name"] == "end"][0]; cap("23", c["start"] + .45, T - .08, "result", "話は、まだ終わらない…")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
