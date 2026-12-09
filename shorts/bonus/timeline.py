"""「もしも冬のボーナスがなかったら？」の時間割（30fps、約92秒）。台本は SCRIPT.md。
e は「ボーナスが消えてから」の経過秒。segs = [(コマ数, e0, e1)]。"""

FPS = 30
DAY = 86400
YEAR = 365 * DAY
H = 3600
T_VANISH = 5.6          # 明細を開いた瞬間に、ボーナスが消える


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="b00_open", frames=210, kind="open", t0=0.0, loc="東京・会社（12月10日 朝9時）"),
    dict(name="b01_zero", frames=120, segs=at(0.0, 120, 4.0), loc="同じ瞬間 ― 東京・会社",
         captions=[(0.4, 4.0, "その朝、[ボーナス]が0円になった", ["日本中の会社で", "いっせいに"])]),
    dict(name="b02_confuse", frames=135, segs=at(10 * 60, 135, 300), card="10分後", loc="東京・会社",
         captions=[(1.0, 4.5, "[？]が止まらない", ["印刷のまちがい？", "振りこみがおくれてる？"])]),
    dict(name="b03_home", frames=150, segs=at(12 * H, 150, 600), card="その夜", loc="東京・田中さんの家（夜9時）",
         captions=[(1.0, 5.0, "ボーナス払いの[請求]は来る", ["住宅ローン・車・冷蔵庫", "払う日は、決まったまま"])]),
    dict(name="b04_heat", frames=150, segs=at(DAY, 150, 3 * H), card="次の日", loc="東京・会社",
         captions=[(1.0, 5.0, "怒りで[室温]が上がる", ["人の体は1人 約100Wの熱を出す", "200人で、電気ストーブ20台分"])]),
    dict(name="b05_reveal", frames=150, segs=at(3 * DAY, 150, 300), card="3日後", loc="同じ会社 ― 社長室",
         captions=[(1.0, 5.0, "[社長]のボーナスは出ていた", ["そのうわさは", "1時間で全員に広まった"])]),
    dict(name="b06_shout", frames=150, segs=at(3 * DAY + H, 150, 5.0), loc="同じ会社（1時間後）",
         captions=[(0.6, 5.0, "怒りの[声]で窓がふるえる", ["200人の声は 約100dB", "電車のガード下と同じくらい"])]),
    dict(name="b07_strike", frames=180, segs=at(7 * DAY, 180, 2 * H), card="1週間後", loc="東京・会社の前",
         captions=[(1.0, 6.0, "ついに[ストライキ]", ["2025年、日本のストは77件", "1974年は 9,581件"])]),
    dict(name="b08_empty", frames=120, segs=at(7 * DAY + 3 * H, 120, 1800), loc="同じ日 ― 会社の中",
         captions=[(0.4, 4.0, "会社が[止まった]", ["電話は", "鳴りっぱなし"])]),
    dict(name="b09_riot", frames=270, segs=at(14 * DAY, 270, 9.0), card="2週間後", loc="東京・会社",
         captions=[(1.0, 4.6, "会社の中で[大暴れ]", ["書類が", "吹雪のように舞う"]),
                   (4.6, 9.0, "全員で跳ねると[床]がゆれる", ["200人の体重は", "合わせて約12トン"])]),
    dict(name="b10_peak", frames=120, segs=at(14 * DAY + 9.0, 120, 4.0), loc="東京・会社",
         captions=[(0.3, 4.0, "[怒り]はおさまらない", ["2週間たっても", "ボーナスは0円"])]),
    dict(name="b11_diet", frames=150, segs=at(15 * DAY, 150, 600), card="15日後", loc="東京・国会",
         captions=[(1.0, 5.0, "[国会議員]のボーナスは出ていた", ["国会議員の冬の手当は", "1人 約300万円"])]),
    dict(name="b12_city", frames=240, segs=at(16 * DAY, 240, 8.0), card="16日後", loc="東京・街の交差点",
         captions=[(1.0, 4.2, "[街中]で大暴動", ["怒りは", "日本中に広がった"]),
                   (4.2, 8.0, "みんなで押すと[車]がゆれる", ["車は 約1.5トン", "20人なら1人75kg分"])]),
    dict(name="b13_giveup", frames=135, segs=at(16 * DAY + 6 * H, 135, 4.5), card="その夜", loc="東京・記者会見",
         captions=[(0.6, 4.5, "[もうダメだ]！", ["社長も国も", "ついに折れた"])]),
    dict(name="b14_double", frames=150, segs=at(21 * DAY, 150, 5.0), card="3週間後", loc="東京・会社",
         captions=[(1.0, 5.0, "ボーナス[倍額]支給", ["平均 約41万円が", "約82万円に"])]),
    dict(name="b15_shop", frames=240, segs=at(24 * DAY, 240, 2 * H), card="その週末", loc="東京・商店街",
         captions=[(1.0, 4.4, "みんなで[爆買い]", ["お金がまわって", "街が元気になる"]),
                   (4.4, 8.0, "あなたなら[何に使う]？", ["ボーナスが", "倍になったら"])]),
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
    raise KeyError(name)
