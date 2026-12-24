"""DM-009 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|すいませんよってもらえます|寄って|6|nose:38 kWin:62|0
2|すれちがえねえから|すれ違えねぇ||noseSide:48 kFront:52|0
3|はそっちがよせなよ|そっちが||over:40 rFront:60|0
4|こっちはもうよれねえ|寄れねぇ||wall:50 tire:50|0
5|あいてんだからよせろって|空いて||spaceTop:32 space:32 kIn:36|0
6|そっちはいれってとおれねえよ|通れねぇ|8|kRage:38 kSpace:28 rClose:34|0
7|なれてないからむり|無理||rFront:55 rSide:45|.18
8|あんたがさがってくんない|下がって||rClose:55 rWin:45|0
9|さがれねえようしろこうさてんだぞ|交差点|7|kIn:28 avenue:40 crossTop:32|0
10|ばっくしてよけりゃとおれんだろ|通れんだろ|10|kFront:34 space:36 kClose:30|0
11|だからさがれって|下がれ||kRage:50 kFront:50|0
12|なれてないからむりさがって|無理|10|rSide:36 rClose:34 kFront:30|.20
13|ばかこうさてんにどうばっくすんだよ|交差点|3|kClose:34 avenueLow:38 kIn:28|0
14|そっちなんにもねえだろ|なんにもねぇ||kIn:48 gapLow:52|0
15|うしろみえないからむり|見えない||rFront:52 rWin:48|0
16|すもおくはってっからだろ|スモーク||rBack:55 rBackNear:45|.20
17|みえねえくるまでこうどうでてくんな|公道|7|kRage:32 rFront:26 kClose:42|0
18|はなんでわたしがおこられんの|なんで|2|rSide:46 rClose:54|-.35
19|あんたがさがんなおとこなんだから|男なんだから|9|rPoint:36 rClose:34 kFront:30|0
20|だからうしろはねえ|後ろはねぇ||kFront:100|.18
21|こっちにうしろはねえんだよ|後ろはねぇ||kFront:30 crossTop:34 kClose:36|0
22|そこはいればみんなはっぴい|ハッピー|6|kFront:36 space:28 kIn:36|0
23|はいもうかいけつな|解決||kIn:40 kFront:34 rFront:26|0
24|むり|無理||rClose:42 rWin:58|-.55
25|なんでだよおお|なんでだよ||kClose:52 end:48|-.62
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
GAP = .09; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .2 if not i else round(end + (GAP if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R, 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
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
put("26", "end:1", prev["t1"], T)
vt = {v["n"]: v for v in voices}
cap("5", vt["5"]["start"] + .05, vt["5"]["start"] + (vt["6"]["start"] - vt["5"]["start"]) * .66, "note5", "寄れば、2台通れる")
c9 = [s for s in shots if s["n"] == "9" and s["name"] == "avenue"][0]; cap("9", c9["start"] + .03, vt["10"]["start"], "note9", "真後ろは、十字路")
c25 = [s for s in shots if s["n"] == "25" and s["name"] == "end"][0]; cap("25", c25["start"], T - .08, "result", "1ミリも、動かない…")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
