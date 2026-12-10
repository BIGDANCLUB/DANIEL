"""「もしも給料が空から降ってきたら？」の時間割（30fps、約81秒）。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 5.0          # この瞬間（25日の正午）から、給料は空から降ってくる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="k00_open", frames=210, kind="open", t0=0.0, loc="東京・駅前の交差点（25日）"),
    dict(name="k01_rain", frames=180, segs=at(3.0, 180, 6.0), loc="同じ瞬間 ― 東京・駅前",
         captions=[(0.3, 6.0, "給料が[空]から降ってきた", ["1万円札 約20億枚", "重さ 約2000トン"])]),
    dict(name="k02_grab", frames=180, segs=at(MIN, 180, 6.0), card="1分後", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "降った札は[拾った人]のもの", ["自分の給料も", "早い者勝ち"])]),
    dict(name="k03_tax", frames=210, segs=at(10 * MIN, 210, 7.0), card="10分後", loc="東京・上空",
         captions=[(1.0, 7.0, "[天引き]は 本当に天で引く", ["税金と保険料", "約2割を 空で吸いとる"])]),
    dict(name="k04_diet", frames=240, segs=at(H, 240, 8.0), card="1時間後", loc="東京・国会",
         captions=[(1.0, 4.2, "議員は国会に[巨大な網]", ["「集めて", "あとで配ります」"]),
                   (4.2, 8.0, "みんなの[怒り]が爆発", ["「配れ！」", "「ずるいぞ！」"])]),
    dict(name="k05_sky", frames=210, segs=at(30 * DAY, 210, 7.0), card="次の給料日", loc="上空 3,000m",
         captions=[(1.0, 7.0, "給料日は[雲の上]で待ちぶせ", ["気球・飛行機", "だれより先に拾う"])]),
    dict(name="k06_space", frames=240, segs=at(90 * DAY, 240, 8.0), card="3か月後", loc="上空 100km",
         note="※もしもの話なので、息はできることにします",
         captions=[(1.0, 4.2, "札は[宇宙の雲]から降っていた", ["日本の給料", "ぜんぶ ここにある"]),
                   (4.2, 8.0, "社長と議員の[ロケット]が突っこんだ", ["「ぜんぶ私のものだ！」", ""])]),
    dict(name="k07_burst", frames=180, segs=at(90 * DAY + 10, 180, 6.0), loc="上空 100km",
         note="※もしもの話なので、息はできることにします",
         captions=[(0.8, 6.0, "[100年分]の給料が 一度に", ["1万円札", "約2兆4000億枚"])]),
    dict(name="k08_flood", frames=210, segs=at(90 * DAY + H, 210, 7.0), card="その日の午後", loc="東京・駅前の交差点",
         captions=[(1.0, 7.0, "駅前は[札の海]", ["1km四方なら", "深さ 約3m"])]),
    dict(name="k09_value", frames=180, segs=at(91 * DAY, 180, 6.0), card="次の日", loc="東京・コンビニ",
         captions=[(1.0, 6.0, "おにぎり1個 [100万円]", ["お金が多すぎて", "ただの紙に"])]),
    dict(name="k10_park", frames=180, segs=at(98 * DAY, 180, 6.0), card="1週間後", loc="東京・公園",
         captions=[(1.0, 6.0, "1万円札で[雪合戦]", ["拾う人は", "もう いない"])]),
    dict(name="k11_home", frames=180, segs=at(98 * DAY + 8 * H, 180, 6.0), card="その夜", loc="東京・田中さんの家（夜8時）",
         captions=[(1.6, 6.0, "あなたなら[何枚]拾う？", ["それとも", "振込がいい？"])]),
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
