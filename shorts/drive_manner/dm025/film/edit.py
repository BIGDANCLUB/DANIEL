"""DM-025 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|ゆきなんかはしりゃおちる|走りゃ落ちる||lot:48 sFront:52|0
2|えっやねのゆきそのまま|そのまま||mBrush:46 mFace:54|0
3|まえだけみえりゃいいんだよ|前だけ||hole:30 holeEye:30 kFront:40|0
4|よしぜんぶおとせた|全部||mClean:48 mFace:52|0
5|ほらよゆうじゃねえか|余裕||run:54 kFront:46|0
6|うわっゆきがとんできた|雪が||rear:42 manPov:58|0
7|まえがみえないよ|見えない||manPov:40 manF:60|0
8|うしろなんかしるかよ|知るか||kIn:1|0
9|やねにゆきのやまがのってる|雪の山||pile:46 ladyF:54|0
10|しゃかんひろめにあけとこう|広めに||gap:46 mFront:54|0
11|だんぼうさいこうだな|最高||kFront:50 patrol:50|0
12|あっゆきが|雪が||creep:50 mFront:50|0
13|なんだよあかかよ|赤||red:40 kFront:60|0
14|うわっ|||slide:1|0
15|まえがまっしろじゃねえか|真っ白||slideTop:24 white:40 kFront:36|0
16|わいぱあうごけよ|動けよ||wiper:54 kFront:46|0
17|おれたあ|折れた||wiper:45 kHair:55|0
18|しんごうあおですよ|青||green:46 manF:54|0
19|みえねえんだよ|見えねぇ||kWin:1|0
20|うごかないでさきにゆきをおとしましょう|先に、雪||cops:46 pFront:54|0
21|だからはしりゃおちるって|走りゃ落ちる||kWin:54 cops:46|0
22|はいまえにおちましたね|前に||pPoint:54 wiper:46|0
23|きゅうせんえんゆきで|9千円||paper:40 sYell:60|0
24|つめてえ|冷てぇ||cold:1|0
25|すぐにおわったのに|すぐに||pass:42 mFront:58|0
26|よしこれでおわったあ|終わった||joy:52 sJoy:48|0
無言||||branch:26 sSnow:44 end:30|0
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
SPLIT = {}
GAP = .09; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    if n == "無言":                                # セリフなし：枝の雪が落ちて、だまって立つ
        prev["t1"] = round(end + .06, 4); t = prev["t1"]; end = round(t + 3.3, 4); voices.append(dict(n="27", who="", start=t, end=end, cue=dict(n="27", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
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
    if prev: prev["t1"] = round(t + over + .02, 4) if over < 0 else t   # 日付が変わる所は、声より先に画を出す
    prev = dict(n=n, body=body, t0=0 if not i else round(t + over + .02, 4) if over < 0 else t, t1=None); voices[-1]["cue"] = prev
    if SPLIT.get(n):   # 長い解説は、息つぎの所で字幕を2枚に分ける
        i = txt.index(SPLIT[n]) + len(SPLIT[n]); f = i / len(txt); q = np.flatnonzero(v < ref * .12); q = q[(q > len(v) * (f - .16)) & (q < len(v) * (f + .16))]; m = round(t + (float(np.median(q)) if len(q) else len(v) * f) / 100, 4)
        for z, (c0, c1, tx) in enumerate(((t, m, txt[:i]), (m, end + .03, txt[i:]))): cap(n, c0, min(c1, c0 + 2.46), "talk" + n + "_" + "12"[z], tx.rstrip("、") if not z else tx, hi if hi in tx else "")
    else: cap(n, t, min(end + .03, t + 2.46), "talk" + n, txt, hi, 1 if over > 0 else 0)
    if over > 0: caps[-2]["up"] = True
TAIL = 0      # 最後は無言の画で終わる
T = np.ceil((end + TAIL) * 30) / 30; prev["t1"] = round(T, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
sh = lambda n, name: next(c for c in shots if c["n"] == n and c["name"] == name)
cap("23", vt["23"]["start"] + .05, vt["23"]["end"] + .03, "note23", "安全運転義務違反の場合／反則金 9,000円・2点")
cap("26", vt["26"]["start"], vt["26"]["start"] + 2.3, "note26", "通報から 1時間後")
cap("27", sh("27", "sSnow")["start"] + .25, sh("27", "sSnow")["end"], "talk27", "………")
cap("27", sh("27", "end")["start"] + .10, T, "result", "となりの車は、10分でした。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
