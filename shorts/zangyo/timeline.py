"""「もしも定時を過ぎたら、残業代が1分ごとに倍になったら？」の時間割（30fps、約53.5秒）。最後の締めの画面はなし。台本は SCRIPT.md。
e は「定時（夕方6時）から」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
視聴データからの決まり：0秒目は画面いっぱいに色が爆発している絵。ルールを説明するだけの場面は作らない。どの場面も前より大きく狂った絵にする。
残業代は「定時からn分後に 2のn乗 円」（20分後 105万円、30分後 10億円、40分後 1兆円、47分後 140兆円、50分後 1126兆円、60分後 115京円）。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（夕方6時の定時）から、残業代が1分ごとに倍になる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="z04_tsunami", src_from=91, fx=[("frame", 0.0, 1.5)]),
    dict(name="z00_open", frames=150, kind="open", t0=0.0, loc="東京・会社（夕方6時・定時）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "rainbow"), ("big", 3.05, 5.0, "1分ごとに 倍!!", "rainbow")]),
    dict(name="z01_20min", frames=180, segs=at(20 * MIN, 180, 6.0), card="20分後", loc="東京・会社",
         captions=[(0.4, 6.0, "残業代が[105万円]", ["1分ごとに", "倍、倍、倍"])],
         fx=[("flash", 1.4, "gold"), ("cutin", 1.4, 2.6, "105万円!!", "gold")]),
    dict(name="z02_boss", frames=180, segs=at(30 * MIN, 180, 6.0), card="30分後", loc="東京・会社",
         captions=[(1.0, 6.0, "社長が[泣いて]帰らせる", ["残業代", "10億円"])],
         fx=[("cutin", 2.0, 3.2, "帰ってくれ!!", "red")]),
    dict(name="z03_toilet", frames=180, segs=at(40 * MIN, 180, 6.0), card="40分後", loc="東京・会社（トイレ）",
         captions=[(1.0, 6.0, "トイレに[1人]残ってた", ["残業代", "1兆円"])],
         fx=[("flash", 2.6, "rainbow"), ("cutin", 2.6, 3.8, "1兆円!!", "rainbow")]),
    dict(name="z04_tsunami", frames=210, segs=at(47 * MIN, 210, 7.0), card="47分後", loc="東京・オフィス街",
         captions=[(1.0, 7.0, "残業代が[国の予算]をこえた", ["1人で", "140兆円"])],
         fx=[("flash", 3.0, "gold"), ("big", 3.05, 5.2, "140兆円!!", "gold")]),
    dict(name="z05_diet", frames=180, segs=at(50 * MIN, 180, 6.0), card="50分後", loc="東京・国会",
         captions=[(1.0, 6.0, "国会も[札束]に のまれた", ["残業代", "1126兆円"])],
         fx=[("cutin", 1.6, 2.8, "国会 水没!!", "red")]),
    dict(name="z06_earth", frames=180, segs=at(60 * MIN, 180, 6.0), card="1時間後", loc="宇宙",
         captions=[(1.0, 6.0, "地球が[札束]のサイコロに", ["残業代", "115京円"])],
         fx=[("frame", 0.0, 6.0), ("flash", 2.4, "rainbow"), ("big", 2.45, 4.6, "115京円!!", "rainbow")]),
    dict(name="z07_home", frames=300, segs=at(2 * H, 300, 10.0), card="その夜", loc="東京・田中さんの家",
         captions=[(0.8, 4.4, "田中さんは[大金持ち]で帰宅", ["", ""]),
                   (4.6, 10.0, "家の残業代は[払えない]", ["", ""])],
         fx=[("big", 4.4, 6.4, "請求書!!", "red")]),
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
