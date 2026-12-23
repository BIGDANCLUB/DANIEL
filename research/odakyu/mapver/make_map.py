"""小田急線 MAP 版（読み上げつき）の時刻・画面の数字・出来事・字幕を作る。数字は CSV から計算し、台本の数字も照合する。
先に tools/tts_voicevox.py で out/voice/ を作っておく。"""
import csv, json, math, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parent
SCR = [q for q in json.load(open(R.parent / "script/script.json", encoding="utf-8")) if q.get("panel")]
NUM = lambda s: int(re.sub(r"[^\d]", "", s))
SGN = lambda s: (-1 if "−" in s else 1) * NUM(s)
CITY = dict(shinjuku="新宿区", yoyogiuehara="渋谷区", shimokitazawa="世田谷区", kyodo="世田谷区", noborito="川崎市", mukogaokayuen="川崎市", tama="多摩市",
            machida="町田市", chuorinkan="大和市", shonandai="藤沢市", fujisawa="藤沢市", honatsugi="厚木市", kaisei="開成町", odawara="小田原市")
KEY = dict(shinjuku="SJ", yoyogiuehara="YU", shimokitazawa="SK", kyodo="KD", noborito="NB", mukogaokayuen="MY", tama="TM", machida="MC", chuorinkan="CR",
           shonandai="SD", fujisawa="FJ", honatsugi="HA", kaisei="KS", odawara="OD")
# 右側の箱：[時期, 出来事, 何行目の読み上げで出すか]。根拠は ../script の出典一覧
EVENTS = dict(
    shinjuku=[["2022年", "小田急百貨店 本館が営業終了", 3], ["2029年度", "48階建てのビルが完成予定", 3]],
    yoyogiuehara=[["2018年3月", "登戸までの複々線が完成", 2], ["2018年3月", "千代田線への直通が増える", 2]],
    shimokitazawa=[["2013年3月", "小田急線のホームが地下へ", 2], ["2022年5月", "下北線路街が全面開業", 3]],
    kyodo=[["2018年3月", "通勤準急が停車", 1], ["2022年3月", "急行がすべて停車", 1]],
    noborito=[["2018年3月", "快速急行が停車", 1], ["2029年度", "38階建てのビルが完成予定", 2]],
    mukogaokayuen=[["2002年3月", "向ヶ丘遊園が閉園", 1], ["2026年2月", "北口の駅前広場が完成", 3]],
    tama=[["2002年3月", "多摩急行が運転開始", 1], ["2026年3月", "駅周辺の将来像の案", 3]],
    machida=[["2024年6月", "駅周辺の開発推進計画", 2], ["計画中", "多摩モノレールの延伸", 2]],
    chuorinkan=[["2004年12月", "快速急行が運転開始", 2], ["2021年11月", "小田急の東口改札が開設", 2]],
    shonandai=[["1999年", "相鉄線・市営地下鉄が乗り入れ", 1], ["検討中", "相鉄線の延伸", 3]],
    fujisawa=[["2026年1月", "2階の改札が開く", 2], ["2028年3月末", "駅の工事が完了予定", 2]],
    honatsugi=[["2020年度〜", "コロナ後の戻りが遅い", 1], ["2028年1月", "複合施設「あつめき」が開館予定", 3]],
    kaisei=[["2019年3月", "10両の急行が停車", 2], ["2025年3月", "快速急行が停車", 2]],
    odawara=[["2019年10月", "台風で箱根登山電車が運休", 2], ["2020年7月", "箱根登山電車が全線で再開", 3]])
TEXT = {m[1]: m[2] for m in re.finditer(r"^- `([^`]+)` (.+)$", (R / "script.md").read_text(encoding="utf-8"), re.M)}
st, n_ok = [], 0
for q in SCR:
    i, p = q["id"], q["panel"]
    v, w, k = NUM(p["y2024"]), NUM(p["y2001"]), SGN(p["pct"])
    est = p["estimated"]
    # 画面の率は人数から計算し直して照合（推定は 1 ポイントまで許す）
    calc = 100 * (v / w - 1); assert abs(calc - k) <= (1.1 if est else .51), (i, calc, k)
    if i != "kaisei": assert f"{abs(k)}パーセント" in TEXT[KEY[i] + "-1"], (i, k)
    n_ok += 2
    st.append(dict(name="小田急多摩センター" if i == "tama" else q["name"], title=q["name"], slug=i, city=CITY[i], value=v, first=w, pct=k,
                   estimated=est, pair=i == "tama", events=[dict(date=a, text=b, line=c) for a, b, c in EVENTS[i]]))
print("台本の照合", n_ok, "項目すべて一致")
json_ = lambda o: json.dumps(o, ensure_ascii=False, indent=1)
gain = sorted(st, key=lambda s: s["first"] - s["value"])
top = gain[:3]; assert [s["title"] for s in top][:1] == ["代々木上原"], top
summary = dict(top=[dict(name=s["title"], value=round(s["value"] - s["first"], -3 if s["estimated"] else 0), estimated=s["estimated"]) for s in top],
    facts=["増加率1位は開成（約＋100％）", "減った人数の1位は新宿（−40,907人）", "減った駅の多くは、コロナ後の戻りが遅い"])
assert gain[-1]["title"] == "新宿" and gain[-1]["first"] - gain[-1]["value"] == 40907 and max(st, key=lambda s: s["pct"])["title"] == "開成"
(R / "graphics/mapdata.js").write_text("// make_map.py が作る。手で直さない。\nwindow.MAPV = " + json_(dict(stations=st, summary=summary)) + ";\n", encoding="utf-8")

# 字幕：1 行 24 字・2 行まで。長い文は句読点で分け、字数の割合で時刻を決める
FIXED = {}
def rows(c):
    if len(c) <= 24: return 0, [c]
    best_ = None
    for m in re.finditer(r"[、。]|[はがをにでとも](?=[一-龥ァ-ヶA-Z0-9])", c):
        k = m.end()
        if k > 24 or len(c) - k > 24 or min(k, len(c) - k) < 5: continue
        q = abs(k - len(c) / 2) + (0 if m[0] in "、。" else 5)
        if best_ is None or q < best_[0]: best_ = q, [c[:k], c[k:]]
    return best_
def chunks(text):
    P = re.findall(r"[^、。]+[、。]?", text); B = [(0, [])] + [None] * len(P)
    for k, v in FIXED.items():
        if text.startswith(k): assert "".join(v).replace("|", "") == text, k; return [q.split("|") for q in v]
    for j in range(1, len(P) + 1):
        for i in range(j):
            c = "".join(P[i:j]); r = rows(c)
            if B[i] is None or r is None: continue
            v = B[i][0] + 8 + r[0] + max(0, 14 - len(c)) * 2 + (0 if c.endswith("。") else 6) + (12 if "。" in c[:-1] and len(c) > 30 else 0)
            if B[j] is None or v < B[j][0]: B[j] = v, B[i][1] + [r[1]]
    assert B[-1], ("字幕に分けられない", text)
    return B[-1][1]
VO = {x["id"]: x for x in json.loads((R / "out/voice/lines.json").read_text(encoding="utf-8"))}
assert {k: v["text"] for k, v in VO.items()} == TEXT, "読み上げが台本と違う"
F = lambda t: math.ceil(t * 60 - 1e-6) / 60
def speak(ids, t0, gap=.28):
    out, t = [], t0
    for i in ids:
        d = VO[i]["dur"]; cs = chunks(TEXT[i]); tot_ = len(TEXT[i]); a = t; subs = []
        for c in cs:
            b = a + d * len("".join(c)) / tot_; subs.append(dict(start=round(a, 3), end=round(b, 3), rows=c)); a = b
        subs[-1]["end"] = round(t + d + .12, 3)
        out.append(dict(id=i, start=round(t, 3), dur=d, subs=subs)); t += d + gap
    return out, t - gap
sc, t = [], 0.0
ln, e = speak([k for k in TEXT if k.startswith("O-")], .6); end = F(e + .7)
# 冒頭で空から映す主要駅（駅名, 映し始める秒）。読み上げの切れ目に合わせる
TOUR = [dict(station=n, start=t, photo=p) for n, t, p in (("新宿", 0.0, "gse"), ("代々木上原", 4.0, "5000"), ("下北沢", 7.2, "3000a"), ("登戸", 10.3, "3000b"),
        ("町田", 13.1, "gse"), ("藤沢", 15.7, "3000a"), ("本厚木", 18.6, "5000"), ("小田原", 21.6, "gse"))]
sc.append(dict(id="open", kind="opening", tour=TOUR, start=0.0, end=end, lines=ln)); t = end
for i, s in enumerate(st):
    ln, e = speak([k for k in TEXT if k.startswith(KEY[s["slug"]] + "-")], t + 1.15); end = F(e + .75)
    ev, rev = s["events"], []
    for j, q in enumerate(ev):
        same = [k for k, w in enumerate(ev) if w["line"] == q["line"]]; l = ln[q["line"]]
        rev.append(round(max(3.4, l["start"] - t + .2 + l["dur"] * .8 * same.index(j) / len(same)), 2))
    assert rev == sorted(rev), (s["name"], rev)
    sc.append(dict(id=f"s{i:02d}", kind="station", station=s["name"], start=t, end=end, lines=ln, reveal=rev)); t = end
# まとめ：増えた人数の上位 3 → ひとこと → 14 か所の一覧
ln, e = speak(["Z-1"], t + 1.2); a, e = speak(["Z-2"], max(e + .4, t + 5.4)); ln += a
lst = max(10.5, F(e + .5 - t)); a, e = speak(["Z-3", "Z-4"], t + lst + .8); ln += a
end = F(max(e + 2.5, t + lst + 10)); sc.append(dict(id="matome", kind="summary", start=t, end=end, list=lst, lines=ln))
tl = dict(width=1920, height=1080, fps=60, duration=end, scenes=sc)
(R / "graphics/timeline.js").write_text("window.TIMELINE = " + json_(tl) + ";\n", encoding="utf-8")
(R / "out/timeline.json").write_text(json_(tl), encoding="utf-8")
print("全体 %d:%05.2f" % divmod(end, 60), " ".join(f"{x.get('station', x['id'])}{x['start']:.1f}" for x in sc))
print("上位", [(s["title"], s["value"] - s["first"]) for s in top])
print("長い字幕", [r for x in sc for l in x["lines"] for q in l["subs"] for r in q["rows"] if len(r) > 25])
for x in sc if '-v' in sys.argv else []:
    for l in x["lines"]: print(l["id"], [("／".join(q["rows"])) for q in l["subs"]])
