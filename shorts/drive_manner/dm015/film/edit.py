"""DM-015 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|きょうもひとにしんせつに|親切に|4|rear:46 tFront:54|0
2|あらうしろからきたわ|後ろから||mirror:54 tSide:46|0
3|おさきにどうぞ|どうぞ||tFront:52 stop:48|0
4|うおっなんでとまるんだよ|止まるんだよ|4|chain:48 manF:52|0
5|あぶない|危ない||chain2:58 ladyF:42|0
5b|ぶつかるだろ|ぶつかる||manSide:1|0
6|どうぞどうぞ|どうぞ||tWin:1|0
7|いやさきにいけよ|先に行けよ||full:50 manF:50|0
7b|わたしってやさしいわあ|優しいわあ||tClose:60 rearClose:40|0
8|あらまってるひとがいるわ|待ってる人|3|junction:52 tSide:48|0
9|はいどうぞ|どうぞ||tFront:1|0
10|えっそっちがゆうせんですよ|優先|3|wakiF:50 mouth:50|0
11|いいのよごえんりょなく|ご遠慮なく||tFront:54 junction:46|0
12|うわっ|うわっ||cross:62 wakiF:38|0
13|まあらんぼうなうんてんね|乱暴|3|tSide:52 cross:48|0
13b|あんたのせいだよ|あんたのせい||manF:56 behind:44|0
17|あなたもどうぞ|どうぞ||stream:1|0
18|そちらもどうぞ|どうぞ||tFront:50 streamHigh:50|0
19|なんだいいれるき|何台||ladyF:54 stream:46|0
19b|もうまちがからっぽだよ|空っぽ|3|streamHigh:42 manF:58|0
14|あおだけどおさきにどうぞ|青だけど|5|signal:46 tWin:54|0
15|あおあおだって|青だって||manF:56 let:44|0
16|またあかになった|赤になった||signal:50 manF:50|0
16b|あらあかしんごうひとやすみね|ひと休みね|7|tClose:60 rear:40|0
20|はとさんもどうぞ|ハトさん||birdPov:46 tFront:54|0
21|はと|ハト||manF:56 bird:44|0
22b|ゆっくりでいいのよ|ゆっくりで||bird:50 tClose:50|0
22|あるいたほうがはやい|早い||birdWide:50 ladyF:50|0
23||||plan:1|0
24|おねがいだからすすんでくれえ|進んでくれ|7|manF:54 behind:46|0
25|まあおれいをいってるわ|お礼|3|tWin:52 tFront:48|0
26|いいのよおれいなんて|いいのよ||tFront:1|0
27|きょうもいいことしたわ|いい事|4|tClose:36 end:64|0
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
GAP = .11; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    if n == "23":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + 1.15, 4); voices.append(dict(n="23", who="", start=t, end=end, cue=dict(n="23", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .2 if not i else round(end + (GAP if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R + {'4': .05, '5': .25, '12': .60, '21': .15}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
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
q = [s for s in shots if s["n"] == "23"][0]; cap("23", q["start"] + .02, q["end"], "note23", "進んだのは、200メートル")
for n, x in (("3", "急に減速"), ("5", "あわや、追突"), ("8", "こちらが、優先道路"), ("12", "あわや、衝突"), ("16", "3回目の、赤"), ("22", "1時間後")): cap(n, vt[n]["start"] + .05, vt[n]["end"], "note" + n, x)
c = [s for s in shots if s["n"] == "27" and s["name"] == "end"][0]; cap("27", c["start"] + .40, T - .08, "result", "本人は、大満足。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
