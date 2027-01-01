"""DM-024 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
3|ひさしぶりのきものうれしいな|着物||orbit:1|0
4|あるいていこっと|歩いて||orbit:1|0
1|きものではつもうでばえるわあ|着物||selfie:43 twirl:57|0
2|あるくとかぜったいむり|絶対無理||kWalk:1|0
5|このままくるまでいっちゃお|車||kSit:58 kid:42|0
6|えっきものでうんてんするの|着物で運転||mWalk:60 mGo:40|0
7|ちょっとそでがじゃま|袖||sleeve:60 kFront:40|0
8|おびでせなかがつかない|帯||side:54 kFront:46|0
9|もうぞうりがすべる|草履||slip:58 kFront:42|0
10|ふうついたいいおてんき|着いた||torii:46 mBow:54|0
11|ああいてるここにとめよ|空いてる||lotIn:58 kFront:42|0
12|あれぶれえきどこ|ブレーキ||kFront:52 pedal:48|0
13|これだえい|これだ||pedal:1|0
14|きゃあちがうちがうとまってえ|違う違う||kFront:34 dash:25 crash:41|0
20|なきたいのはこっちよ|泣きたい||kid:54 kFront:46|0
25|だいじょうぶですかおけがは|お怪我||pRun:62 bent:38|0
16|はあなんでさくがあるのよ|柵||kPoint:58 duo:42|0
26|さくはずっとまえからありますよ|ずっと前から||pCalm:1|0
27|こんなところにつくるほうがわるいでしょ|作るほうが悪い||kYell:56 duo2:44|0
28|あくせるをふみましたよね|アクセル||pJito:1|0
18|ぞうりのせいよ|草履のせい||kSulk:1|0
29|うわあぎゃくぎれしてる|逆ギレ||far:46 mJito:54|0
30|けいさつにれんらくしますしゅうりだいもおねがいしますね|修理代||pCalm:52 kGlare:48|0
22|ええっしゅうりだい|修理代||kShock:1|0
19|あるいてきてよかった|歩いて来て||mSigh:1|0
24|もうさいあく|最悪||kFold:46 end:54|0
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
GAP = .12; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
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
    if prev: prev["t1"] = round(t + over + .02, 4) if over < 0 else t   # 日付が変わる所は、声より先に画を出す
    prev = dict(n=n, body=body, t0=0 if not i else round(t + over + .02, 4) if over < 0 else t, t1=None); voices[-1]["cue"] = prev
    if SPLIT.get(n):   # 長い解説は、息つぎの所で字幕を2枚に分ける
        i = txt.index(SPLIT[n]) + len(SPLIT[n]); f = i / len(txt); q = np.flatnonzero(v < ref * .12); q = q[(q > len(v) * (f - .16)) & (q < len(v) * (f + .16))]; m = round(t + (float(np.median(q)) if len(q) else len(v) * f) / 100, 4)
        for z, (c0, c1, tx) in enumerate(((t, m, txt[:i]), (m, end + .03, txt[i:]))): cap(n, c0, min(c1, c0 + 2.46), "talk" + n + "_" + "12"[z], tx.rstrip("、") if not z else tx, hi if hi in tx else "")
    else: cap(n, t, min(end + .03, t + 2.46), "talk" + n, txt, hi, 1 if over > 0 else 0)
    if over > 0: caps[-2]["up"] = True
TAIL = 1.9      # 最後の叫びのあと、引ききって札を見せる
T = np.ceil((end + TAIL) * 30) / 30; prev["t1"] = round(T, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
cap("25", vt["25"]["end"] - .75, vt["16"]["start"] + .95, "note16", "けが人は いません")
cap("24", vt["24"]["end"] + .02, T, "result", "着物の日は、歩こう。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
