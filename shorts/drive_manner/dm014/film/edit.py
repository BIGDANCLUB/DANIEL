"""DM-014 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|さあんぜんうんてんでかえりましょ|安全運転|3|rear:38 tFront:36 rearClose:26|0
2|あらあいいてんき|いい天気||pov:34 tClose:40 tWin:26|0
3|なんかかちかちいってるわね|カチカチ|4|meter:40 tSide:34 meter:26|0
4|んとまるのか|止まる||manView:50 manF:50|0
5|とまんねえのかよ|止まんねぇ||manSide:45 manView:55|0
5b|きゃっあぶない|危ない||chain:54 mF:46|0
6|どっちなんだよお|どっち||rearClose:46 manF:54|0
7|あかわちゃあんととまる|ちゃ〜んと|3|signal:36 tFront:38 rearClose:26|0
8|えっこしょうしてるの|故障||mF:44 behind:30 mClose:34|0
9|みぎいれてくださあい|入れてくださ〜い|2|mF:40 merge:60|0
10||||plan:1|0
11|きょうわすいてるわあ|すいてるわ〜||empty:40 tClose:36 plan:24|0
12|まっとばしちゃって|飛ばし||pass:42 tWin:58|0
13|あぶないわねえ|危ないわねぇ〜||pass:42 tFront:58|0
14|わたしをみならってほしいわあ|見習って|3|tClose:58 rear:42|0
15a|うおっ|うおっ||cut:1|0
15|はいるならいえよお|言えよ〜||manF:44 cutTop:56|0
16|ちゃんとだしたわよお|出したわよぉ||tFront:58 change:42|0
17|えっどっち|どっち||zebra:52 walker:48|0
17b|うわあっ|うわぁっ||jump:1|0
18|しょしょうしょうおまちください|お待ちください|5|busF:42 busman:58|0
19|あらおさきにい|お先に〜||busPass:48 tFront:52|0
19b|ちかいちかいちかい|近い〜||squeeze:52 mF:48|0
20|みんなついてくるわね|ついてくる||tSide:34 line:40 mirror:26|0
21|にんきものかしらあ|人気者||tClose:56 line:44|0
22|はざあどついてますよお|ついてますよ〜|5|mF:58 rearClose:42|0
23|はざあどお|ハザードー||manF:55 rearClose:45|0
24|えっわたしわかいって|若い|3|tWin:44 tFront:56|0
25|やあだもうう|や〜だ||tFront:56 tWin:44|0
25b|まえまえみろお|見ろ〜||weave:62 manF:38|0
26|きょうもあんぜんうんてんだったわ|安全運転|4|rear:40 tClose:60|0
26b|ぜんぜんあんぜんじゃないです|安全じゃない|3|mClose:56 line:44|0
27|みんなうんてんがあらいわあ|荒いわぁ〜|4|mirror:26 tFront:28 end:46|0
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
    if n == "10":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + .95, 4); voices.append(dict(n="10", who="", start=t, end=end, cue=dict(n="10", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .2 if not i else round(end + (GAP if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R + {'5b': .60, '15a': .22, '17b': .25}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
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
q = [s for s in shots if s["n"] == "10"][0]; cap("10", q["start"] + .02, q["end"], "note10", "右だけ、大渋滞")
for n, x in (("6", "5分後"), ("5b", "あわや、追突"), ("15", "合図が、伝わらない"), ("17b", "歩行者が、いるのに"), ("25b", "手ばなし運転")): cap(n, vt[n]["start"] + .05, vt[n]["end"], "note" + n, x)
c = [s for s in shots if s["n"] == "27" and s["name"] == "end"][0]; cap("27", c["start"] + .40, T - .08, "result", "本人は、気づいていない。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
