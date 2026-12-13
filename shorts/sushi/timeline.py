"""「もしも定時になると、回転寿司のレーンで帰宅したら？」の時間割（30fps、約59秒）。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（夕方6時＝定時）から、会社員は回転寿司のレーンで帰宅する（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="s02_city", src_from=61, fx=[("frame", 0.0, 1.5)]),
    dict(name="s00_open", frames=150, kind="open", t0=0.0, loc="東京・会社（夕方5時59分）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "white"), ("big", 3.05, 5.0, "定時 発車!!", "red")]),
    dict(name="s01_rule", frames=150, segs=at(3.0, 150, 5.0), loc="同じ瞬間 ― 東京・上空",
         captions=[(0.3, 5.0, "帰り道は[回転寿司のレーン]", ["お皿に すわって", "そのまま 家まで"])]),
    dict(name="s02_city", frames=180, segs=at(5 * MIN, 180, 6.0), card="5分後", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "時速[300km]で帰宅", ["満員電車より", "ずっと速い"])],
         fx=[("cutin", 1.0, 2.2, "時速300km!!", "red")]),
    dict(name="s03_plates", frames=180, segs=at(DAY, 180, 6.0), card="次の日", loc="東京・会社",
         captions=[(1.0, 6.0, "お皿の色で[給料]がバレる", ["金の皿は 部長", "100円皿は 新人"])]),
    dict(name="s04_diet", frames=150, segs=at(3 * DAY, 150, 5.0), card="3日後", loc="東京・国会",
         captions=[(1.0, 5.0, "議員だけ[特急レーン]", ["「特別な", "お皿です」"])],
         fx=[("cutin", 2.0, 3.2, "特急 金の皿!!", "gold")]),
    dict(name="s05_jam", frames=180, segs=at(7 * DAY, 180, 6.0), card="1週間後", loc="東京・上空（夕方6時）",
         captions=[(1.0, 6.0, "夕方6時の[皿渋滞]", ["お皿が", "タワーになる"])]),
    dict(name="s05b_izakaya", frames=255, segs=at(11 * DAY, 255, 8.5), card="金曜日", loc="東京・居酒屋（夕方6時）",
         captions=[(1.0, 4.8, "金曜は[居酒屋]に寄り道", ["レーンが", "のれんをくぐる"]), (4.8, 8.5, "通りすぎながら[乾杯]", ["ビールと焼き鳥を", "取って そのまま帰る"])],
         fx=[("cutin", 1.0, 2.2, "寄り道!!", "red")]),
    dict(name="s06_space", frames=210, segs=at(30 * DAY, 210, 7.0), card="1か月後", loc="土星のまわり",
         note="※もしもの話なので、息はできることにします",
         captions=[(0.3, 3.5, "帰宅レーンが[土星]までのびた", ["", ""]), (3.5, 7.0, "会社員が[宇宙]を大回転", ["", ""])],
         fx=[("frame", 0.0, 7.0)]),
    dict(name="s07_home", frames=180, segs=at(30 * DAY + H, 180, 6.0), card="その夜", loc="東京・田中さんの家（夜7時）",
         captions=[(1.8, 6.0, "あなたは[何周]で帰れる？", ["", ""])],
         fx=[("big", 1.0, 1.8, "もう一周!!", "red")]),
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
