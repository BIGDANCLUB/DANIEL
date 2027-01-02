"""DM-028 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|れんたかあのくせにおせえんだよ|おせぇんだよ！||first:58 mShout:42|0
2|えっちかい|近い…||back:48 mina:52|0
3|ぶつけたらたいへんだぞどけよ|大変だぞ？||mClose:52 mSide:48|0
4|せえげんそくどまもってるのに|制限速度||limit:42 meter:22 mina2:36|0
5|ほらびびってんのか|ビビってんのか！||gapTop:30 gapLow:30 laugh:72|-1.15
6|きゃあっ|きゃーっ！||hit:50 minaCry:50|0
7|あっやべっ|やべっ！||mYabe:1|0
8|そっちがぶつけたんだろ|そっちが||yell:54 lock:46|0
9|れんたかあのしゅうりだいたけえぞ|修理代||mGrin:54 between:46|0
10|じこですけえさつおねがいします|警察||mina110:58 phone:42|0
11|げっけえさつ|警察！？||patrol:46 mShock:54|0
12|どられこまえもうしろもついてます|前も後ろも||minaPol:36 dcam:32 rcam:32|0
14|あおりうんてんのうたがいがあります|あおり運転||recRear:28 recFront:28 mSweat:24 police:62|-2.3
15|めんきょとりけしのたいしょおです|免許取り消し||two:50 mPale0:50|0
16|ほしょおぷらんでごふたんわれええんです|0円||minaCall:54 plan:46|0
17|えっれええん|0円！？||minaHappy:1|0
18|じゃあおれもれええんだよな|俺も0円||mCall:1|0
19|しゅうりだいわあなたにせえきゅうします|あなたに請求||bill1:48 mBill:52|0
20|かせなかったあいだのそんがいもです|損害||bill2:46 mShake:54|0
21|おれにんいほけんはいってねえ|入ってねぇ…||mQuiet:1|0
22|ぶつけたらたいへんですね|大変ですね…||scar:38 mLook:32 minaSoft:90|-1.6
23|たいへんなのおれじゃねえか|俺じゃねぇかぁ〜！||yellE:42 end:58|0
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
SPLIT = {"1": "レンタカーのくせに、", "3": "ぶつけたら、大変だぞ？", "5": "ほら、", "9": "レンタカーの修理代、", "10": "事故です。", "12": "ドラレコ、", "16": "補償プランで、", "19": "修理代は、", "21": "俺、任意保険…"}
GAP = .09; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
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
TAIL = 1.45    # 札を読む時間
T = np.ceil((end + TAIL) * 30) / 30; prev["t1"] = round(T, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
sh = lambda n, name: next(c for c in shots if c["n"] == n and c["name"] == name)
cap("7", vt["7"]["end"] + .03, vt["8"]["start"] + 1.0, "note7", "けが人なし")
cap("16", vt["16"]["start"] - .05, vt["16"]["end"], "note16", "後日")
q = [c for c in shots if c["n"] == "14"]; cap("14", q[0]["start"], q[0]["end"], "noteRecR", "後ろのドラレコ"); cap("14", q[1]["start"], q[1]["end"], "noteRecF", "前のドラレコ")
e0 = sh("23", "end")["start"]; cap("23", e0 + .25, e0 + .95, "noteCard", "レンタカーの女性 負担0円"); cap("23", e0 + .95, T, "result", "あおった男 全部、自腹")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
