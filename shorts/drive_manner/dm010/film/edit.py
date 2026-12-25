"""DM-010 の編集。声の長さから時間割を作る（shots・captions・timing・mouth）。"""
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
1|おっここあいてんじゃん|空いて||arrive:58 kWin:42|0
2|じゅうでんせんようあいてんだからいいだろ|充電専用？|5|sign:27 kFront:29 bay:13 leave:31|0
3|えっいいぶいじゃない|EVじゃない||evArrive:48 eWin:52|0
4|こっちはあとさんぱあせんとなのに|3パーセント|5|meter:38 eFront:34 bay:28|0
5|あここならとどくな|届く||evBlock:52 port:48|0
6||||screen:1|0
14|じゃめしくってきまあす|メシ||eClose:36 eWalk:64|0
7|はなんだこれ|なんだこれ||sStop:55 over:45|0
8|まえもうしろもでられねえじゃん|出られねぇ|6|block:48 sRage:52|0
9|おいだれのくるまだよ|誰の車||sLook:58 over:42|0
10|だれもいねえ|誰も||peek:64 evEmpty:36|0
11|さんじゅっぷんかっぷめんじゅっこつくれるぞ|10個|5|screen:28 sClose:36 sMid:36|0
13|あいてたんだよ|空いてた||paint:34 sMid:36 sClose:30|0
15|まだかよまだかよ|まだかよ||kIn:46 screen:54|0
16|よっしゃおわった|終わった||screen:42 kFront:58|0
17|あれもどってこねえ|戻ってこねぇ||shopView:46 kFront:54|0
17b|どこいったんだよ|どこ||kRage:54 evEmpty:46|0
18|やっぱごとうちそふとだよなあ|ご当地ソフト|4|eSoft:46 eSoftClose:54|0
19|おみやげもみていこっと|お土産||eGift:46 eGiftClose:54|0
20|じゅうでんもうおわってんぞ|終わってんぞ||kLean:60 evEmpty:40|0
20b|おおいでてこおい|出てこーい||kLean:50 shopView:50|0
21|ごるふはじまっちまうよ|ゴルフ||kFront:58 kClose:42|0
22|おわったらすぐどけろよ|すぐどけろ||kRage:54 kIn:46|0
23|ここはじゅうでんするばしょだぞ|充電する場所|4|sPoint:36 irony:34 sPoint:30|0
24|るうるはまもれよるうるは|ルール|8|sNod:40 crowd:34 sSmug:26|0
25|みんなのばしょだろ|みんな||sFist:56 crowd:44|0
26|めいわくだろおお|迷惑||sSky:36 end:64|0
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
    if n == "6":                              # 札だけの画（充電を始める音）
        if prev: prev["t1"] = round(end + .05, 4)
        t = round(end + .05, 4); end = round(t + .95, 4); voices.append(dict(n="6", who="", start=t, end=end, cue=dict(n="6", body=body, t0=t, t1=end))); prev = voices[-1]["cue"]; continue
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
cap("16", vt["16"]["start"] + .05, vt["16"]["end"], "note16", "30分後")
cap("17", vt["17"]["start"] + .05, min(vt["17b"]["end"], vt["17"]["start"] + 2.45), "note17", "40分経過")
cap("20", vt["20"]["start"] + .05, vt["20"]["end"], "note20", "1時間経過")
c = [s for s in shots if s["n"] == "26" and s["name"] == "end"][0]; cap("26", c["start"] + .35, T - .08, "result", "あなたもです。")
save("shots.json", shots); save("captions.json", caps); save("timing.json", voices); save(work / "mouth.json", mouth); np.savez(work / "voices.npz", **arr)
L = [s["end"] - s["start"] for s in shots]; C = sorted((c["start"], c["end"]) for c in caps); e = g = 0
for a, b in C: g = max(g, a - e); e = max(e, b)
print(len(shots), "cuts", T, "s  mean", round(np.mean(L), 3), "max", round(max(L), 2), "min", round(min(L), 2), "字幕の空き", round(g, 2), "声の合計", round(sum(v["end"] - v["start"] for v in voices), 1))
assert T <= 59, ("59秒を超えた", T)
if T < 50: print("50秒に足りない")
