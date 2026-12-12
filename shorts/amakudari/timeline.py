"""「もしも天下りが本当に空から降ってきたら？」の時間割（30fps、約69秒）。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（月曜の朝10時）から、天下りは本当に空から降ってくる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="a03_city", src_from=61, fx=[("frame", 0.0, 1.5)]),
    dict(name="a00_open", frames=150, kind="open", t0=0.0, loc="東京・会社（月曜の朝）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "white"), ("big", 3.05, 5.0, "天下り 着弾!!", "gold")]),
    dict(name="a01_rule", frames=150, segs=at(3.0, 150, 5.0), loc="同じ瞬間 ― 東京・上空",
         captions=[(0.3, 5.0, "天下りが[空]から降ってきた", ["高級な椅子に", "座ったまま"])]),
    dict(name="a02_office", frames=180, segs=at(10 * MIN, 180, 6.0), card="10分後", loc="東京・会社",
         captions=[(1.0, 6.0, "仕事は[座るだけ]", ["給料は", "社長より上"])]),
    dict(name="a03_city", frames=180, segs=at(H, 180, 6.0), card="1時間後", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "[天下り先]が足りない", ["空から", "どんどん降ってくる"])],
         fx=[("cutin", 0.9, 2.2, "天下り 注意報", "red")]),
    dict(name="a04_home", frames=150, segs=at(DAY, 150, 5.0), card="次の日", loc="東京・田中さんの家（夜8時）",
         captions=[(1.6, 5.0, "うちにも[顧問]が来た", ["「今日から", "ここの顧問だ」"])]),
    dict(name="a05_diet", frames=180, segs=at(3 * DAY, 180, 6.0), card="3日後", loc="東京・国会（本会議場）",
         captions=[(1.0, 6.0, "国会で[天下り先]を増やす", ["新しい団体を", "1000個"])],
         fx=[("cutin", 2.4, 3.8, "団体 1000個 新設!!", "gold")]),
    dict(name="a06_anger", frames=180, segs=at(7 * DAY, 180, 6.0), card="1週間後", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "みんなの[怒り]が爆発", ["「税金で", "降らせるな！」"])]),
    dict(name="a07_space", frames=210, segs=at(30 * DAY, 210, 7.0), card="1か月後", loc="火星・土星",
         note="※もしもの話なので、息はできることにします",
         captions=[(0.3, 3.5, "天下り先は[宇宙]へ", ["火星にも", "土星にも"]), (3.5, 7.0, "土星の輪は[椅子]でできていた", ["", ""])],
         fx=[("frame", 0.0, 7.0)]),
    dict(name="a08_return", frames=180, segs=at(60 * DAY, 180, 6.0), card="2か月後", loc="東京・夜空",
         captions=[(1.0, 6.0, "宇宙からも[天下り]", ["火星の団体の顧問が", "地球に降ってくる"])],
         fx=[("cutin", 1.6, 3.0, "天下り 警報!!", "red")]),
    dict(name="a09_tanaka", frames=150, segs=at(10 * YEAR, 150, 5.0), card="10年後", loc="東京・会社（田中さんの定年の日）",
         captions=[(1.0, 5.0, "田中さんの椅子は[浮かない]", ["会社員の定年は", "ふつうに定年"])],
         fx=[("big", 2.6, 5.0, "浮かない", "gray")]),
    dict(name="a10_home", frames=180, segs=at(10 * YEAR + 10 * H, 180, 6.0), card="その夜", loc="東京・田中さんの家（夜8時）",
         captions=[(1.6, 6.0, "あなたの会社にも[降ってくる]？", ["", ""])]),
    dict(name="s99_end", frames=90, kind="end"),
]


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
