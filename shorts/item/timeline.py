"""「もしも街中にアイテムボックスがあったら？（遅刻しそうな人ほど良いアイテムが出る）」の時間割（30fps、約53.5秒）。締めの画面はなし。台本は SCRIPT.md。
e は「アイテムボックスが現れてから」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
視聴データからの決まり：0秒目は画面いっぱいに色が爆発している絵。ルールを説明するだけの場面は作らない。どの場面も前より大きく狂った絵にする。
アイテムボックスは特定のゲームのまねをしない（「？」マーク・バナナ・甲羅・星・キノコ・雷は使わない）。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（月曜の朝8時50分）に、街中にアイテムボックスが現れる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="i04_sky", src_from=91, fx=[("frame", 0.0, 1.5)]),
    dict(name="i00_open", frames=150, kind="open", t0=0.0, loc="東京・駅前の交差点（月曜の朝8時50分）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "rainbow"), ("big", 3.4, 5.0, "ジェット靴!!", "rainbow")]),
    dict(name="i01_buchou", frames=180, segs=at(1 * MIN, 180, 6.0), card="1分後", loc="東京・会社の前",
         captions=[(0.4, 6.0, "早く来た人は[ハズレ]", ["中身は", "ティッシュ1枚"])],
         fx=[("cutin", 2.2, 3.4, "ティッシュ…!?", "blue")]),
    dict(name="i02_late", frames=180, segs=at(9 * MIN, 180, 6.0), card="8時59分", loc="東京・オフィス街",
         captions=[(0.6, 6.0, "遅刻しそうな人ほど[大当たり]", ["ロケット", "ワープ扉"])],
         fx=[("flash", 1.6, "gold"), ("cutin", 1.6, 2.8, "大当たり!!", "gold")]),
    dict(name="i03_bed", frames=180, segs=at(DAY + 9 * MIN, 180, 6.0), card="次の日", loc="東京・田中さんの家（寝室）",
         captions=[(1.0, 6.0, "寝坊したら[ワープ]", ["ふとんから", "会社まで 0秒"])],
         fx=[("flash", 2.8, "rainbow"), ("big", 2.85, 4.6, "ワープ!!", "rainbow")]),
    dict(name="i04_sky", frames=210, segs=at(7 * DAY + 9 * MIN, 210, 7.0), card="1週間後", loc="東京・朝の空",
         captions=[(1.0, 7.0, "みんな[わざと]寝坊", ["朝9時の空が", "大渋滞"])],
         fx=[("flash", 3.0, "gold"), ("big", 3.05, 5.2, "わざと寝坊!!", "gold")]),
    dict(name="i05_diet", frames=180, segs=at(30 * DAY, 180, 6.0), card="1か月後", loc="東京・国会",
         captions=[(1.0, 6.0, "遅刻した議員に[最強アイテム]", ["空飛ぶ", "金の玉座"])],
         fx=[("cutin", 1.6, 2.8, "3時間 遅刻!!", "red")]),
    dict(name="i06_moon", frames=180, segs=at(YEAR, 180, 6.0), card="1年後", loc="宇宙",
         captions=[(1.0, 6.0, "[月]がアイテムボックスに", ["中身は", "日本列島ロケット"])],
         fx=[("frame", 0.0, 6.0), ("flash", 2.4, "rainbow"), ("big", 2.45, 4.6, "日本ごと 出勤!!", "rainbow")]),
    dict(name="i07_home", frames=300, segs=at(YEAR + 15 * H, 300, 10.0), card="その夜", loc="東京・田中さんの家（夜11時）",
         captions=[(0.8, 4.4, "帰りが遅いと[ボックス]が出る", ["夜11時に", "帰宅"]),
                   (4.6, 10.0, "家では[妻]が出てきた", ["", ""])],
         fx=[("big", 4.4, 6.4, "ハズレ!!", "red")]),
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
