"""DM-018 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|くるまがたくさんならべばそれはもうじゅうたいです|渋滞||drop:30 dropLow:24 dropWide:26 flowNear:20|0
2|しかしならべただけではみんなおなじはやさではしります|同じ速さ||flow:28 flowNear:24 right:26 rightLow:22|0
3|そこでゆずりすぎしゃりょうおついかします|ゆずりすぎ車両||place:52 placeNear:48|0
4|おさきにどうぞ|どうぞ||tFront:54 alleyLow:46|0
5a|あなたもどうぞ|あなたも||tClose:50 alley:50|0
5|なんだいいれるんだよ|何台||alleyTop:52 manF:48|0
6|これがゆずりすぎです|ゆずりすぎ||alley:50 alleyTop:50|0
7|さらにあおしんごうもむしさせます|青信号||headSig:38 sig:30 sigPov:32|0
8|まあきれいなおはな|お花||tSide:50 flower:50|0
9|あおあおですよお|青||sigPov:44 ladyF:56|0
10a|あらもうあかだわ|もう赤||tFront:52 sigPov:48|0
10|これがあおしんごうむしです|青信号無視||headLow:46 longQ:54|0
11|しかしみぎのしゃせんはまだながれています|右の車線||right:38 rightLow:30 flowNear:32|0
12|そこであおりうんてんおついかします|あおり運転||van:52 vanNear:48|0
13|おせえんだよ|おせぇ||kFront:56 gap:44|0
13b|ちかいちかいちかいって|近い||manSide:52 gapTop:48|0
14|これがしゃかんむしです|車間無視||gapTop:46 brakes:54|0
15|どけどけ|どけ||kIn:46 weave:54|0
16|きゃっあぶない|危ない||cut:42 ladyF:58|0
16b|あいずだすわけねえだろ|出すわけ||kFront:100|0
17|これがあいずむしです|合図無視||weaveTop:52 weaveLow:48|0
18|しあげにつまったこうさてんへはいらせます|つまった交差点||cross:36 vanWait:32 kIn:32|0
19|いけるいけるあれ|行ける||kIn:20 enter:40 kFront:40|0
20|これがこうさてんふさぎです|交差点ふさぎ||crossTop:52 boxLow:48|0
20b|うごけないんだけど|動けない||ladySide:1|0
21|かんせいですよんほうこうすべてとまりました|完成||crossTop:26 boxLow:20 grand:54|0
21c|じゅうたいのながさわさんきろです|3キロ||far:1|0
21b|といれげんかいだ|限界||manF:1|0
22|しかしつくったにだいもでられません|出られません||both:1|0
23|だれだよじゅうたいつくったの|誰だよ||kFront:54 boxLow:46|0
24|ほんとめいわくよねえ|迷惑||tFront:54 longQ:46|0
25|にだいおとりのぞくとじゅうたいわきえました|渋滞は消えました||lift:44 out:32 headLow:24|0
26|あっうごいた|動いた||mF:1|0
28|ざいりょうわこのにだいでした|この2台||bothLow:1|0
27|しかし|||dropLoop:1|0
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
SPLIT = {"1": "並べば", "2": "だけでは", "11": "車線は", "18": "交差点へ", "21": "完成です。", "25": "のぞくと"}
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
    end = round(t + len(y) / R + {'16': .10, '19': .15, '21': .25, '26': .10}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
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
LOOP = 0.07      # 「しかし、」のあとの間。冒頭の 0.2 秒と合わせて、続けて読んだ時と同じ間にする
T = np.ceil(end * 30) / 30; prev["t1"] = round(T, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
for n, x in (("6", "原因1　ゆずりすぎ"), ("10", "原因2　青信号無視"), ("14", "原因3　車間無視"), ("16", "あわや、追突"), ("17", "原因4　合図無視"), ("20", "原因5　交差点ふさぎ"), ("21", "大渋滞、完成")): cap(n, vt[n]["start"] + .05, min(vt[n]["end"], vt[n]["start"] + 2.5), "note" + n, x)
caps = [c for c in caps if c["art"] != "talk28"]; cap("28", vt["28"]["start"] + .05, vt["28"]["end"], "result", "材料は、この2台。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
