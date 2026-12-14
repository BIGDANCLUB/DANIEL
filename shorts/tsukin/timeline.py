"""「もしも通勤手当が1メートル1円だったら？」の時間割（30fps、約53.5秒）。最後の「次はどんなもしも」の画面はなし。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（月曜の朝8時）から、通勤手当が 1メートル＝1円 になる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="t05_moon", src_from=91, fx=[("frame", 0.0, 1.5)]),
    dict(name="t00_open", frames=150, kind="open", t0=0.0, loc="東京・駅前（月曜の朝8時）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "gold"), ("big", 3.05, 5.0, "1m 1円!!", "gold")]),
    dict(name="t01_far", frames=180, segs=at(DAY, 180, 6.0), card="次の日", loc="東京・駅のホーム",
         captions=[(0.3, 6.0, "片道[50km]で 1日10万円", ["月給より", "通勤手当"])],
         fx=[("cutin", 1.4, 2.6, "1日 10万円!!", "gold")]),
    dict(name="t02_loop", frames=180, segs=at(2 * DAY, 180, 6.0), card="2日後", loc="東京・環状線",
         captions=[(1.0, 6.0, "みんな[遠回り]", ["環状線を 10周", "してから 出社"])]),
    dict(name="t03_house", frames=180, segs=at(7 * DAY, 180, 6.0), card="1週間後", loc="東京・会社のとなり",
         captions=[(1.0, 6.0, "[駅近]の家が 大不人気", ["会社のとなりは", "0円"])]),
    dict(name="t04_hawaii", frames=180, segs=at(30 * DAY, 180, 6.0), card="1か月後", loc="南の島の空港",
         captions=[(1.0, 6.0, "[南の島]から 出勤", ["1日", "1300万円"])],
         fx=[("cutin", 1.4, 2.6, "飛行機 通勤!!", "red")]),
    dict(name="t05_moon", frames=210, segs=at(YEAR, 210, 7.0), card="1年後", loc="月",
         captions=[(1.0, 7.0, "[月]から 出勤", ["片道", "3億8400万円"])],
         fx=[("flash", 3.0, "gold"), ("big", 3.05, 5.4, "3億8400万円!!", "gold")]),
    dict(name="t06_mars", frames=180, segs=at(YEAR + 30 * DAY, 180, 6.0), card="その1か月後", loc="宇宙（火星から国会へ）",
         captions=[(1.0, 6.0, "議員も[火星]に 引っ越し", ["国会まで", "片道 7800万km"])]),
    dict(name="t07_home", frames=300, segs=at(YEAR + 31 * DAY, 300, 10.0), card="その夜", loc="東京・田中さんの家",
         captions=[(0.8, 4.4, "妻の[おすすめ物件]", ["", ""]),
                   (4.6, 10.0, "妻は[地球]に 残るらしい", ["", ""])],
         fx=[("big", 4.4, 6.4, "単身赴任!?", "red")]),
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
