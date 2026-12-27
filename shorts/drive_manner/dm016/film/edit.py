"""DM-016 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|んなんかこおひいのみたいきぶん|コーヒー||kFront:44 road:36 kSide:36 kClose:44|0
2|でもなににしよお|何に||kFront:50 rear:46|0
3|あっここでいいや|ここ||signRoad:52 kFront:48|0
4|ええどれにしよお|どれに||board:36 kWin:34 kFront:34|0
5|ごちゅうもんどうぞ|ご注文||mic:46 cFront:54|0
6|まっていまみてるから|待って||kWin:54 boardClose:46|0
7|ばあがあやっぱちきん|チキン||boardClose:34 kMenu:36 board:32 kFront:46|0
8|ちきんですね|チキン||cFront:1|0
9|あまってだいえっとちゅうだった|ダイエット中|6|kWin:36 kClose:32 kFront:34|0
10|きめてからならんでくれ|決めてから|6|lane:46 manF:54|0
11|ねえおすすめは|おすすめ||kFront:60 mic:40|0
12|ちいずばあがあがいちばんにんきです|一番人気|9|cClose:38 boardClose:32 cFront:32|0
13|ええちいずのきぶんじゃない|気分じゃない|3|kWin:36 kClose:32 kFront:34|0
14|おひるやすみおわっちゃう|終わっちゃう|5|ladyF:36 laneBack:30 ladyWin:34|0
15||||plan:1|0
16|あぶない|危ない||chain:52 spill:48|0
17|はやくきめてくれ|決めてくれ||manWin:50 manF:50|0
18|はえらぶけんりあるんですけど|選ぶ権利|2|kFront:30 kWin:34 kClose:36|0
19|そおだともだちにきいてみよお|友だち|4|kFront:62 kWin:40|0
20|もしもしなにがおいしい|何がおいしい|6|kFront:38 lane:30 kWin:34|0
21|あのうしろのおきゃくさまが|後ろのお客様|3|cClose:36 laneBack:30 staff:34|0
22|せかさないできゃくなんだけど|客なんだけど|7|kClose:36 kWin:32 kFront:34|0
23|もおいいです|いいです||ladyWin:46 leave:54|0
24|ぽてとがしなしなに|しなしな||fries:34 bFront:36 staff:32|0
25|よおしきめた|決めた||kFront:1|0
26|はいっどおぞ|どうぞ||staff:1|0
27|こおひいのえすひとつ|S1つ||coffee:46 kWin:54|0
28|いじょおですか|以上||cClose:1|0
29|いじょおでえす|以上||kFront:1|0
30|こおひいだけ|コーヒーだけ||manF:54 manSide:46|0
31|ちゃんとかってくださったので|買って|5|bFront:54 staff:46|0
32|ありがとおございました|ありがとう|6|pick:1|0
33|んふつうのあじね|普通の味||kFront:30 kClose:42 end:60|0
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
SPLIT = {"1": (7, 4), "7": (5, 5)}; GAP = .09; t = .2; end = 0; cut = 0; prev = None; rows = [r.split("|") for r in CUES]
for i, (n, yomi, hi, br, body, over) in enumerate(rows):
    if n == "15":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + 1.15, 4); voices.append(dict(n="15", who="", start=t, end=end, cue=dict(n="15", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
    r = rec[n]; over = float(over)          # 正の数＝前の声にかぶせる秒、負の数＝間
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src / r["file"]), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    p = np.pad(x, (0, -len(x) % 240)); pw = np.sqrt((p.reshape(-1, 240) ** 2).mean(1)); live = np.flatnonzero(pw > min(.004, .035 * pw.max())); a, b = int(live[0]), int(live[-1]) + 1
    y = p[a * 240:b * 240].copy(); y[:36] *= np.linspace(0, 1, 36); y[-36:] *= np.linspace(1, 0, 36)
    t = .2 if not i else round(end + (GAP if over <= 0 else 0) - over, 4) if over >= 0 else round(end - over, 4)
    end = round(t + len(y) / R + {'16': .30, '33': 1.10}.get(n, 0), 4); v = pw[a:b]; voices.append(dict(n=n, who=r["who"], file=r["file"], text=r["text"], start=t, end=end, trim10ms=[a, b])); arr[n] = y
    ph = phone(yomi); ref = np.percentile(v, 86); rms = np.sqrt(np.convolve(v * v, np.ones(5) / 5, "same"))
    amp = np.clip((rms / ref) ** .62, 0, 1) * np.clip((v / ref - .037) * 10, 0, 1); pos = np.cumsum(v > ref * .06); pos = pos / max(1, pos[-1])
    mouth[n] = [[ph[min(len(ph) - 1, int(q * len(ph)))], round(float(g), 3)] for g, q in zip(amp, pos)]
    txt = r["text"]; assert hi in txt, n
    if br: txt = txt[:int(br)] + "／" + txt[int(br):]
    if prev: prev["t1"] = t if over < 0 or over == 0 else t   # 画は次の声の頭で切りかえる
    prev = dict(n=n, body=body, t0=0 if not i else t, t1=None); voices[-1]["cue"] = prev
    if n in SPLIT:                         # 長いセリフの字幕は、間で2つに分ける
        c, k = SPLIT[n]; m = t + (a + 0) * 0 + float(np.argmax(pos >= k / len(ph))) * .01; cap(n, t, m, "talk" + n + "a", r["text"][:c], ""); cap(n, m, end + .03, "talk" + n + "b", r["text"][c:], hi)
    else: cap(n, t, min(end + .03, t + 2.46), "talk" + n, txt, hi, 1 if over > 0 else 0)
    if over > 0: caps[-2]["up"] = True
T = np.ceil((end + .95) * 15) / 15; prev["t1"] = round(end + .10, 4)
for v in voices:
    c = v.pop("cue"); hold = 0
    put(c["n"], c["body"], c["t0"], c["t1"])
shots[-1]["end"] = float(round(T, 5))   # 最後の引きの画は、1回でつなげて引く
vt = {v["n"]: v for v in voices}; voices = [v for v in voices if v["who"]]
q = [s for s in shots if s["n"] == "15"][0]; cap("15", q["start"] + .02, q["end"], "note15", "列が、道路まで")
for n, x in (("10", "5分経過"), ("16", "あわや、追突"), ("23", "10台が、帰りました"), ("25", "20分経過"), ("29", "1番安い、120円")): cap(n, vt[n]["start"] + .05, vt[n]["end"], "note" + n, x)
c = [s for s in shots if s["n"] == "33" and s["name"] == "end"][0]; cap("33", c["start"] + .35, T - .08, "result", "店は、大損害。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
