"""DM-012 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|がむいっこねちゅうしゃけんちょうだい|駐車券|6|item:32 tTill:40 till2:28|0
2|ははいどうぞ|どうぞ||cTill:60 till2:40|0
3|さびよういんいってこよお|美容院||pass:38 tWalk:34 store:28|0
4|もやしひとふくろはいちゅうしゃけん|駐車券|6|item:34 tTill:40 cTill:26|0
5|つぎわおともだちとらんちい|ランチ|3|tWalk:58 theCar:42|0
6|あめいっこもうわかるわよね|わかるわよね|5|item:28 tTillClose:44 cTill:28|0
7|ぜんぜんあかないな|空かない||gFront:58 line:42|0
8|あのくるまあさからずっと|朝から|4|cOut:42 theCar:30 plan:28|0
9|おきゃくさまおまちください|お待ちください|4|chase:1|0
10|おかいもののあいだだけでおねがいします|お買い物の間|10|sign:34 bMid:36 duo:30|0
11|ええわたしおきゃくさんよ|お客さん||tMid:55 tClose:45|0
12|ほらちゃんとかってるじゃない|買ってる||tMid:38 bClose:24 duo:38|0
13|えっさんかいできゅうじゅうはちえん|98円||bClose:40 tMid:30 line:30|0
15|あっそじゃかいちゃお|書いちゃお||tClose:1|0
16|てんいんににらまれました|にらまれました||carT:48 app:52|0
17|にらんでません|にらんでません||cClose:1|0
18|やさいがぜんぶしなびてます|しなびてます|6|carTside:34 app:36 carT:30|0
19|けさのとれたてです|とれたて||bVeg:48 veg:52|0
20|ちゅうしゃじょうもせまいです|せまい||carT:34 app:36 carWide:30|0
21|それおきゃくさまのくるまです|お客様の車|3|cOut:34 theCar:36 line:30|0
22|はいほしひとつあははは|星1つ|8|carT:34 app:34 carTside:32|0
23|ふうかいたかいた|書いた||carWide:45 carT:55|0
24|むりょうけんさんまいもあるのよお|3枚|4|gate:36 carT:36 carTside:28|0
25||||machine:1|0
26|よよんせんはっぴゃくえん|4800円||machine:36 carT:36 carTside:28|0
27|がむなんこかえるのよお|何個|3|carTside:52 carT:48|0
28|ありがとうございました|ありがとう|6|bow:1|0
29|ほしぜろよお|ゼロ||gate:44 end:56|0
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
GAP = .07; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    if n == "25":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + .80, 4); voices.append(dict(n="25", who="", start=t, end=end, cue=dict(n="25", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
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
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
for n, t in (("2", "1時間 無料"), ("4", "2回目"), ("6", "3回目"), ("8", "5時間 停めっぱなし"), ("21", "せまくしている車"), ("23", "3時間後")):
    a = vt[n]["start"] + .05; b = min(vt[n]["end"], a + 2.4)
    if n in ("8", "21"): q = [q for q in shots if q["n"] == n and q["name"] == "theCar"][0]; a = q["start"]; b = b if n == "8" else q["end"]
    cap(n, a, b, "note" + n, t)
q = [s for s in shots if s["n"] == "25"][0]; cap("25", q["start"] + .02, q["end"], "note25", "無料時間、終了")
c = [s for s in shots if s["n"] == "29" and s["name"] == "end"][0]; cap("29", c["start"] + .40, T - .08, "result", "節約、大失敗。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
