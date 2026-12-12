"""「もしも給料がガチャになったら？」の時間割（30fps、約77秒）。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。色は "rainbow" "gold" "red" "white" "gray"。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（25日の朝9時）から、給料はガチャで決まる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="g00_open", frames=150, kind="open", t0=0.0, loc="東京・会社（25日 給料日）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "rainbow"), ("big", 3.05, 5.0, "虹 確定!!", "rainbow")]),
    dict(name="g01_rule", frames=150, segs=at(2.0, 150, 5.0), loc="同じ瞬間 ― 東京・会社",
         captions=[(0.3, 5.0, "給料は[ガチャ]で決まる", ["虹は 給料10倍", "はずれは 1000円"])]),
    dict(name="g02_yocho", frames=180, segs=at(10 * MIN, 180, 6.0), card="10分後", loc="東京・会社",
         captions=[(1.0, 6.0, "機械がゆれたら[予兆]", ["手がふるえる", ""])],
         fx=[("cutin", 1.4, 2.4, "予兆…!?", "red"), ("cutin", 2.4, 3.5, "激アツ!!", "gold"), ("flash", 3.7, "gold"),
             ("big", 3.75, 6.0, "金!! 2倍", "gold")]),
    dict(name="g03_sakibare", frames=180, segs=at(30 * MIN, 180, 6.0), card="30分後", loc="東京・会社",
         captions=[(1.0, 6.0, "[先バレ]で会社中が絶叫", ["虹が光ったら", "確定"])],
         fx=[("flash", 0.85, "rainbow"), ("cutin", 0.9, 2.6, "先バレ!!", "rainbow"), ("frame", 0.85, 6.0), ("flash", 3.0, "rainbow"),
             ("big", 3.05, 6.0, "虹!! 10倍", "rainbow")]),
    dict(name="g04_hazure", frames=150, segs=at(30 * DAY, 150, 5.0), card="次の給料日", loc="東京・会社",
         captions=[(1.2, 5.0, "田中さんは[はずれ]", ["今月の給料", "1000円"])],
         fx=[("big", 2.6, 5.0, "はずれ", "gray")]),
    dict(name="g05_dopa", frames=180, segs=at(37 * DAY, 180, 6.0), card="1週間後", loc="東京・会社",
         captions=[(1.0, 6.0, "引き直し1回[1万円]", ["気づけば", "貯金が消えていく"])],
         fx=[("frame", 0.0, 6.0), ("flash", 1.5, "gold"), ("flash", 3.0, "rainbow"), ("flash", 4.5, "gold")]),
    dict(name="g06_city", frames=180, segs=at(60 * DAY, 180, 6.0), card="1か月後", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "日本中が[ガチャ]に夢中", ["駅前にも", "大行列"])],
         fx=[("frame", 0.0, 6.0), ("flash", 2.0, "rainbow"), ("flash", 4.0, "gold")]),
    dict(name="g07_diet", frames=180, segs=at(62 * DAY, 180, 6.0), card="2日後", loc="東京・国会",
         captions=[(0.4, 2.6, "国会議員の給料も[ガチャ]", ["", ""]), (2.6, 6.0, "FEVERの議員が[ドパって]る", ["腕も 体も", "止まらない"])],
         fx=[("flash", 1.2, "rainbow"), ("frame", 1.2, 6.0), ("big", 1.25, 4.6, "FEVER!!", "rainbow"), ("flash", 3.6, "gold")]),
    dict(name="g08_boss", frames=210, segs=at(70 * DAY, 210, 7.0), card="1週間後", loc="東京・会社（夜11時）",
         captions=[(0.8, 7.0, "社長の頭も[ドパって]しまった", ["会社のお金で", "1000連"])],
         fx=[("frame", 0.0, 7.0), ("flash", 1.2, "rainbow"), ("flash", 2.6, "gold"), ("flash", 4.0, "rainbow"), ("flash", 5.4, "gold"),
             ("cutin", 4.4, 6.0, "あと1回!!", "red")]),
    dict(name="g09_mega", frames=180, segs=at(100 * DAY, 180, 6.0), card="1か月後", loc="東京湾",
         captions=[(1.0, 6.0, "ついに[日本ガチャ]", ["当たりなら", "日本の借金 0円"])],
         fx=[("frame", 2.5, 6.0), ("cutin", 2.6, 4.0, "超激アツ!!!", "rainbow"), ("flash", 4.6, "rainbow")]),
    dict(name="g10_space", frames=150, segs=at(100 * DAY + 20, 150, 5.0), loc="上空 400km",
         captions=[(0.3, 2.6, "虹の柱が[宇宙]まで", ["結果は…", ""]), (2.6, 5.0, "結果は[はずれ]", ["日本の借金", "2倍に"])],
         fx=[("frame", 0.0, 2.4), ("big", 2.6, 5.0, "はずれ", "gray")]),
    dict(name="g11_home", frames=180, segs=at(100 * DAY + 10 * H, 180, 6.0), card="その夜", loc="東京・田中さんの家（夜8時）",
         captions=[(1.6, 6.0, "あなたなら[引く]？", ["それとも", "いつもの給料？"])]),
    dict(name="s99_end", frames=90, kind="end"),
]

# 冒頭のチラ見せ（TEASER=1 のときだけ）：いちばんの見せ場を0秒目に見せてから、本編（給料日）へ巻き戻す
import os  # noqa: E402
if os.environ.get("TEASER"):
    SHOTS.insert(0, dict(name="t00_teaser", frames=45, kind="teaser", src="g08_boss", src_from=61, fx=[("frame", 0.0, 1.5)]))


def shot(name):
    return next(s for s in SHOTS if s["name"] == name)


def e_of(s, i):
    k = 0
    for n, a, b in s["segs"]:
        if i < k + n:
            return a + (b - a) * (i - k) / n, (b - a) / (n / FPS)
        k += n
    n, a, b = s["segs"][-1]
    return b, (b - a) / (n / FPS)


def total_frames():
    return sum(s["frames"] for s in SHOTS)


def start_of(name):
    k = 0
    for s in SHOTS:
        if s["name"] == name:
            return k / FPS
        k += s["frames"]
    return k / FPS
