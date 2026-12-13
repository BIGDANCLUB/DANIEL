"""「もしも本音を隠すと、背中に本音を叫ぶ応援団が現れたら？」の時間割（30fps、約63秒）。台本は SCRIPT.md。
e は「ルールが変わってから」の経過秒。segs = [(コマ数, e0, e1)]。
最初の t00_teaser はチラ見せ（あとの場面のコマを使う。3Dは書き出さない）。冒頭のカメラは揺らさない。
fx は合成で重ねる演出：("frame", a, b)＝虹のふち、("flash", t, 色)、("cutin", a, b, 文字, 色)、("big", a, b, 文字, 色)。"""

FPS = 30
MIN = 60
H = 3600
DAY = 86400
YEAR = 365 * DAY
T_VANISH = 3.0          # この瞬間（月曜の朝9時）から、本音を隠すと背中に応援団が現れる（部品の名前に合わせて T_VANISH）
T_RULE = T_VANISH


def segs(*parts):
    return list(parts)


def at(e0, frames, dur):
    return segs((frames, e0, e0 + dur))


SHOTS = [
    dict(name="t00_teaser", frames=45, kind="teaser", src="o05_diet", src_from=91, fx=[("frame", 0.0, 1.5)]),
    dict(name="o00_open", frames=150, kind="open", t0=0.0, loc="東京・会社（月曜の朝）",
         fx=[("frame", 0.0, 5.0), ("flash", 3.0, "white"), ("big", 3.05, 5.0, "本音 応援団 参上!!", "red")]),
    dict(name="o01_rule", frames=150, segs=at(3.0, 150, 5.0), loc="同じ瞬間 ― 東京・駅前",
         captions=[(0.3, 5.0, "本音を隠すと[応援団]が出る", ["本音が大きいほど", "人数がふえる"])]),
    dict(name="o02_office", frames=180, segs=at(H, 180, 6.0), card="1時間後", loc="東京・会社（会議室）",
         captions=[(1.0, 6.0, "会議は[本音]で大さわぎ", ["「いい案ですね」", "→「つまらーん!!」"])]),
    dict(name="o03_izakaya", frames=180, segs=at(11 * H, 180, 6.0), card="その夜", loc="東京・居酒屋（夜8時）",
         captions=[(1.0, 6.0, "応援団が[店からあふれる]", ["「いやあ 楽しいですね」", "→「帰って寝たいー!!」"])],
         fx=[("cutin", 2.6, 3.8, "本音 満員!!", "red")]),
    dict(name="o04_home", frames=150, segs=at(DAY, 150, 5.0), card="次の日", loc="東京・田中さんの家（夜7時）",
         captions=[(1.2, 5.0, "家でも[本音]がバレる", ["「おいしいよ」", "→「しょっぱいー!!」"])]),
    dict(name="o05_diet", frames=180, segs=at(3 * DAY, 180, 6.0), card="3日後", loc="東京・国会（本会議場）",
         captions=[(1.0, 6.0, "国会の応援団は[500人]", ["「国民のために」", "→「選挙のためだー!!」"])],
         fx=[("cutin", 2.4, 3.8, "応援団 500人!!", "gold")]),
    dict(name="o06_city", frames=180, segs=at(7 * DAY, 180, 6.0), card="1週間後", loc="東京・駅前の交差点",
         captions=[(1.0, 6.0, "日本中が[応援団]でいっぱい", ["電車にも", "乗りきれない"])]),
    dict(name="o07_space", frames=210, segs=at(30 * DAY, 210, 7.0), card="1か月後", loc="上空 400km",
         note="※もしもの話なので、宇宙でも声は聞こえることにします",
         captions=[(0.3, 3.5, "本音の大合唱が[宇宙]に届いた", ["", ""]), (3.5, 7.0, "宇宙人にも[応援団]が出た", ["「地球こわいー!!」", ""])],
         fx=[("frame", 0.0, 7.0)]),
    dict(name="o08_honne", frames=180, segs=at(31 * DAY, 180, 6.0), card="次の日", loc="東京・会社",
         captions=[(1.0, 6.0, "本音を言うと[応援団]は消える", ["「今日は", "定時で帰ります！」"])],
         fx=[("flash", 2.0, "white"), ("big", 2.05, 4.0, "スッキリ!!", "rainbow")]),
    dict(name="o09_home", frames=180, segs=at(31 * DAY + 10 * H, 180, 6.0), card="その夜", loc="東京・田中さんの家（夜8時）",
         captions=[(1.6, 6.0, "あなたの[本音]は 何人？", ["応援団", "何人出そう？"])]),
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
