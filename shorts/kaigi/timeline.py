"""「もしも会議でしゃべる人が、聞く人に1秒10円払ったら？」の時間割（30fps、約53.5秒）。最後の「次はどんなもしも」の画面はなし。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（月曜の朝9時）から、しゃべる人は聞く人1人に1秒10円払う（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="k02_ceo", src_from=91, fx=[("frame", 0.0, 1.5)]),
    dict(name="k00_open", frames=150, kind="open", t0=0.0, loc="東京・会社（月曜の朝9時・会議室）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "gold"), ("big", 3.05, 5.0, "1秒 10円!!", "gold")]),
    dict(name="k01_short", frames=150, segs=at(10.0, 150, 5.0), loc="同じ会議室",
         captions=[(0.3, 5.0, "会議は[3秒]で終わる", ["「えー」の1秒も", "10円"])],
         fx=[("cutin", 1.4, 2.6, "会議 3秒!!", "red")]),
    dict(name="k02_ceo", frames=210, segs=at(DAY, 210, 7.0), card="次の日", loc="東京・会社（朝礼）",
         captions=[(1.0, 7.0, "社長の朝礼は[30分]", ["聞くだけで", "1人 1万8000円"])],
         fx=[("flash", 3.0, "gold"), ("cutin", 3.0, 4.4, "1万8000円!!", "gold")]),
    dict(name="k03_sleep", frames=180, segs=at(DAY + 2 * H, 180, 6.0), card="2時間後", loc="東京・会社（会議室）",
         captions=[(1.0, 6.0, "寝てても[もうかる]", ["いねむりでも", "10円玉が つもる"])]),
    dict(name="k04_nomikai", frames=180, segs=at(DAY + 10 * H, 180, 6.0), card="その夜", loc="東京・居酒屋",
         captions=[(1.0, 6.0, "部長の[武勇伝]が 大人気", ["「その話", "もう一回！」"])],
         fx=[("cutin", 1.4, 2.6, "アンコール!!", "red")]),
    dict(name="k05_diet", frames=210, segs=at(3 * DAY, 210, 7.0), card="3日後", loc="東京・国会",
         captions=[(1.0, 7.0, "国会中継で[全国民]が大もうけ", ["答弁 1時間で", "1人 3万6000円"])],
         fx=[("flash", 3.2, "gold"), ("big", 3.25, 5.4, "3万6000円!!", "gold")]),
    dict(name="k06_space", frames=180, segs=at(7 * DAY, 180, 6.0), card="1週間後", loc="宇宙",
         captions=[(1.0, 6.0, "日本中の[10円玉]が 宇宙から見える", ["", ""])]),
    dict(name="k07_home", frames=300, segs=at(7 * DAY + 12 * H, 300, 10.0), card="その夜", loc="東京・田中さんの家（夕ごはん）",
         captions=[(0.8, 4.4, "お父さんは[だまって]ごはん", ["しゃべると", "10円"]),
                   (4.6, 10.0, "娘が[聞きたがる]理由", ["", ""])],
         fx=[("big", 4.4, 6.4, "ドパッ!!", "rainbow")]),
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
