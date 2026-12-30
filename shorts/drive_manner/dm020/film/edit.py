"""DM-020 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|みてこれぶらんどのふくなの|ブランドの服||show:50 trio:26 kClose:24|0
2|またとめられない|停められない||queue:44 mFront:56|0
3|あのそろそろおかえりお|お帰り||tBack:44 tMid:56|0
4|いまいいとこなんだけど|いいとこ||kMid:42 kClose:58|0
5|もうげんかいです|限界||tMid:32 tClose:40 roomIn:28|0
6|ちゅうしゃじょうのきららさま|キララさま||roomMid:34 horn:20 hornLot:26 kMid:20|-0.85
7|はああたし|あたし||kClose:1|0
8|せなかにねふだがついてます|値札||roomClose:38 tagBack:24 tag:38|0
9|えきゅうひゃくはちじゅうえん|980円||aFace:56 pals:44|0
10|ちがうのこれわ|違う||kMid:55 kClose:45|0
11|だいえっとちゅうのどおなつごこめです|5個目||roomMic:27 kEat:28 pals:18 boxTop:27|0
12|かぞえてたの|数えてた||kClose:1|0
13|ごきんじょにもきこえております|ご近所||roomClose:22 horn:16 town:26 houses:36|0
14|もうやめて|やめて||kClose:55 kMid:45|0
15|えんちょうのしじですおかえりください|お帰り||tPoint:54 tClose:46|0
16|やだまだしゃべるの|しゃべる||kClose:42 kMid:58|0
17|いすわるとふたいきょざいになりえますよ|不退去罪||face3:28 pClose:44 kMid:28|0
18|えふたいきょざい|不退去罪||kPale:64 fall:36|0
19|かえるかえるから|帰る||kWin19:44 leave:56|0
20|やったあいた|空いた||mFront:48 enter:52|0
21|もしもしねえきいてよお|聞いてよ||drive:44 kDrive:56|0
22|またあなたですか|また||stop:45 pWin:55|0
23|いまいいとこなんだけど|いいとこ||kCall:1|0
24|ここわえんじゃなくてどうろです|道路||pWin:30 pWinC:46 kCall:24|0
25|いいちまんはっせんえん|1万8千円||ticket:40 kShock:60|0
26|ただいまはんそくきんいちまんはっせんえんです|1万8千円||roomMid:36 horn:18 roomClose:27 kShock:19|0
27|もうほうそうしないで|放送しない||sky:38 end:62|0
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
SPLIT = {"22": "また、", "13": "ご近所にも、", "11": "ドーナツ、", "17": "居座ると、", "26": "反則金、"}
GAP = .10; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    if n == "札なし":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + 1.15, 4); voices.append(dict(n="23", who="", start=t, end=end, cue=dict(n="23", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .05 if not i else round(end + (GAP if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R + {}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
    ph = phone(yomi); ref = np.percentile(v, 86); rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / ref) ** .62, 0, 1) * np.clip((v / ref - .037) * 10, 0, 1); pos = np.cumsum(v > ref * .06); pos = pos / max(1, pos[-1])
    mouth[n] = [[ph[min(len(ph) - 1, int(q * len(ph)))], round(float(g), 3)] for g, q in zip(amp, pos)]
    txt = r["text"]; assert hi in txt, n
    if br: txt = txt[:int(br)] + "／" + txt[int(br):]
    if prev: prev["t1"] = t if over < 0 or over == 0 else t   # 画は次の声の頭で切りかえる
    prev = dict(n=n, body=body, t0=0 if not i else t, t1=None); voices[-1]["cue"] = prev
    if SPLIT.get(n):   # 長い解説は、息つぎの所で字幕を2枚に分ける
        i = txt.index(SPLIT[n]) + len(SPLIT[n]); f = i / len(txt); q = np.flatnonzero(v < ref * .12); q = q[(q > len(v) * (f - .16)) & (q < len(v) * (f + .16))]; m = round(t + (float(np.median(q)) if len(q) else len(v) * f) / 100, 4)
        for z, (c0, c1, tx) in enumerate(((t, m, txt[:i]), (m, end + .03, txt[i:]))): cap(n, c0, min(c1, c0 + 2.46), "talk" + n + "_" + "12"[z], tx.rstrip("、") if not z else tx, hi if hi in tx else "")
    else: cap(n, t, min(end + .03, t + 2.46), "talk" + n, txt, hi, 1 if over > 0 else 0)
    if over > 0: caps[-2]["up"] = True
TAIL = 1.05      # 最後の叫びのあと、引ききって札を見せる
T = np.ceil((end + TAIL) * 30) / 30; prev["t1"] = round(T, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
cap("6", vt["5"]["end"] + .06, vt["6"]["start"] - .02, "talk_chime", "♪ピンポンパンポーン♪", "")
for n, x, d in (("2", "長話 1時間", 1.75), ("6", "園内放送", 2.4), ("11", "5個目", 0), ("17", "不退去罪／3年以下の拘禁刑 または 10万円以下の罰金", 2.46), ("24", "携帯電話使用等（保持）", 2.4), ("25", "反則金18,000円・3点", 1.75)):
    a = vt[n]["start"] + .04; b = min(a + d, vt[n]["end"] + .08)
    if n == "11": q = next(z for z in shots if z["n"] == "11" and z["name"] == "boxTop"); a, b = q["start"], q["end"]
    cap(n, a, b, "note" + n, x)
cap("27", vt["27"]["end"] - .50, T, "result", "その長話、高くつきます。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
