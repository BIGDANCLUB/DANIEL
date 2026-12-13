"""「もしも1日だけ、会社の役職の偉い順が反対になったら？」の時間割（30fps、約58.5秒）。最後の「次はどんなもしも」の画面はなし。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（月曜の朝9時）から夜12時まで、役職の偉い順が反対になる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="g02_tea", src_from=91, fx=[("frame", 0.0, 1.5)]),
    dict(name="g00_open", frames=150, kind="open", t0=0.0, loc="東京・会社（月曜の朝9時）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "rainbow"), ("big", 3.05, 5.0, "下克上!!", "rainbow")]),
    dict(name="g01_pyramid", frames=180, segs=at(3.0, 180, 6.0), loc="同じ瞬間 ― 東京・会社",
         captions=[(0.3, 6.0, "会社が[さかさま]に", ["ヒラ300人が いちばん上", "社長1人が いちばん下"])]),
    dict(name="g02_tea", frames=210, segs=at(H, 210, 7.0), card="1時間後", loc="東京・会社",
         captions=[(1.0, 7.0, "社長が[300人分]のお茶くみ", ["「ぬるい！」", "「おかわり！」"])],
         fx=[("cutin", 1.6, 2.8, "お茶 300杯!!", "gold")]),
    dict(name="g03_meeting", frames=180, segs=at(2 * H, 180, 6.0), card="2時間後", loc="東京・会社（会議室）",
         captions=[(1.0, 6.0, "ヒラの会議で[ボーナス10倍]", ["全員 一致で", "決まり"])],
         fx=[("flash", 3.0, "gold"), ("big", 3.05, 5.2, "可決!!", "gold")]),
    dict(name="g04_copy", frames=210, segs=at(4 * H, 210, 7.0), card="4時間後", loc="東京・会社（コピー室）",
         captions=[(1.0, 7.0, "社長は[コピー1万枚]", ["部長が", "「これ 今日中にね」"])]),
    dict(name="g05_overtime", frames=180, segs=at(9 * H, 180, 6.0), card="夕方6時", loc="東京・会社",
         captions=[(1.0, 6.0, "定時で帰るのは[ヒラ]", ["社長だけ", "残業"])],
         fx=[("cutin", 1.2, 2.4, "ヒラ 定時退社!!", "red")]),
    dict(name="g06_diet", frames=180, segs=at(10 * H, 180, 6.0), card="その夜", loc="東京・国会",
         captions=[(1.0, 6.0, "国会でも[国民]がいちばん上", ["議員が", "お茶をくむ"])]),
    dict(name="g07_midnight", frames=210, segs=at(15 * H - 4, 210, 7.0), card="夜12時", loc="東京・会社",
         captions=[(1.2, 7.0, "夜12時 [元]にもどる", ["社長が ぽつり", "「…下っぱ 楽しかった」"])],
         fx=[("flash", 0.15, "rainbow")]),
    dict(name="g08_home", frames=210, segs=at(15 * H + 30 * MIN, 210, 7.0), card="その夜", loc="東京・田中さんの家（夜12時半）",
         captions=[(2.6, 7.0, "あなたの会社で[一番上]は誰？", ["", ""])]),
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
