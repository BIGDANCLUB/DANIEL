"""MAP 版（読み上げつき）の時刻・画面の数字・出来事・字幕を作る。数字はすべて CSV から計算し、台本の数字も照合する。
先に tools/tts_voicevox.py で out/voice/ を作っておく。"""
import csv, json, math, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parent
T = {}
for r in csv.DictReader(open(R.parent / "tokaido_stations_fy2000-2024.csv", encoding="utf-8-sig")):
    T[r["駅"], int(r["年度"])] = int(r["1日平均乗車人員"])
S = list(dict.fromkeys(k[0] for k in T))
assert len(S) == 20
V = lambda s, y: T[s, y]
tot = sum(V(s, 2024) for s in S)
pct = {s: 100 * (V(s, 2024) / V(s, 2001) - 1) for s in S}
size = sorted(S, key=lambda s: -V(s, 2024))
grow = sorted(S, key=lambda s: -pct[s])
CITY = dict(東京="千代田区", 新橋="港区", 品川="港区", 川崎="川崎市", 横浜="横浜市", 戸塚="横浜市", 大船="鎌倉市", 藤沢="藤沢市",
            辻堂="藤沢市", 茅ケ崎="茅ヶ崎市", 平塚="平塚市", 大磯="大磯町", 二宮="二宮町", 国府津="小田原市", 鴨宮="小田原市",
            小田原="小田原市", 早川="小田原市", 真鶴="真鶴町", 湯河原="湯河原町", 熱海="熱海市")
# 一言は第 3 版の台本（裏取り済みの出来事）と CSV だけから。原因は言わない。
best = lambda s: max(range(2000, 2025), key=lambda y: V(s, y))
assert max(S, key=lambda s: V(s, 2001)) == "横浜"
assert V("辻堂", 2012) < V("茅ケ崎", 2012) and V("辻堂", 2013) > V("茅ケ崎", 2013)
assert [s for s in S if best(s) == 2024] == ["熱海"]
west = S[S.index("大磯"):]
assert len(west) == 9 and [s for s in west if pct[s] > 0] == ["大磯", "熱海"]
assert grow[0] == "辻堂" and grow[-1] == "真鶴" and size[-1] == "早川"
BANDS = [(300000, "300,000人以上"), (200000, "200,000〜299,999人"), (100000, "100,000〜199,999人"), (50000, "50,000〜99,999人"),
         (10000, "10,000〜49,999人"), (5000, "5,000〜9,999人"), (0, "4,999人以下")]
band = lambda v: next(i for i, (m, _) in enumerate(BANDS) if v >= m)
ROWS = [r for r in csv.DictReader(open(R.parent / "tokaido_stations_fy2000-2024.csv", encoding="utf-8-sig"))]
PASS = {(r["駅"], int(r["年度"])): int(r["1日平均_定期"] or 0) for r in ROWS}
FREE = {(r["駅"], int(r["年度"])): int(r["1日平均_定期外"] or 0) for r in ROWS}
f = lambda v: f"{v:,}"
man = lambda v: f"{v // 10000}万{f(v % 10000)}人" if v >= 10000 else f"{f(v)}人"
def peak(s, y):
    assert best(s) == y, (s, best(s)); return [f"{y}年度", f"{man(V(s, y))}で最多"]
yoy = lambda s, y: 100 * (V(s, y) / V(s, y - 1) - 1)
# 右側の箱：[時期, 出来事, 何行目の読み上げで出すか]。出来事の根拠は script.md と ../video/script.md の付録
EVENTS = dict(
    東京=[["2012年10月", "丸の内駅舎の復原が完成", 1], ["2015年3月", "上野東京ラインが開業", 1], ["2020年度", f"コロナで前年より{-yoy('東京', 2020):.0f}%減", 2]],
    新橋=[["2002年12月", "カレッタ汐留が開業", 1], ["2015年3月", "上野東京ラインが開業", 1], peak("新橋", 2018) + [1]],
    品川=[["2003年4月", "品川グランドコモンズがオープン", 1], ["2003年10月", "東海道新幹線の駅が開業", 1], ["2015年3月", "上野東京ラインが開業", 1], peak("品川", 2018) + [2]],
    川崎=[["2006年9月", "ラゾーナ川崎プラザが開業", 1], ["2018年2月", "北口の改札とアトレ川崎が拡大", 2], peak("川崎", 2019) + [2]],
    横浜=[["2019年11月", "相鉄・JR直通線が開業", 1], ["2020年6月", "JR横浜タワーが開業", 1], ["2023年3月", "相鉄・東急直通線が開業", 1]],
    戸塚=[["2001年12月", "湘南新宿ラインが運転開始", 1], ["2010年4月", "トツカーナが開業", 1], peak("戸塚", 2018) + [2]],
    大船=[["2001年12月", "湘南新宿ラインが運転開始", 1], ["2004年10月", "湘南新宿ラインが増発", 1], ["2021年2月", "グランシップが完成", 2]],
    藤沢=[["2001年12月", "湘南新宿ラインが運転開始", 1], ["2019年3月", "ODAKYU 湘南 GATEが開業", 1], ["2024年", "市の観光客が初の2千万人超", 1]],
    辻堂=[["2011年11月", "テラスモール湘南が開業", 2], ["2013年度", "隣の茅ケ崎を上回る", 2], peak("辻堂", 2018) + [3]],
    茅ケ崎=[["2011年11月", "隣の辻堂にテラスモール湘南", 1], ["2015年11月", "ラスカ茅ヶ崎が1.8倍に増床", 1], peak("茅ケ崎", 2018) + [2]],
    平塚=[["2016年10月", "ららぽーと湘南平塚が開業", 1], peak("平塚", 2017) + [1], ["2021年3月", "湘南ライナーが特急「湘南」に", 2]],
    大磯=[["2017年4月", "再建された旧吉田茂邸が公開", 1], peak("大磯", 2018) + [1], ["2020年11月", "明治記念大磯邸園が一部開園", 1]],
    二宮=[["2000年", "町の人口が最多 3万802人", 1], ["2017年", "", 1], ["2020年", "町の人口 2万7,564人", 1]],
    国府津=[peak("国府津", 2000) + [1], ["2016年度", f"前の年より{-yoy('国府津', 2016):.0f}%減", 1], ["2020年度", f"コロナで前年より{-yoy('国府津', 2020):.0f}%減", 2]],
    鴨宮=[["1962年", "新幹線の試験線で走行試験", 1], peak("鴨宮", 2013) + [1], ["2024年4月", "ダイナシティに新館が開業", 2]],
    小田原=[["2003年", "新しい駅舎と自由通路が完成", 1], peak("小田原", 2013) + [1], ["2020年12月", "ミナカ小田原が開業", 1]],
    早川=[["2019年11月", "漁港の駅 TOTOCO小田原が開業", 1], ["2024年度", f"前の年より{yoy('早川', 2024):.0f}%増", 2]],
    真鶴=[["2004〜2019年度", "16年続けて前の年より減少", 1], ["2017年", "神奈川県で初の過疎地域に", 1], ["2020年", "町の人口 6,722人", 1]],
    湯河原=[["2017年", "駅前広場がリニューアル", 1], ["2019年", "観光客は1990年の約6割減と報道", 1], ["2020年", "町の人口は20年で15%減", 1]],
    熱海=[["2011年度", f"{f(V('熱海', 2011))}人まで減る", 1], ["2016年11月", "ラスカ熱海が開業", 1], peak("熱海", 2024) + [2]])
EVENTS["二宮"].pop(1)
# 台本の数字の照合
TEXT = {m[1]: m[2] for m in re.finditer(r"^- `([^`]+)` (.+)$", (R / "script.md").read_text(encoding="utf-8"), re.M)}
r0 = lambda v: math.floor(abs(v) + .5)
G = lambda s, a, b, d=None: 100 * ((d or T)[s, b] / (d or T)[s, a] - 1)
KEY = dict(東京="TK", 新橋="SB", 品川="SG", 川崎="KW", 横浜="YK", 戸塚="TT", 大船="OF", 藤沢="FJ", 辻堂="TJ", 茅ケ崎="CG", 平塚="HR", 大磯="OI",
           二宮="NM", 国府津="KZ", 鴨宮="KM", 小田原="OD", 早川="HY", 真鶴="MN", 湯河原="YG", 熱海="AT")
n_ok = 0
def ok(cond, *w):
    global n_ok
    assert cond, w; n_ok += 1
for s in S:
    if s != "小田原": ok(f"{r0(pct[s])}パーセント" in TEXT[KEY[s] + "-1"] and ("増" in TEXT[KEY[s] + "-1"]) == (pct[s] > 0) or s == "辻堂", s, pct[s])
    ok(s.replace("ケ", "ケ") in TEXT[KEY[s] + "-1"], s)
ok("25パーセント増" in TEXT["TJ-1"] and r0(pct["辻堂"]) == 25); ok(abs(V("小田原", 2024) - V("小田原", 2001)) == 124)
ok(grow[1] == "川崎"); ok(size[:3] == ["東京", "横浜", "品川"]); ok(sum(p > 0 for p in pct.values()) == 10)
ok(round(V("新橋", 2018), -3) == 282000); ok(r0(G("品川", 2018, 2024)) == 25)
ok(f"2年で、{r0(G('川崎', 2005, 2007))}パーセント" in TEXT["KW-2"] and yoy("川崎", 2006) > 0 and yoy("川崎", 2007) > 0)
ok(all(44800 <= V("辻堂", y) <= 45900 for y in range(2000, 2011))); ok(yoy("辻堂", 2011) > 8 and yoy("辻堂", 2012) > 8)
ok(max(abs(yoy("茅ケ崎", y)) for y in range(2015, 2020)) < 1.5); ok(r0(yoy("平塚", 2016)) == 2 and abs(yoy("平塚", 2017)) < .5)
ok(r0(G("大磯", 2012, 2024, PASS)) == 1 and G("大磯", 2012, 2024, PASS) < 0, G("大磯", 2012, 2024, PASS))
ok(all(yoy("国府津", y) < 2 for y in range(2001, 2020))); ok(V("鴨宮", 2013) > V("鴨宮", 2001))
for s in ("二宮", "鴨宮"): ok(.665 < PASS[s, 2024] / V(s, 2024) < .735, s)
ok(V("早川", 2024) == 1360 and size[-1] == "早川"); ok(r0(yoy("早川", 2024)) == 5)
ok(all(yoy("真鶴", y) < 0 for y in range(2004, 2020)) and yoy("真鶴", 2003) > 0); ok(r0(100 * (23426 / 27721 - 1)) == 15)
ok(r0(G("熱海", 2012, 2024, FREE)) == 39); ok(best("熱海") == 2024)
ok(FREE["藤沢", 2024] > FREE["藤沢", 2012] and FREE["東京", 2024] > FREE["東京", 2019])
print("台本の照合", n_ok, "項目すべて一致")

st = [dict(name=s, city=CITY[s], value=V(s, 2024), first=V(s, 2001), pct=round(pct[s], 1), band=band(V(s, 2024)),
           size=size.index(s) + 1, events=[dict(date=a, text=b, line=c) for a, b, c in EVENTS[s]]) for s in S]
assert [s for s in S if V(s, 2024) > V(s, 2019)] == ["熱海"]
up = sum(p > 0 for p in pct.values()); assert up == 10
summary = dict(
    top=[dict(name=s, value=V(s, 2024)) for s in size[:3]],
    facts=[f"上位5駅で、20駅の合計の{100*sum(V(s,2024) for s in size[:5])/tot:.0f}%",
           f"23年で増えた駅と減った駅は、{up}駅ずつ",
           f"増加率1位は{grow[0]}（+{pct[grow[0]]:.1f}%）",
           f"減少率1位は{grow[-1]}（−{abs(pct[grow[-1]]):.1f}%）",
           "コロナ前の2019年度を超えたのは、熱海だけ"])
json_ = lambda o: json.dumps(o, ensure_ascii=False, indent=1)
(R / "graphics/mapdata.js").write_text("// make_map.py が作る。手で直さない。\nwindow.MAPV = " + json_(
    dict(stations=st, summary=summary)) + ";\n", encoding="utf-8")

# 字幕：1 行 24 字・2 行まで。長い文は句読点で分け、字数の割合で時刻を決める
FIXED = {  # 自動で分けると読みにくい行だけ手で決める
    "数字は、その駅を": ["数字は、|その駅を通るJR東日本の全路線の1日平均で、", "降りた人は含みません。増減の理由は、推定です。"],
    "横浜は、2": ["横浜は、2パーセント減。", "2001年度は、|東京を上回って20駅で最多でした。"],
    "2015年に駅ビル": ["2015年に駅ビルのラスカ茅ヶ崎が|1.8倍に広がりましたが、", "駅を使う人は、ほぼ横ばいでした。"],
    "2017年に再建後": ["2017年に再建後の旧吉田茂邸、", "2020年に明治記念大磯邸園の一部が、|公開されました。"],
    "人口の減少で": ["人口の減少で、|通勤や通学の利用が減ったことが、理由とみられます。"],
    "市の宿泊客数": ["市の宿泊客数は、|2011年度を底に増加へ転じたと報じられ、", "2016年には、|駅ビルのラスカ熱海が開業しました。"],
}
def rows(c):
    """24 字までの 1 行か 2 行。戻り値は（悪さ, 行）。2 行に収まらなければ None"""
    if len(c) <= 24: return 0, [c]
    best_ = None
    for m in re.finditer(r"[、。]|[はがをにでとも](?=[一-龥ァ-ヶA-Z0-9])", c):
        k = m.end()
        if k > 24 or len(c) - k > 24 or min(k, len(c) - k) < 5: continue
        q = abs(k - len(c) / 2) + (0 if m[0] in "、。" else 5)
        if best_ is None or q < best_[0]: best_ = q, [c[:k], c[k:]]
    return best_
def chunks(text):
    """句読点で分ける。短すぎる切れ端と、文の途中での切り替えを避ける"""
    P = re.findall(r"[^、。]+[、。]?", text); B = [(0, [])] + [None] * len(P)
    for k, v in FIXED.items():
        if text.startswith(k): assert "".join("".join(v)).replace("|", "") == text, k; return [q.split("|") for q in v]
    for j in range(1, len(P) + 1):
        for i in range(j):
            c = "".join(P[i:j]); r = rows(c)
            if B[i] is None or r is None: continue
            v = B[i][0] + 8 + r[0] + max(0, 14 - len(c)) * 2 + (0 if c.endswith("。") else 6) + (12 if "。" in c[:-1] and len(c) > 30 else 0)
            if B[j] is None or v < B[j][0]: B[j] = v, B[i][1] + [r[1]]
    return B[-1][1]
VO = {x["id"]: x for x in json.loads((R / "out/voice/lines.json").read_text(encoding="utf-8"))}
assert {k: v["text"] for k, v in VO.items()} == TEXT, "読み上げが台本と違う"
F = lambda t: math.ceil(t * 60 - 1e-6) / 60
def speak(ids, t0, gap=.28):
    out, t = [], t0
    for i in ids:
        d = VO[i]["dur"]; cs = chunks(TEXT[i]); tot_ = len(TEXT[i]); a = t
        subs = []
        for c in cs:
            b = a + d * len("".join(c)) / tot_; subs.append(dict(start=round(a, 3), end=round(b, 3), rows=c)); a = b
        subs[-1]["end"] = round(t + d + .12, 3)
        out.append(dict(id=i, start=round(t, 3), dur=d, subs=subs)); t += d + gap
    return out, t - gap
sc, t = [], 0.0
ids = [k for k in TEXT if k.startswith("O-")]
ln, e = speak(ids, .6); end = F(e + .7); sc.append(dict(id="open", kind="opening", start=0.0, end=end, lines=ln)); t = end
for i, s in enumerate(S):
    ln, e = speak([k for k in TEXT if k.startswith(KEY[s] + "-")], t + 1.15); end = F(e + .75)
    # 出来事は、読み上げで触れる行の間に順に出す（駅の頭からの秒）
    ev, rev = EVENTS[s], []
    for j, q in enumerate(ev):
        same = [k for k, w in enumerate(ev) if w[2] == q[2]]; l = ln[q[2]]
        rev.append(round(max(3.4, l["start"] - t + .2 + l["dur"] * .8 * same.index(j) / len(same)), 2))
    assert rev == sorted(rev), (s, rev)
    sc.append(dict(id=f"s{i:02d}", kind="station", station=s, start=t, end=end, lines=ln, reveal=rev)); t = end
ln, e = speak(["Z-1"], t + 1.2); a, e = speak(["Z-2", "Z-3"], max(e + .5, t + 5.4)); ln += a
lst = max(12.0, F(e + .5 - t)); a, e = speak(["Z-4"], t + lst + 1.0); ln += a
end = F(max(e + 2.5, t + lst + 9)); sc.append(dict(id="matome", kind="summary", start=t, end=end, list=lst, lines=ln))
tl = dict(width=1920, height=1080, fps=60, duration=end, scenes=sc)
(R / "graphics/timeline.js").write_text("window.TIMELINE = " + json_(tl) + ";\n", encoding="utf-8")
(R / "out/timeline.json").write_text(json_(tl), encoding="utf-8")
print("全体 %d:%05.2f" % divmod(end, 60), " ".join(f"{x.get('station', x['id'])}{x['end']-x['start']:.1f}" for x in sc))
long = [r for x in sc for l in x["lines"] for q in l["subs"] for r in q["rows"] if len(r) > 25]
print("長い字幕", long)
for x in sc if '-v' in sys.argv else []:
    for l in x["lines"]: print(l["id"], [("／".join(q["rows"])) for q in l["subs"]])
