"""DM-017 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|にひゃくごえんたけえ|205円||price:48 kFront:52|0
2|したのみちならひゃくななじゅうごえんだぞ|175円||kSide:36 price:32 kFront:32|0
3|あのいれないんですか|入れないんですか||both:46 mLeft:54|0
4|じゅうりっとるでさんびゃくえんもそんだろ|300円も損||kFront:38 pump:28 kSide:34|0
5|でもらんぷついてますよ|ランプ||mFront:52 lamp:48|0
6|ついてからもうごじゅっきろはしれたぜ|50キロ||gauge:30 kFront:36 kSide:34|0
7|えっごじゅっきろも|50キロも||mClose:1|0
8|でぐちまでさんじゅっきろよゆうだって|余裕||kFront:34 both:28 leave:38|0
9|さんびゃくえんもうかったぜ|もうかった||hSide:52 kIn:48|0
10|いちおうだんぼうきっとくか|暖房||kIn:48 heater:52|0
11|ささみい|さみぃ||kShiver:56 hFront:44|0
13|かったおれのかちだ|勝った||sign:38 kFront:34 queue:28|0
14|あれ|あれ||needle:46 kFront:54|0
15|おいうごけって|動けって||gapView:50 kIn:50|0
16|なんですすまないんだ|進まない||manF:52 behind:48|0
17|あぶない|危ない||chain:52 ladyF:48|0
18|あとごひゃくめえとるだぞ|500メートル||hazard:38 kFront:34 signLow:28|0
19|ほんせんでのがすけつわいはんです|違反||road:44 pFace:56|0
20|えっがすけつで|ガス欠||kStand:1|0
21|はんそくきんきゅうせんえんです|9000円||ticket:48 pFace:52|0
22|きゅきゅうせんえん|9000円||kClose:1|0
27|さっきのひとだ|さっきの人||pass:42 mFront:58|0
23|きゅうえんときゅうゆでやくさんまんごせんえんです|3万5千円||wFace:36 truck:30 bill:34|0
24|さんまんごせんえん|3万5千円||kShock:56 kPop:44|0
24b|あわせてよんまんよんせんえん|4万4千円||kGrab:58 trio:42|0
28|さんびゃくえんけちっただけなのに|300円||kDown:44 kTears:56|0
29|したのみちならひゃくななじゅうごえんなのにいい|175円||kSky:30 price175:22 zoom:48|0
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
SPLIT = {"2": "下の道なら、", "4": "10リットルで、", "6": "ついてから、", "8": "30キロ、", "23": "給油で、", "26": "だけで、", "29": "下の道なら"}
GAP = .08; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    if n == "札なし":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + 1.15, 4); voices.append(dict(n="23", who="", start=t, end=end, cue=dict(n="23", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .2 if not i else round(end + ((.03 if n in ('24', '24b', '28', '29') else GAP) if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R + {'14': .35, '17': .20}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
    ph = phone(yomi); ref = np.percentile(v, 86); rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / ref) ** .62, 0, 1) * np.clip((v / ref - .037) * 10, 0, 1); pos = np.cumsum(v > ref * .06); pos = pos / max(1, pos[-1])
    mouth[n] = [[ph[min(len(ph) - 1, int(q * len(ph)))], round(float(g), 3)] for g, q in zip(amp, pos)]
    txt = r["text"]; assert hi in txt, n
    if br: txt = txt[:int(br)] + "／" + txt[int(br):]
    if prev: prev["t1"] = t if over < 0 or over == 0 else t   # 画は次の声の頭で切りかえる
    prev = dict(n=n, body=body, t0=0 if not i else t, t1=None); voices[-1]["cue"] = prev
    if end - t > 2.2 and SPLIT.get(n):   # 長い解説は、息つぎの所で字幕を2枚に分ける
        i = txt.index(SPLIT[n]) + len(SPLIT[n]); f = i / len(txt); q = np.flatnonzero(v < ref * .12); q = q[(q > len(v) * (f - .16)) & (q < len(v) * (f + .16))]; m = round(t + (float(np.median(q)) if len(q) else len(v) * f) / 100, 4)
        for z, (c0, c1, tx) in enumerate(((t, m, txt[:i]), (m, end + .03, txt[i:]))): cap(n, c0, min(c1, c0 + 2.46), "talk" + n + "ab"[z], tx.rstrip("、") if not z else tx, hi if hi in tx else "")
    else: cap(n, t, min(end + .03, t + 2.46), "talk" + n, txt, hi, 1 if over > 0 else 0)
    if over > 0: caps[-2]["up"] = True
T = np.ceil((end + 1.0) * 15) / 15; prev["t1"] = round(end + .10, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
for n, x in (("2", "差は、30円"), ("8", "最後の、スタンド"), ("11", "残り、10キロ"), ("13", "出口まで、500m"), ("16", "本線で、ガス欠"), ("17", "あわや、追突"), ("19", "通報のあと"), ("21", "反則金 9,000円・2点"), ("23", "会員でない時の、一例"), ("24b", "9,000円＋約3万5千円")): cap(n, vt[n]["start"] + .05, min(vt[n]["end"], vt[n]["start"] + 2.5), "note" + n, x)
q13 = next(s for s in shots if s["n"] == "13" and s["name"] == "queue")["start"]
for c in caps:
    if c["art"] == "note13": c["end"] = q13          # 列の画では、看板そのものを見せる
c = [s for s in shots if s["n"] == "29" and s["name"] == "zoom"][0]; cap("29", end - .10, T - .06, "result", "300円ケチって、約4万4千円。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
