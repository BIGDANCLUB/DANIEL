"""再生数と項目をくらべる → 表。3日未満は「まだ伸びる途中」として分ける"""
import json, sys, statistics as st, collections
from datetime import datetime, timezone
from pathlib import Path
P = Path(__file__).parent; sys.path.insert(0, str(P)); from classify import C, VID
Y = json.loads((P / "youtube.json").read_text()); M = {int(k): v for k, v in json.loads((P / "measure.json").read_text()).items()}; NOW = datetime(2027, 1, 2, 9, 18, tzinfo=timezone.utc); D = {}
L = sorted(Y["videos"], key=lambda v: v["snippet"]["publishedAt"]); prev = None
for v in L:
    e = VID[v["id"]]; t = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")); s = v["statistics"]; n = int(s["viewCount"]); h = (t.hour + 9) % 24; ti = v["snippet"]["title"]
    D[e] = dict(再生=n, 日数=round((NOW - t).total_seconds() / 86400, 1), 高評価率=round(int(s["likeCount"]) / n * 100, 2), コメント率=round(int(s.get("commentCount", 0)) / n * 1000, 2), 時間帯="朝6〜9時" if 5 <= h < 11 else "昼2時" if h < 15 else "夕方4時" if h < 20 else "夜", 曜日="月火水木金土日"[((t.timestamp() + 9 * 3600) // 86400 + 3).__int__() % 7], 間隔=None if prev is None else round((t - prev).total_seconds() / 3600), 題名="「セリフ」入り" if "「" in ti else "〜男・女の末路" if "末路" in ti else "そのほか", 題名の性別="男" if "男" in ti else "女" if "女" in ti else "なし", 題名文字=len(ti.split("#")[0].strip()), **C[e], **M[e]); prev = t
json.dump(D, open(P / "table.json", "w"), ensure_ascii=False, indent=1)
old = [e for e in D if D[e]["日数"] >= 3]; new = [e for e in D if D[e]["日数"] < 3]; med = lambda I: round(st.median(D[e]["再生"] for e in I) / 1e4, 1)
print("3日以上", len(old), "本 中央値", med(old), "万／3日未満", [(e, D[e]["再生"], D[e]["日数"]) for e in new])
cat = "主役 水無瀬 警察 こわもて 結末 罰 罰を与える 悪気 逆ギレ 出られない 題材 場所 時間帯 曜日 題名 題名の性別".split()
for k in cat:
    G = collections.defaultdict(list); [G[D[e][k]].append(e) for e in D]; print("\n#", k)
    for g, I in sorted(G.items(), key=lambda x: -med([e for e in x[1] if e in old] or x[1])):
        o = [e for e in I if e in old]; x = [e for e in o if e != 10]; print("  ", g, len(o), "本", med(o) if o else "-", "万", "（10話ぬき", med(x) if x else "-", "万）" if 10 in o else "", "途中" + str([(e, round(D[e]["再生"] / 1e4, 1)) for e in I if e in new]) if set(I) & set(new) else "", sorted(o))
num = "尺 カット数 平均カット 最長カット 前半カット 中盤カット 後半カット セリフ数 平均セリフ秒 最長セリフ 文字毎秒 最初の声 声なし最長 声の割合 字幕なし最長 しゃべる人数 最も話す人の割合 二人目の登場 最後の声から終わり 迷惑開始 しっぺ返し 場面数 間隔 題名文字 高評価率 コメント率".split()
def rank(x): o = sorted(x); return [(o.index(v) + len(o) - 1 - o[::-1].index(v)) / 2 for v in x]
print("\n# 数の項目（3日以上の", len(old), "本。ρ=再生数との順位のつながり。±0.47より弱いものは偶然の範囲）")
for k in num:
    I = [e for e in old if D[e][k] is not None]; a, b = rank([D[e][k] for e in I]), rank([D[e]["再生"] for e in I]); r = st.correlation(a, b) if len(set(a)) > 1 else 0; I.sort(key=lambda e: D[e]["再生"]); t = len(I) // 3; f = lambda J: round(st.mean(D[e][k] for e in J), 2); print(f"  {k} ρ{r:+.2f} 上位{t}本 {f(I[-t:])} 下位{t}本 {f(I[:t])}", "10話", D[10][k], "n", len(I))
