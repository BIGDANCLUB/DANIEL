"""DM-019 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|えっきゅうきゅうしゃ|救急車||behind:46 mF:54|0
2|ひだりもみぎもいっぱいだあ|いっぱい||jam:34 mLeft:34 jamWide:32|0
3|わたしがまえおつめなければ|前をつめなければ||mClose:46 gap:54|0
4|おひだりがあいてる|空いてる||manF:52 merge:48|0
5|やったあみぎがあいた|空いた||clear:58 mF:42|0
6|ごきょうりょくありがとうございます|ありがとう||ambPass:60 ambTop:40|0
7|うわあこんどわぜんぜんうごかない|動かない||stuck:34 mF:36 mLeft:30|0
8|ちょっとだけひだりによっとこ|左||mClose:40 splitL:60|0
9|じゃあわたしわみぎに|右||ladyF:46 splitR:54|0
10|わあっまんなかがあいた|真ん中||moses:44 split:28 mF:28|0
11|うそっこおさてんできた|交差点||mClose:46 enter:54|0
12|ここでとまったらじゃまだよね|じゃま||cross:40 mLeft:32 crossLow:28|0
13|わたってからひだりによってよしっ|渡ってから||crossBig:30 exit:42 mF:28|0
14|ひだりによるとふさいじゃうなあ|ふさいじゃう||mF:38 laneBack:26 laneTop:36|0
15|じゃあとらっくのうしろ|うしろ||laneTop:42 laneLow:34 mClose:24|0
16|おおっみぎだけがらっがらじゃん|ガラッガラ||empty:48 kFront:52|0
17|ちょっとくらいとおってもいいだろ|ちょっとくらい||kIn:36 dart:32 dartLow:32|0
18|えっそこきゅうきゅうしゃのみち|救急車の道||passBy:36 mLeft:32 dartLow:32|0
19|あれっすすすめねえ|進めねぇ||stopLow:48 kFront:52|0
20|まえのくろいくるまきゅうきゅうしゃがとおれません|通れません||nose:30 speaker:24 kEars:24 blockWave:22|0
21|ひだりによってください|左||speaker:46 kEars:54|0
22|わわかったってえ|わかったって||kFront:36 giveWay:36 giveLow:28|0
23|きゅうきゅうしゃにゆずりませんでしたね|ゆずりません||pFace:44 roadside:28 ticket:28|0
24|ろろくせんえん|6千円||kClose:1|0
25|ちょっととおっただけだろお|ちょっと||kStand:52 glare:48|0
26|ちょっとがたけえよお|高ぇ||kSky:38 zoom:62|0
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
SPLIT = {"7": "今度は、", "16": "右だけ", "13": "寄って…", "20": "黒い車！"}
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
    end = round(t + len(y) / R + {'10': .10, '21': .08}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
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
for n, x, d in (("2", "その1　2車線とも渋滞", 2.4), ("7", "その2　止まった渋滞", 2.4), ("11", "その3　交差点の中", 2.4), ("14", "その4　一方通行", 2.2), ("15", "左でふさぐ時は、右へ", 2.2), ("16", "みんなで空けた道", 1.8), ("23", "緊急車妨害等違反", 2.2), ("24", "反則金6,000円・1点", 1.6)): cap(n, vt[n]["start"] + .05, min(vt[n]["end"], vt[n]["start"] + d), "note" + n, x)
cap("26", vt["26"]["end"] - .55, T, "result", "「ちょっとくらい」で、救急車が止まる。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
