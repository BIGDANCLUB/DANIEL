"""ニュース解説の猫ミーム #6：たまごっちを作りすぎたバンダイ（12/27 ユーザー指定：日本の候補10）。

python3 catmeme/news_06_tamagotchi.py → out/news_06_tamagotchi.mp4（--sheet N で見本だけ・--audio で音だけ直す）
事実（検索の要約で確認・12/27。記事の本文はこの環境から読めていない）：
- 1996年11月23日、バンダイが初代「たまごっち」を発売
- 大ブームに。買えないという問い合わせが1日1万件をこえた。半日ならんでも買えない行列ができた
- 発売から8か月で国内外の累計1000万個。2年半で4000万個（1998年春の時点で、国内と海外で約2000万個ずつ）
- 買う人が複数の店で重ねて予約したため、予約の数字が実際より大きく見え、作りすぎにつながったと説明されている
- ブームが下り坂になると、店から売れ残りが箱ごと返品された。その間も、部門どうしの連絡不足で新しいシリーズを作りつづけていた（テレビ番組での紹介による）
- 1999年3月期：売上2322億円、経常損失47億円、当期純損失163億円（たまごっちの過剰在庫による特別損失60億円をふくむ）
- その後、新しいたまごっちは2004年まで出さなかった。2004年に赤外線通信つきで再開。立ち直りには約5年かかったとされる
- 2025年8月28日、国内外の累計出荷が1億個を突破（全38機種・50以上の国と地域。日本49%）。2026年11月で発売30年
決まり：実在の人は猫で演じない（会社は団体として猫にする）。会話は想像。たまごっちのキャラクターの絵は出さない（名前だけ）。版権の音は使わない。
確かめられなかったので入れていない話：値段、在庫250万個（台湾の記事だけ）、売れ残りを埋めたという話、セガとの合併の話、社長の辞任、たまごっち目当ての犯罪。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from dopa import cat
from kaisetsu import K, card
from news_01_bitcoin import C, HUH, IMG, _panel, _put, bg, duo, fact, pop, solo, trio
from news_02_hoover import KITTEN, emo, pace, ph, shout
from news_03_pepsi import sheet
from PIL import ImageDraw

TOY, MEET, OFFICE, HOME = bg("", "bg96_hero_toys"), bg("", "bg78_agency_office"), bg("", "bg25_office_desk"), bg("", "bg02_room")
SOUKO, PLANT = bg("", "bg18_backyard"), bg("", "bg03_jp_material_plant")
BD, TA, KY, TO, MS = "バンダイ", "担当", "お客さん", "友だち", "お店"
TM, YY, ZK = "たまごっち", "予約", "在庫"
SMUG, PANIC, STUN, CRY, GLAD, PEEK = M.SMUG, M.PANIC, M.STUN, M.CRY, M.GLAD, M.PEEK
RIZZ, DESK, AWK = "slack_nail_filing_cat", M.DESK, "sad_looking_away_tabby"   # 担当は場面で猫を変える
NORM, SUR, HAPPY, WAIL = M.NORM, M.SUR, M.RICH, M.WAIL
THINK, GLARE, YELL, HUHC = M.THINK, M.GLARE, M.YELL, M.HUHC
CALL, WAVE, SLEEP = "call_customer_service_cat", "wave_waving_cat", "sleepy_sleepy_cat"
N.SCALE.update({CALL: 1.05})
JPF = N.bubble(N.flag("jp", 340), "r")
PH6 = os.path.join(N.D.HERE, "backgrounds", "news", "06_tamagotchi")   # 実写の写真の置き場（あれば ph(…, d=PH6) のコマが出る）
EGG, BOX = N.emoji("\U0001F95A", 230), N.emoji("\U0001F4E6", 260)


def eggs(n, x0, x1, y0, front=0):
    """たまごを n 個、ぽんぽん出す（たまごっちの絵は出さない）"""
    return [dict(img=EGG, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 + (k % 2) * 140, w=200 + (k % 3) * 40, mo="pop", ph=k * 0.23, wob=10, amp=16, t0=0.07 * k, front=k < front) for k in range(n)]


def boxes(n, x0, x1, y0, vy=120, front=1):
    """段ボール箱を n 個、上から降らせる（返品の山）"""
    return [dict(img=BOX, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 - (k % 3) * 170, w=230 + (k % 3) * 40, mo="fly", vy=vy, ph=k * 0.23, wob=8, amp=8, t0=0.06 * k, front=k < front) for k in range(n)]


# ---------------- 図（全部こちらで描いたイメージ。会社の資料ではない） ----------------
def sold():
    im = _panel(1180, 560)
    d = ImageDraw.Draw(im)
    _put(im, "売れた数（国内と海外の合計）", 46, 590, 55)
    for k, (a, v, lab, c_) in enumerate((("発売から8か月", 10, "1000万個", (60, 120, 230)), ("発売から2年半", 40, "4000万個", (225, 40, 40)))):
        x = 340 + 500 * k
        h = int(240 * v / 40)
        d.rectangle((x - 110, 455 - h, x + 110, 455), fill=c_ + (255,))
        _put(im, lab, 66, x, 455 - h - 48, c_)
        _put(im, a, 44, x, 505)
    return im


def pile():
    im = _panel(1100, 560, 40, fill=(255, 250, 235, 255))
    e = N.emoji("\U0001F4E6", 150)
    for k in range(10):
        r, c_ = (0, k) if k < 4 else ((1, k - 4) if k < 7 else ((2, k - 7) if k < 9 else (3, 0)))
        n = 4 - r
        im.alpha_composite(e, (int(550 - n * 85 + c_ * 170), 300 - r * 88))
    _put(im, "売れ残りが 箱ごと帰ってきた", 62, 550, 480, (200, 40, 40))
    _put(im, "※イメージ図", 26, 990, 530, (120, 120, 120))
    return im


SOLD, PILE = sold(), pile()


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    def of(t=PEEK, v=SMUG): return ((TA, t), (BD, v))            # 会社：担当（左）とバンダイ（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # お客さん（左）と友だち（右）
    def md(a=NORM): return ((KY, a), (MS, CALL))                 # 店：お客さん（左）とお店（右）

    # ---- つかみ（0秒目から見せ場。①買えない ②すごく売れた ③作りすぎて余った ④いくらの損、の順） ----
    music(RUSH)
    b += [
        K(TOY, [(KY, SUR, 330)], 0, "たまごっちが\nどこにも売ってない！", [(0, "short_start_chirin", -6), (0.2, "run_away_pyupyupyun", -12)], {"zoom", "still"}, 2.7, "red", font="brush",
          sprites=eggs(5, 900, 1760, 500)),
        fact(TOY, "2年半で 4000万個。\n作っても作っても足りなかった", [(0.0, "shock_piano", -6, 1.6)], 2.9, "yellow"),
        K(SOUKO, [(TA, AWK, C)], 0, "作りすぎて\n山ほど余りました", [(0, "pc_warning", 2), (0.3, "armor_damage_hit", -10)], {"slide", "shake"}, 2.5, "red", font="brush",
          sprites=boxes(9, 150, 1770, 300)),
        duo(MEET, of(AWK, PANIC), 1, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        duo(MEET, of(AWK, STUN), 0, "損は\n60億円です", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.2, "red", font="dela"),
        card("なぜ、売れすぎたのに\n大赤字になったのか？", [(0.0, "don_hit", -8)], 2.9, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. 発売（担当とバンダイ） ----
    music(MAIN)
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "日本の\n[[おもちゃ会社]]です", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.4, place="1996年・バンダイ", note=IMG, pic=JPF, bubble=True),
        duo(MEET, of(RIZZ, SMUG), 0, "新しいおもちゃを\n作りました", [(0, "idea_newtype_01", -8)], (), 1.9),
        duo(MEET, of(RIZZ, SMUG), 1, "どんな物か\n言ってみろ", [(0, "quiz_question_01", -10, 1.2)], (), 1.9),
        *sheet("06_tamagotchi/memo_tama", MEET, of(RIZZ, SMUG), [(0, "peta", -6)],
               [(0, "画面の中の\nペットを育てます"), (0, "世話をしないと\n[[いなくなります]]", (0, "boing_fail", -8))]),
        trio(MEET, (TA, RIZZ), (TM, KITTEN), (BD, SMUG), 1, "どうも、たまごっちです。\nごはんと そうじを お願いします", [(0, "pikon", -8)], {"flash"}, 2.7),
        duo(MEET, of(PEEK, STUN), 1, "世話がいるのか。\nめんどうじゃないか？", [(0, "boing_03", -8)], (), 2.3),
        duo(MEET, of(RIZZ, STUN), 0, "めんどうだから\nかわいいんです", [(0, "sword_shakiin", -10)], (), 2.0),
        trio(MEET, (TA, RIZZ), (TM, KITTEN), (BD, STUN), 1, "夜中でも\nピーピー呼びます", [(0, "pi_beep", -8)], (), 1.9),
        duo(MEET, of(PEEK, SMUG), 1, "こんな小さいのが\n売れるのか？", [(0, "question_hatena_maou", -8)], (), 2.0),
        duo(MEET, of(AWK, SMUG), 0, "……やってみないと\nわかりません", [(0, "button_42", -8)], (), 2.0),
        fact(TOY, "1996年11月23日 発売", [(0.0, "hyoshigi_01", -8)], 2.4),
    ]
    # ---- 2. 大ブーム（お客さんと友だち、お店） ----
    music(RUSH, 40.0)
    b += [
        duo(TOY, md(HAPPY), 0, "たまごっち\nください", [(0, "bell_ring", -4)], {"flash"}, 1.6, place="1997年・おもちゃ屋", note=IMG),
        duo(TOY, md(HAPPY), 1, "売り切れです", [(0, "buzzer_wrong", -10)], (), 1.3),
        duo(TOY, md(SUR), 0, "次は\nいつ入るの？", [(0, "boing_01", -8)], (), 1.5),
        duo(TOY, md(SUR), 1, "わかりません", [(0, "cuckoo_pappo", -10)], (), 1.3),
        solo(TOY, (KY, WAIL), "半日ならんだのにぃぃ", [cat(WAIL, 0.0, -5, 0.0, 1.8)], {"shake"}, 1.9, "red"),
        fact(TOY, "半日ならんでも\n買えない行列ができた", [(0.0, "cheer_applause", -14, 1.8)], 2.8),
        fact(TOY, "買えないという問い合わせは\n1日に1万件をこえた", [(0.0, "bell_tower_goon", -10, 2.0)], 3.0),
        duo(HOME, hm(SUR, THINK), 1, "うちの学校、\nみんな探してるぞ", [(0, "run_away_pyuun", -12)], {"flash"}, 2.0, place="お客さんの家"),
        duo(HOME, hm(SUR, THINK), 0, "持ってる子は\nヒーローだ", [(0, "shine_kira_01", -10)], (), 1.7),
        duo(HOME, hm(NORM, THINK), 0, "いい手を\n思いついた", [(0, "newtype_like", -8)], (), 1.7),
        duo(HOME, hm(HAPPY, THINK), 0, "[[3つの店]]に\n予約してきた", [(0, "card_place", -5)], (), 1.9, "yellow"),
        duo(HOME, hm(HAPPY, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        duo(HOME, hm(HAPPY, GLARE), 1, "3つも\nほしいのか？", [(0, "button_13", -8)], (), 1.6),
        duo(HOME, hm(HAPPY, GLARE), 0, "1つ買えたら\nあとの2つは断る", [(0, "silly", -8)], (), 2.1),
        trio(HOME, (KY, HAPPY), (YY, WAVE), (TO, GLARE), 1, "どうも、予約です。\n同じ人ですが 3人分に見えます", [(0, "spring_byoin", -8)], (), 2.7),
        duo(HOME, hm(HAPPY, GLARE), 1, "それ、会社が\nかんちがいするぞ", [(0, "frying_pan_kaan", -8)], (), 2.1),
        duo(HOME, hm(HAPPY, THINK), 1, "……おれも\n5つの店に行ってくる", [(0, "run_away_pyupyu", -12)], (), 2.2, "yellow"),
        trio(HOME, (KY, HAPPY), (YY, WAVE), (TO, THINK), 1, "2人なのに\n[[8人分]]になりました", [(0, "pinpoon_note", -8)], (), 2.1),
    ]
    # ---- 3. 会社は大よろこび ----
    music(WONDER, 60.0)
    b += [
        duo(OFFICE, of(DESK, SMUG), 0, "予約が\nすごい数です", [(0, "price_display", -8)], {"flash"}, 1.7, place="バンダイの本社", note=IMG),
        duo(OFFICE, of(DESK, GLAD), 1, "全部 作れ！", [(0, "power_up", -8)], (), 1.3, "yellow"),
        duo(OFFICE, of(DESK, GLAD), 0, "工場が\n足りません", [(0, "button_03", -8)], (), 1.5),
        duo(OFFICE, of(DESK, GLAD), 1, "ふやせ！\n作れば作るだけ売れる！", [(0, "hero_pose", -12, 1.2)], (), 2.2),
        trio(PLANT, (TA, DESK), (TM, KITTEN), (BD, GLAD), 1, "毎日 どんどん\n生まれてます", [(0, "pafu", -6)], {"flash"}, 1.9, place="工場", note=IMG),
        duo(OFFICE, of(DESK, GLAD), 0, "発売から8か月で\n[[1000万個]]です", [(0, "coin_chariin", -8)], (), 2.3),
        duo(OFFICE, of(DESK, GLAD), 0, "海外でも同じくらい\n売れてます", [(0, "pinpoon_correct", -10)], (), 2.2),
        K(OFFICE, [], None, "", [(0, "fanfare_pararappara", -8)], {"dark"}, 3.6, pic=SOLD),
        emo((BD, GLAD), "笑いが\n止まらん！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.1),
        duo(OFFICE, of(AWK, GLAD), 0, "あの、予約は同じ人が\n何回も書いてるかも", [(0, "bleep_short_01", -10)], (), 2.5),
        duo(OFFICE, of(AWK, SMUG), 1, "売れてるんだから\n細かいことはいい", [(0, "papa", -8)], (), 2.1),
        card("※数えていたのは\n人数ではなく、予約の数でした", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 2.4),
    ]
    # ---- 4. ブームが終わる ----
    music(MAIN, 30.0)
    b += [
        duo(HOME, hm(NORM, THINK), 0, "たまごっち、\nもうあきた", [(0, "deflate_hyororo", -16, 1.0)], {"flash"}, 1.7, place="1998年・お客さんの家"),
        duo(HOME, hm(NORM, GLARE), 1, "あんなに\nならんだのに！？", [(0, "kote", -8)], (), 1.8),
        duo(HOME, hm(NORM, GLARE), 0, "もう みんな\n持ってるし", [(0, "puni", -6)], (), 1.6),
        duo(TOY, ((MS, CALL), (TM, KITTEN)), 0, "たまごっちが\n売れなくなった……", [(0, "xylophone_transition", -10)], {"whip"}, 2.0, place="おもちゃ屋", note=IMG),
        duo(TOY, ((MS, CALL), (TM, KITTEN)), 1, "ぼく、まだ\nたくさんいます", [(0, "eat_taberu_01", -8)], (), 1.8),
        duo(TOY, ((MS, CALL), (TM, KITTEN)), 0, "会社に\n返します", [(0, "switch_press", -8)], (), 1.4),
        duo(OFFICE, of(AWK, SMUG), 0, "予約のキャンセルが\n止まりません", [(0, "cursor_move_01", -8)], {"flash"}, 2.0, place="バンダイの本社"),
        trio(OFFICE, (TA, AWK), (YY, WAVE), (BD, SMUG), 1, "どうも、予約です。\n3つのうち2つは 取り消しです", [(0, "jan", -8)], (), 2.6),
        duo(OFFICE, of(AWK, STUN), 0, "それと……店から\n箱が帰ってきてます", [(0, "gugi", -8)], (), 2.2),
        trio(SOUKO, (TA, AWK), (ZK, SLEEP), (BD, STUN), 1, "どうも、在庫です。\n箱ごと帰ってきました", [(0, "fall_hyuu", -8, 1.2)], {"flash"}, 2.4),
        K(SOUKO, [], None, "", [(0, "doon_movie", -8, 1.8)], {"dark"}, 3.8, pic=PILE),
        duo(OFFICE, of(AWK, PANIC), 1, "作るのを\n止めろ！", [(0, "taiko_dodon_02", -6)], (), 1.5),
        solo(OFFICE, (TA, AWK), "……工場では、新しいのを\nまだ作ってます", [(0, "gong_dora_jaan", -6, 1.5)], {"dark"}, 2.4),
        solo(OFFICE, (BD, STUN), "…………まだ？", [(0, "free_doubt_remix_a", -8)], {"zoom"}, 1.6),
        duo(OFFICE, of(AWK, PANIC), 0, "売る人と作る人で\n話ができてませんでした", [(0, "tom_high_maou", -8)], (), 2.6),
        duo(OFFICE, of(AWK, PANIC), 1, "となりの部屋だろ！\n話をしろーー！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.3, "red", emo="oko"),
    ]
    # ---- 5. 決算 ----
    b += [
        duo(MEET, of(DESK, CRY), 1, "今年の成績を\n言ってみろ……", [(0, "quiz_den", -8)], {"whip"}, 2.0, place="1999年・決算", note=IMG),
        *sheet("06_tamagotchi/memo_loss", MEET, of(DESK, CRY), [(0, "card_flip", -6)],
               [(0, "在庫の損が\n[[60億円]]です", (0, "doon_heavy", -8)), (0, "会社ぜんぶでは\n[[163億円]]の赤字です", (0, "explosion_02", -5, 1.6))]),
        pop((BD, PANIC), "売れすぎて赤字かよ！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "purple", 2.0),
        duo(MEET, of(AWK, CRY), 1, "4000万個も\n売れたのに……", [(0, "tear_drop", -6)], (), 1.9),
        duo(MEET, of(DESK, CRY), 0, "売れた数より\n作った数が多すぎました", [(0, "bleep_short_02", -8)], (), 2.5),
        duo(MEET, of(AWK, CRY), 1, "しばらく\nたまごっちは休みだ", [(0, "chiin_01", 0, 1.6)], (), 2.1),
        fact(MEET, "新しいたまごっちは\n2004年まで出なかった", [(0.0, "boon", -8)], 2.9),
        duo(HOME, hm(NORM, THINK), 0, "そういえば たまごっち、\nどうなったんだろう", [(0, "page_turn_01", -6)], {"flash"}, 2.4, place="2003年・お客さんの家"),
        duo(HOME, hm(NORM, THINK), 1, "店で\n見なくなったな", [(0, "kon", -4)], (), 1.6),
    ]
    # ---- 6. 復活 ----
    music(RUSH, 40.0)
    b += [
        duo(MEET, of(RIZZ, SMUG), 0, "そろそろ\nもう一度やりましょう", [(0, "thinking_time", -12, 1.4)], {"flash"}, 2.2, place="2004年・バンダイ", note=IMG),
        duo(MEET, of(RIZZ, STUN), 1, "……また\n余らないだろうな", [(0, "vibraslap", -8)], (), 1.9),
        duo(MEET, of(RIZZ, SMUG), 0, "今度は たまごっち同士が\n[[通信]]できます", [(0, "pikon_boot", -8)], (), 2.5),
        trio(MEET, (TA, RIZZ), (TM, KITTEN), (BD, SMUG), 1, "どうも、帰ってきました。\n友だちと あそべます", [(0, "shine_kiraan_maou", -10)], {"flash"}, 2.5),
        *sheet("06_tamagotchi/memo_after", MEET, of(DESK, GLAD), [(0, "card_place", -5)],
               [(0, "2004年に\nもう一度 出しました"), (0, "2025年に 累計\n[[1億個]]をこえました", (0, "pinpoon_correct", -10)), (1, "30年 つづいたか……", (0, "sparkle_kirakira_01", -10))]),
        duo(HOME, hm(HAPPY, THINK), 0, "たまごっち、\nまた買った", [(0, "chirin", -8)], {"flash"}, 1.7, "yellow", place="今・お客さんの家"),
        duo(HOME, hm(HAPPY, GLARE), 1, "あきたんじゃ\nなかったのか", [(0, "boing_02", -8)], (), 1.8),
        duo(HOME, hm(HAPPY, GLARE), 0, "今度は\n子どもの分", [(0, "sit_cute_chokon", -6)], (), 1.5),
    ]
    # ---- 7. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "taiko_don", -8)], 1.2, "yellow", {"big"}),
        K(None, [], None, "たまごっちは、[[買えない]]ほどの大ブームになった", [(0, "button_09", -8)], (), 3.4,
          recap=duo(TOY, md(SUR), 1, "売り切れです")),
        K(None, [], None, "買う人は、[[いくつもの店]]で予約した", [(0, "button_17", -8)], (), 3.2,
          recap=duo(HOME, hm(HAPPY, GLARE), 0, "[[3つの店]]に\n予約してきた")),
        K(None, [], None, "会社は予約を信じて作り、[[ブームが終わって]]余った", [(0, "click_tap_select_button", -8)], (), 3.7,
          recap=trio(SOUKO, (TA, AWK), (ZK, SLEEP), (BD, STUN), 1, "どうも、在庫です。\n箱ごと帰ってきました")),
        K(None, [], None, "在庫の損は[[60億円]]。でも今は[[累計1億個]]", [(0, "button_26", -8)], (), 3.5,
          recap=trio(MEET, (TA, RIZZ), (TM, KITTEN), (BD, SMUG), 1, "どうも、帰ってきました。\n友だちと あそべます")),
        duo(MEET, of(DESK, SMUG), 0, "新しいのに\n予約が殺到してます", [(0, "beben", -8)], {"flash"}, 2.1, place="その後・会議室", note=IMG),
        duo(MEET, of(DESK, GLAD), 1, "よし、\n全部 作れ！", [(0, "jump_low", -8)], (), 1.5, "yellow"),
        solo(MEET, (TA, AWK), "…………", [(0, "freeze_kochiin", -8)], {"zoom"}, 1.2),
        pop((BD, PANIC), "ちがう！まず\n人数を数えろーー！！", [(0, "explosion_dokaan", -6, 1.6)], "purple", 2.1),
        K(M.SUB, [], None, "", [(0, "gong_dora", -12, 2.2)], (), 4.0),
    ]
    b = [x for x in b if x is not None]   # 資料がないコマは入れない
    shout(b)
    pace(b, HOOK)
    return b, bgm


if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_06_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_06_tamagotchi.mp4"), bgm)   # --audio＝音だけ直す
