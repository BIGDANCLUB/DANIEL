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
2|あらうしろからきたわ|後ろから||mirror:52 tSide:48|0
3|おさきにどうぞ|どうぞ||tFront:52 stop:48|0
4|うおっなんでとまるんだよ|止まるんだよ|4|chain:48 manF:52|0
5|きゃっあぶない|危ない||chain2:54 mF:46|0
6|どうぞどうぞ|どうぞ||tWin:52 rearClose:48|0
7|いやさきにいけよ|先に行けよ||full:50 manF:50|0
7b|わたしってやさしいわあ|優しいわあ||tClose:40 tSide:30 rear:30|0
8|あらまってるひとがいるわ|待ってる人|3|junction:52 tSide:48|0
9|はいどうぞ|どうぞ||tFront:1|0
10|えっそっちがゆうせんですよ|優先|3|wakiF:38 mouth:28 wakiWin:34|0
11|いいのよごえんりょなく|ご遠慮なく||tFront:54 junction:46|0
12|うわっ|うわっ||cross:62 wakiF:38|0
13|まあらんぼうなうんてんね|乱暴|3|tSide:38 cross:28 tFront:34|0
13b|あんたのせいだよ|あんたのせい||manF:56 behind:44|0
14|あらでたいのねどうぞ|どうぞ|9|shop:36 tFront:32 shopNear:32|0
15|えっなんだいいれるの|何台||shopHigh:50 mF:50|0
16|ああっあかになった|赤になった||red:46 manF:54|0
17|あらわたりたいのね|渡りたい|3|tFront:36 stopWide:34 tWin:30|0
19|えっわたりませんけど|渡りません||busF:40 busWide:26 stopWide:34|0
20|いいのよまってるから|待ってる||tFront:36 busWide:30 tWin:34|0
21|ばすをまってるんです|バス|4|busWide:58 sign:42|0
22|そこばすていですよお|バス停||mF:58 sign:42|0
23|まがりたいのねどうぞ|どうぞ|8|face2face:36 tFront:32 tWin:32|0
24|いえいえそちらからどうぞ|そちらから||uF:1|0
25|うわっ|うわっ||turnTop:60 uF:40|0
26|あらおさきにどうぞ|お先に|3|tWin:52 tFront:48|0
27|どっちなんですか|どっち||face2face:46 uF:54|0
28|もうふつうにはしってくれ|普通に|3|manF:38 behind:26 manSide:36|0
29|いつもならごふんなのに|5分|6|line:34 mF:36 mClose:30|0
30|やっとぬけた|抜けた||overtake:62 manSide:38|0
32|きょうもいいことしたわ|いい事|4|tClose:36 end:64|0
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
    if n == "札なし":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + 1.15, 4); voices.append(dict(n="23", who="", start=t, end=end, cue=dict(n="23", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .2 if not i else round(end + (GAP if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R + {'4': .05, '5': .20, '12': .55, '25': .45, '27': .20}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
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
for n, x in (("3", "急に減速"), ("5", "あわや、追突"), ("8", "こちらが、優先道路"), ("12", "あわや、衝突"), ("15", "1台のつもりが、3台"), ("17", "横断歩道は、ありません"), ("21", "ここは、バス停"), ("23", "直進が、優先"), ("25", "あわや、衝突"), ("29", "5分の道に、20分")): cap(n, vt[n]["start"] + .05, vt[n]["end"], "note" + n, x)
c = [s for s in shots if s["n"] == "32" and s["name"] == "end"][0]; cap("32", c["start"] + .40, T - .08, "result", "本人は、大満足。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
