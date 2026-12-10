"""「もしも嘘をつくと体が浮いたら？」の時間割（30fps、約86秒）。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。"""

FPS = 30
DAY = 86400
H = 3600
YEAR = 365 * DAY
T_VANISH = 5.0          # この瞬間から「嘘1回で1m浮く」世界になる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="u00_open", frames=210, kind="open", t0=0.0, loc="東京・国会（本会議場）"),
    dict(name="u01_rule", frames=120, segs=at(2.0, 120, 4.0), loc="同じ瞬間 ― 東京・国会",
         captions=[(0.3, 4.0, "嘘1回で[1m]浮く", ["その日から", "日本中で いっせいに"])]),
    dict(name="u02_home", frames=150, segs=at(10 * H, 150, 5.0), card="その夜", loc="東京・田中さんの家（夜8時）",
         captions=[(1.0, 5.0, "やさしい嘘でも[1m]", ["「…似合うよ」", "天井に頭をぶつけた"])]),
    dict(name="u03_office", frames=150, segs=at(DAY, 150, 3 * H), card="次の日", loc="東京・会社",
         captions=[(1.0, 5.0, "会社の[天井]は人でいっぱい", ["「すぐやります！」", "「いま出ました！」"])]),
    dict(name="u04_city", frames=210, segs=at(7 * DAY, 210, 2 * H), card="1週間後", loc="東京・駅前の交差点",
         captions=[(1.0, 3.8, "[正直者]だけが地面を歩く", ["空は", "嘘つきでいっぱい"]),
                   (3.8, 7.0, "1年で[約600m]浮く", ["人は1日 平均1.65回 嘘をつく", "スカイツリー（634m）にあと少し"])]),
    dict(name="u05_diet", frames=180, segs=at(10 * DAY, 180, 2 * H), card="10日後", loc="東京・国会",
         captions=[(1.0, 6.0, "国会で[答弁]がはじまった", ["「記憶にございません」", "「適切に対処します」"])]),
    dict(name="u06_plane", frames=210, segs=at(10 * DAY + 5 * H, 210, 600), card="その日の夕方", loc="上空 10,000m",
         captions=[(1.0, 3.8, "上空[1万m]は −50℃", ["旅客機と", "同じ高さ"]),
                   (3.8, 7.0, "空気は地上の[4分の1]", ["ポテチの袋が", "パンパンにふくらむ"])]),
    dict(name="u07_edge", frames=180, segs=at(13 * DAY, 180, 1800), card="3日後", loc="上空 100km",
         note="※もしもの話なので、息はできることにします",
         captions=[(1.0, 6.0, "ついに[大気圏]スレスレ", ["地上から 100km", "ここから先は 宇宙"])]),
    dict(name="u08_debate", frames=300, segs=at(13 * DAY + H, 300, 10.0), loc="上空 100km",
         note="※もしもの話なので、息はできることにします",
         captions=[(0.6, 5.0, "大気圏スレスレで[舌戦]", ["「あなたこそ嘘つきだ！」", "「あなたこそ！」"]),
                   (5.0, 10.0, "「嘘はついていない」で[また浮く]", ["言い返すほど", "宇宙に近づく"])]),
    dict(name="u09_ground", frames=180, segs=at(13 * DAY + 2 * H, 180, 6.0), card="そのころ地上では", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "みんなの声は[ひとつ]", ["「降りてこい！」", "「本当のことを言え！」"])]),
    dict(name="u10_truth", frames=180, segs=at(14 * DAY, 180, 6.0), card="次の日", loc="上空 100km",
         note="※もしもの話なので、息はできることにします",
         captions=[(1.0, 6.0, "[本当のこと]を言うと 1m下がる", ["「…本当は」", "「覚えています」"])]),
    dict(name="u11_down", frames=180, segs=at(30 * DAY, 180, 2 * H), card="半月後", loc="上空 3,000m",
         captions=[(1.0, 6.0, "地上まで[10万回]の白状", ["100km おりるには", "本当のことを 10万回"])]),
    dict(name="u12_land", frames=180, segs=at(60 * DAY, 180, 6.0), card="2か月後", loc="東京・国会",
         captions=[(1.0, 6.0, "やっと[地上]に帰ってきた", ["国会では", "もう嘘がつけない"])]),
    dict(name="u13_home", frames=180, segs=at(60 * DAY + 10 * H, 180, 6.0), card="その夜", loc="東京・田中さんの家（夜8時）",
         captions=[(1.0, 6.0, "あなたなら[正直]に言える？", ["それとも", "1m 浮く？"])]),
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
