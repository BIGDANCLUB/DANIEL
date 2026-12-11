"""「もしも文句を言うと口から火が出たら？」の時間割（30fps、約74秒）。冒頭は2秒で火が出る（ボーナス版の維持率から：最初の10秒で4割が離れたため）。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 2.0          # この瞬間（月曜の朝8時）から、文句を言うと口から火が出る（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="h00_open", frames=120, kind="open", t0=0.0, loc="東京・駅前の交差点（月曜の朝）"),
    dict(name="h01_rule", frames=150, segs=at(2.0, 150, 5.0), loc="同じ瞬間 ― 東京・駅前",
         captions=[(0.3, 5.0, "文句1回で[火]が出る", ["小さな文句は 小さな火", "大きな文句は 大きな火"])]),
    dict(name="h02_office", frames=180, segs=at(H, 180, 6.0), card="1時間後", loc="東京・会社",
         captions=[(1.0, 6.0, "会社の[スプリンクラー]が止まらない", ["文句のたびに", "水びたし"])]),
    dict(name="h03_izakaya", frames=180, segs=at(12 * H, 180, 6.0), card="その夜", loc="東京・居酒屋（夜8時）",
         captions=[(1.0, 6.0, "[焼き鳥]が一瞬で焼ける", ["文句を言うほど", "よく焼ける"])]),
    dict(name="h04_station", frames=180, segs=at(DAY, 180, 6.0), card="次の日の朝", loc="東京・駅のホーム",
         captions=[(1.0, 6.0, "電車が遅れて[ホーム]は火の海", ["「またかよ！」", "「会社に遅れる！」"])]),
    dict(name="h05_diet", frames=210, segs=at(3 * DAY, 210, 7.0), card="3日後", loc="東京・国会（本会議場）",
         captions=[(1.0, 4.0, "国会は[ヤジ]で火の海", ["「ちゃんと答えろ！」", "「税金かえせ！」"]),
                   (4.0, 7.0, "議員の文句は[特大]の火", ["「国民の文句が", "うるさい！」"])]),
    dict(name="h06_fire", frames=150, segs=at(3 * DAY + 3 * H, 150, 5.0), card="その日の午後", loc="東京・駅前の交差点",
         captions=[(1.0, 5.0, "[消防車]が足りない", ["119番が", "鳴りやまない"])]),
    dict(name="h07_news", frames=90, segs=at(30 * DAY, 90, 3.0), card="1か月後", loc="東京・駅前の交差点",
         captions=[(0.8, 3.0, "[増税]のニュースが流れた", ["日本中が", "いっせいに"])]),
    dict(name="h08_space", frames=150, segs=at(30 * DAY + 30, 150, 5.0), loc="上空 400km",
         captions=[(0.3, 5.0, "日本の文句が[宇宙]から見える", ["炎の柱は", "大気圏をこえた"])]),
    dict(name="h09_gaman", frames=180, segs=at(37 * DAY, 180, 6.0), card="1週間後", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "文句を[がまん]すると", ["顔が真っ赤に", "ふくらんでいく"])]),
    dict(name="h10_boom", frames=180, segs=at(37 * DAY + 9 * H, 180, 6.0), card="その日の夕方", loc="東京・会社",
         captions=[(1.0, 2.5, "社長の[ひとこと]", ["", ""]), (2.5, 6.0, "ついに[全員]が爆発", ["がまんの", "限界"])]),
    dict(name="h11_power", frames=180, segs=at(90 * DAY, 180, 6.0), card="3か月後", loc="東京・文句発電所",
         captions=[(1.0, 6.0, "文句の火で[発電]", ["電気代は", "0円に"])]),
    dict(name="h12_home", frames=180, segs=at(90 * DAY + 13 * H, 180, 6.0), card="その夜", loc="東京・田中さんの家（夜9時）",
         captions=[(1.6, 6.0, "あなたなら[何回]火をふく？", ["今日の文句", "何回あった？"])]),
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
