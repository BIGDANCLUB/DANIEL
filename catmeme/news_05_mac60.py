"""ニュース解説の猫ミーム #5：マクドナルドの「ENJOY!60秒サービス」（12/27 ユーザー指定：日本の候補6）。

python3 catmeme/news_05_mac60.py → out/news_05_mac60.mp4（--sheet N で見本だけ・--audio で音だけ直す）
事実（検索の要約で確認・12/27。記事の本文はこの環境から読めていない）：
- 2012年12月20日、日本マクドナルドが「ビッグマックキャンペーン」を発表。低迷する既存店売上のてこ入れがねらい（2012年12月期の既存店売上は9年ぶりのマイナス）
- 「ENJOY!60秒サービス」：2013年1月4日〜31日の11時〜14時、一部の店をのぞく全国で実施
  会計が終わってから商品を渡すまでを砂時計（ドライブスルーはタイマー）で計る。60秒をこえたらビッグマックなどハンバーガー類の無料券。60秒以内でもコーヒーの無料券
- 発表のあと、ネットには「60秒とか無理」「従業員の労働がハードになる」という声。「60秒マック攻略法」のような指南ページも作られた
- 店員の話（現代ビジネス）：「ポテト、塩抜きで」や、会計のあとに「バーガーを4等分に」といった変わった注文がふえた。会計の前に作り始めるので、結局2回作ることになった。
  砂時計を席に持っていく客もいた。「砂の落ちるのが早い」と疑う声もあった。一方、記者が行った都内の店では目立った混乱はなかった
- J-CAST の記者が先に始めていた六本木ヒルズ店で見たところ、60秒以内がほとんど。バーガーの券が出たのは7人目の客（大量の持ち帰り）
- ひどい形のバーガーが出て批判された、時間のかかる品をわざと頼む客が出た、という記事もある
- 2013年1月の既存店売上高は前年同月比17.0%減（客数8.1%減、客単価9.7%減）。2月は12.1%減。2013年1〜6月は6.3%減。8月に社長の交代を発表
  不振の理由は、安い新商品を減らしたことなども挙げられている（60秒サービスだけのせいとは言えない）
決まり：実在の人は猫で演じない（会社は団体として猫にする。社長の名前は出さない）。会話は想像。版権の音は使わない。会社のロゴや商品の写真は出さない。
確かめられなかったので入れていない話：配った無料券の数、成人の日のビッグマック無料の中身、メニュー表をなくした話。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from kaisetsu import K, card
from news_01_bitcoin import C, HUH, IMG, _panel, _put, bg, duo, fact, pop, solo, trio
from news_02_hoover import emo, pace, ph, shout
from news_03_pepsi import sheet
from PIL import ImageDraw

DINER, BACK, MEET, OFFICE, HOME = bg("", "bg28_ny_diner"), bg("", "bg18_backyard"), bg("", "bg78_agency_office"), bg("", "bg25_office_desk"), bg("", "bg02_room")
PHONE = bg("", "bg90_phone_post")
MC, TA, KY, TO, MS = "マクドナルド", "担当", "お客さん", "友だち", "お店"
SU, PT, UR = "砂時計", "ポテト", "売上"
SMUG, PANIC, STUN, CRY, GLAD, PEEK = M.SMUG, M.PANIC, M.STUN, M.CRY, M.GLAD, M.PEEK
RIZZ, DESK, AWK = "slack_nail_filing_cat", M.DESK, "sad_looking_away_tabby"   # 担当は場面で猫を変える
NORM, SUR, HAPPY, WAIL = M.NORM, M.SUR, M.RICH, M.WAIL
THINK, GLARE, YELL, HUHC = M.THINK, M.GLARE, M.YELL, M.HUHC
CALL, COOK, TIRED = "call_customer_service_cat", "cook_wok_ladle_tabby_cat", "sleepy_sleepy_cat"   # お店：レジ／厨房で必死／へとへと
SAND, FRY, CALC = "stare_big_eyes_tabby_kitten", "eat_pop_cat", "work_dog_staring_computer"
N.SCALE.update({CALL: 1.05})
JPF = N.bubble(N.flag("jp", 340), "r")
PH5 = os.path.join(N.D.HERE, "backgrounds", "news", "05_mac60")   # 実写の写真の置き場（あれば ph(…, d=PH5) のコマが出る）
GLASS, BURGER, POTATO = N.emoji("\u23f3", 300), N.emoji("\U0001F354", 240), N.emoji("\U0001F35F", 240)


def burgers(n, x0, x1, y0, vy=-150, front=1):
    """ハンバーガーとポテトを n 個、飛ばす"""
    return [dict(img=BURGER if k % 3 else POTATO, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 + (k % 3) * 150, w=210 + (k % 3) * 40, mo="fly", vy=vy, ph=k * 0.23, wob=12, amp=10, t0=0.06 * k,
                 front=k < front) for k in range(n)]


def glass(x, y, w=300, front=False):
    return dict(img=GLASS, x=x, y=y, w=w, mo="bob", amp=10, wob=10, front=front)


# ---------------- 図（全部こちらで描いたイメージ。実際の広告や店の表示ではない） ----------------
def ad():
    im = _panel(1100, 600, 40, fill=(255, 248, 225, 255), line=(200, 40, 40, 255))
    e = N.emoji("\u23f3", 150)
    im.alpha_composite(e, (60, 36))
    _put(im, "60秒サービス", 92, 630, 100, (200, 40, 40))
    _put(im, "60秒をこえたら", 50, 300, 240); _put(im, "バーガーの無料券", 62, 760, 240, (200, 40, 40))
    _put(im, "間に合ったら", 50, 300, 350); _put(im, "コーヒーの無料券", 62, 760, 350, (60, 100, 200))
    _put(im, "1月4日〜31日・昼の11時〜14時", 46, 550, 460)
    _put(im, "※イメージ図（実際の広告ではありません）", 26, 550, 550, (120, 120, 120))
    return im


def bars():
    im = _panel(1180, 560)
    d = ImageDraw.Draw(im)
    _put(im, "前の年とくらべた売上（もとからある店）", 44, 590, 60)
    d.rectangle((120, 150, 1060, 156), fill=(20, 30, 60, 255))
    for k, (a, v, lab) in enumerate((("2013年1月", 17.0, "17.0%減"), ("2月", 12.1, "12.1%減"), ("1〜6月", 6.3, "6.3%減"))):
        x = 270 + 320 * k
        h = int(250 * v / 17)
        d.rectangle((x - 75, 156, x + 75, 156 + h), fill=(225, 40, 40, 255))
        _put(im, lab, 54, x, 156 + h + 40, (200, 40, 40))
        _put(im, a, 42, x, 118)
    _put(im, "60秒サービスは 1月だけ", 40, 590, 515, (90, 90, 90))
    return im


AD, BR = ad(), bars()


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    def of(t=PEEK, v=SMUG): return ((TA, t), (MC, v))            # 会社：担当（左）とマクドナルド（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # お客さん（左）と友だち（右）
    def md(a=NORM, m=CALL): return ((KY, a), (MS, m))            # 店：お客さん（左）とお店（右）

    # ---- つかみ（0秒目から見せ場。①どんな決まり ②店が急ぐ ③客のいじわる ④結果、の順） ----
    music(RUSH)
    b += [
        K(DINER, [(KY, HAPPY, 330)], 0, "60秒で出なかったら\nバーガーが無料！", [(0, "short_start_chirin", -6), (0.2, "shine_kira_01", -10)], {"zoom", "still"}, 2.7, "red", font="brush",
          sprites=[glass(1250, 520, 380)]),
        K(BACK, [(MS, COOK, C)], 0, "あと10秒！\n急げーー！！", [(0, "pc_warning", 2), (0.3, "run_away_pyupyupyun", -12)], {"slide", "shake"}, 2.4, "red", font="brush",
          sprites=burgers(9, 150, 1770, 620)),
        duo(DINER, md(HAPPY), 0, "ポテト、\n塩抜きで", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.1, "red", font="dela"),
        duo(DINER, md(HAPPY, COOK), 1, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        fact(DINER, "塩抜きは作り直し。\n60秒には間に合わない", [(0.0, "doon_heavy", -8)], 2.8),
        fact(MEET, "このキャンペーンの月、\n売上は 17%減った", [(0.0, "shock_piano", -6, 1.6)], 2.9, "yellow"),
        card("なぜ、こんなキャンペーンを\n始めてしまったのか？", [(0.0, "don_hit", -8)], 2.9, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. キャンペーンを決める（担当とマクドナルド） ----
    music(MAIN)
    b += [
        duo(MEET, of(PEEK, SMUG), 1, "日本の\n[[ハンバーガーチェーン]]です", [(0, "pinpon_notice", -12, 1.4)], {"flash"}, 2.5, place="2012年12月・マクドナルド", note=IMG, pic=JPF, bubble=True),
        duo(MEET, of(PEEK, SMUG), 1, "うちの今の様子を\n言ってみろ", [(0, "quiz_question_01", -10, 1.2)], (), 2.1),
        *sheet("05_mac60/memo_mac", MEET, of(DESK, SMUG), [(0, "peta", -6)],
               [(0, "バーガーでは\n日本で[[いちばん]]"), (0, "でも売上が\n[[9年ぶり]]に減", (0, "boing_fail", -8))]),
        duo(MEET, of(DESK, CRY), 1, "お客さんを\n呼びもどしたい……", [(0, "tear_drop", -6)], (), 2.0),
        duo(MEET, of(RIZZ, CRY), 0, "いい案が\nあります", [(0, "idea_newtype_01", -8)], (), 1.5),
        duo(MEET, of(RIZZ, SMUG), 0, "うちの強みは\n[[早さ]]です", [(0, "run_away_pyuun", -12)], (), 1.8),
        duo(MEET, of(RIZZ, SMUG), 0, "60秒で出せなかったら\nバーガーの[[無料券]]をあげます", [(0, "coin_chariin", -8)], (), 2.8),
        duo(MEET, of(RIZZ, STUN), 1, "出せなかったら\n損するじゃないか", [(0, "question_hatena_maou", -8)], (), 2.0),
        duo(MEET, of(RIZZ, STUN), 0, "出せば\nいいんです", [(0, "button_22", -8)], (), 1.4),
        duo(MEET, of(RIZZ, GLAD), 1, "……それも\nそうだな", [(0, "sparkle_kirakira_01", -10)], (), 1.6, "yellow"),
        trio(MEET, (TA, DESK), (SU, SAND), (MC, SMUG), 1, "どうも、砂時計です。\n[[60秒]]きっかりで落ちます", [(0, "pikon", -8)], {"flash"}, 2.4),
        duo(MEET, of(DESK, SMUG), 1, "ドライブスルーは\nどうする？", [(0, "car_brake", -12, 1.2)], (), 1.9),
        duo(MEET, of(DESK, SMUG), 0, "そちらは\nタイマーで計ります", [(0, "pi_beep", -8)], (), 1.9),
        duo(MEET, of(DESK, SMUG), 1, "間に合った\nときは？", [(0, "button_03", -8)], (), 1.5),
        duo(MEET, of(DESK, SMUG), 0, "コーヒーの無料券を\nあげます", [(0, "pinpoon_note", -8)], (), 2.0),
        duo(MEET, of(DESK, STUN), 1, "どっちにしても\n券をあげるのか", [(0, "boing_01", -8)], (), 2.0),
        duo(MEET, of(RIZZ, STUN), 0, "また来てもらう\n作戦です", [(0, "hero_pose", -12, 1.2)], (), 1.8),
        duo(MEET, of(DESK, SMUG), 1, "やるのは\nいつだ？", [(0, "cursor_move_02", -8)], (), 1.4),
        duo(MEET, of(DESK, SMUG), 0, "昼の[[11時から14時]]です", [(0, "price_display", -8)], (), 1.9),
        duo(MEET, of(DESK, PANIC), 1, "いちばん混む\n時間じゃないか！？", [(0, "hit_dogo_maou", -8)], {"shake"}, 1.9, "red"),
        duo(MEET, of(RIZZ, PANIC), 0, "混む時間に早いから\n意味があるんです", [(0, "sword_shakiin", -10)], (), 2.3),
        K(MEET, [(TA, RIZZ, 240)], None, "", [(0, "fanfare_pararappara", -8)], (), 3.2, pic=AD),
        duo(MEET, of(AWK, SMUG), 0, "ただ、店は\n大変になりますが", [(0, "button_42", -8)], (), 2.0),
        duo(MEET, of(AWK, GLAD), 1, "がんばれば\nできる！", [(0, "power_up", -8)], (), 1.6, "yellow"),
        card("※がんばるのは、\nお店です", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.7),
        fact(MEET, "12月20日に発表。\n1月4日から 昼の3時間だけ", [(0.0, "hyoshigi_01", -8)], 2.9),
    ]
    # ---- 2. 発表のあと（お客さんと友だち） ----
    music(RUSH, 40.0)
    b += [
        duo(HOME, hm(HAPPY, THINK), 0, "60秒で出ないと\nバーガーが無料だって", [(0, "card_place", -5)], {"flash"}, 2.2, place="お客さんの家", note=IMG),
        duo(HOME, hm(HAPPY, THINK), 1, "60秒なんて\n無理だろ", [(0, "button_13", -8)], (), 1.7),
        duo(HOME, hm(NORM, GLARE), 1, "店の人が\n大変そうだな", [(0, "kote", -8)], (), 1.8),
        duo(HOME, hm(HAPPY, GLARE), 0, "……時間のかかる物を\n頼めばいいのでは", [(0, "newtype_like", -8)], (), 2.4, "yellow"),
        duo(HOME, hm(HAPPY, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        pop((TO, YELL), "店をいじめるな！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "orange", 1.8),
        fact(PHONE, "ネットには「60秒マック攻略法」\nまで作られた", [(0.0, "page_turn_01", -6)], 3.0),
        fact(PHONE, "「店の人の仕事が\nきつくなる」という声も多かった", [(0.0, "pikon_boot", -8)], 3.0),
    ]
    # ---- 3. 当日の店（お客さんとお店、砂時計） ----
    music(WONDER, 60.0)
    b += [
        duo(DINER, md(NORM), 0, "ビッグマック\nください", [(0, "bell_ring", -4)], {"whip"}, 1.7, place="2013年1月4日・昼の店", note=IMG),
        duo(DINER, md(NORM), 1, "会計が終わったら\nスタートです", [(0, "switch_press", -8)], (), 2.0),
        trio(DINER, (KY, NORM), (SU, SAND), (MS, CALL), 1, "どうも、砂時計です。\n落ち始めました", [(0, "cursor_move_01", -8)], {"flash"}, 2.1),
        solo(BACK, (MS, COOK), "急げーー！！", [(0, "taiko_dodon_02", -6)], {"shake"}, 1.4, "red"),
        duo(DINER, md(NORM), 1, "お待たせ\nしました！", [(0, "shine_kiraan_maou", -10)], (), 1.5),
        trio(DINER, (KY, NORM), (SU, SAND), (MS, CALL), 1, "52秒。\nセーフです", [(0, "pinpoon_correct", -10)], (), 1.6),
        duo(DINER, md(NORM), 0, "……おしい", [(0, "puni", -6)], (), 1.2),
        duo(DINER, md(NORM), 1, "コーヒーの\n無料券です", [(0, "papa", -8)], (), 1.6),
        fact(DINER, "記者が見た店では\nほとんどが[[60秒以内]]", [(0.0, "chime_announce", -12, 1.8)], 2.8),
        fact(DINER, "バーガーの券が出たのは\n7人目のお客さんだった", [(0.0, "pi", -9)], 2.8),
        duo(DINER, md(NORM), 0, "7人目は\n何を頼んだの？", [(0, "button_13", -8)], (), 1.7),
        duo(DINER, md(NORM), 1, "持ち帰りを\n[[山ほど]]です", [(0, "armor_damage_hit", -10)], (), 1.7),
        trio(DINER, (KY, SUR), (SU, SAND), (MS, CALL), 1, "さすがに\n落ちきりました", [(0, "boing_03", -8)], (), 1.8),
        duo(BACK, ((MS, COOK), (MS, TIRED)), 1, "昼の3時間が\n毎日 戦いだ……", [(0, "rumble_gogogo", -12, 1.6)], {"whip"}, 2.1, place="店の裏", note=IMG),
        duo(BACK, ((MS, COOK), (MS, TIRED)), 0, "レジの人数を\nふやそう", [(0, "jump_low", -8)], (), 1.7),
        fact(BACK, "先に始めた店は\n店員をふやして間に合わせた", [(0.0, "taiko_kaka", -8)], 3.0),
        duo(DINER, md(HAPPY), 0, "ポテト、\n[[塩抜き]]で", [(0, "gugi", -8)], {"flash"}, 1.7, "yellow", place="別の日"),
        solo(DINER, (MS, CALL), "…………塩抜き？", [(0, "free_doubt_remix_a", -8)], {"zoom"}, 1.6),
        trio(BACK, (MS, COOK), (PT, FRY), (KY, HAPPY), 1, "どうも、ポテトです。\n塩なしは[[作り直し]]です", [(0, "spring_byoin", -8)], (), 2.5),
        duo(DINER, md(HAPPY), 0, "会計のあとで言うけど、\nバーガーは[[4等分]]に", [(0, "silly", -8)], (), 2.6),
        duo(DINER, md(HAPPY, COOK), 1, "それは先に\n言えーー！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.1, "red", emo="oko"),
        fact(DINER, "店員の話では、こういう\n変わった注文がふえたという", [(0.0, "bell_tower_goon", -10, 2.0)], 3.0),
        duo(DINER, md(NORM), 0, "この砂時計、\n席に持っていくね", [(0, "boing_02", -8)], (), 2.0),
        duo(DINER, md(NORM), 1, "持っていかないで\nください", [(0, "buzzer_wrong", -10)], (), 1.8),
        trio(DINER, (KY, GLARE), (SU, SAND), (MS, CALL), 0, "砂が落ちるの、\n早くない？", [(0, "kon", -4)], (), 1.8),
        trio(DINER, (KY, GLARE), (SU, SAND), (MS, CALL), 1, "うたがわないで\nください", [(0, "eat_taberu_01", -8)], (), 1.7),
        duo(BACK, ((MS, COOK), (MS, TIRED)), 0, "会計の前から\n作り始めよう", [(0, "xylophone_transition", -10)], {"whip"}, 2.0),
        duo(BACK, ((MS, COOK), (MS, TIRED)), 1, "注文が変わると\n[[2回]]作ることになるけど", [(0, "tom_high_maou", -8)], (), 2.5),
        duo(BACK, ((MS, COOK), (MS, TIRED)), 0, "…………", [(0, "vibraslap", -8)], (), 1.2),
        fact(BACK, "形の悪いバーガーが出て\n批判された、という記事もある", [(0.0, "gong_match_end", -10, 1.6)], 3.3),
        fact(DINER, "一方で、目立った混乱の\nなかった店もあった", [(0.0, "pafu", -6)], 2.8),
        duo(HOME, hm(HAPPY, THINK), 0, "今日もコーヒーの券を\nもらった", [(0, "peta", -6)], {"flash"}, 2.0, place="お客さんの家"),
        duo(HOME, hm(HAPPY, GLARE), 1, "バーガーの券は\nもらえたのか？", [(0, "question_mark_pop_confused_huh", -8)], (), 1.9),
        duo(HOME, hm(NORM, GLARE), 0, "店の人が\n速すぎる", [(0, "dash_super_fast", -10, 1.2)], (), 1.6),
        duo(HOME, hm(NORM, THINK), 1, "それ、ふつうに\nいい店じゃないか", [(0, "frying_pan_kaan", -8)], (), 2.1),
    ]
    # ---- 4. 結果（担当とマクドナルド、売上） ----
    music(MAIN, 30.0)
    b += [
        duo(OFFICE, of(DESK, SMUG), 0, "1月の成績が\n出ました", [(0, "quiz_den", -8)], {"flash"}, 1.8, place="2013年2月・本社", note=IMG),
        duo(OFFICE, of(DESK, GLAD), 1, "お客さんは\nふえたか？", [(0, "button_39", -8)], (), 1.6),
        solo(OFFICE, (TA, AWK), "……[[8.1%]]\nへりました", [(0, "gong_dora_jaan", -6, 1.5)], {"dark"}, 1.9),
        solo(OFFICE, (MC, STUN), "…………へった？", [(0, "crack", -8)], {"zoom"}, 1.5),
        trio(OFFICE, (TA, AWK), (UR, CALC), (MC, PANIC), 1, "どうも、売上です。\n前の年より[[17%]]へりました", [(0, "fall_hyuu", -8, 1.2)], {"flash"}, 2.6),
        pop((MC, PANIC), "へってるじゃねえか！！", [(0, "explosion_02", -5, 1.6)], "purple", 1.9),
        *sheet("05_mac60/memo_result", OFFICE, of(DESK, CRY), [(0, "card_flip", -6)],
               [(0, "お客さんも、使う\nお金もへりました"), (1, "無料券まで\n配ったのに……", (0, "deflate_hyororo", -16, 1.0))]),
        K(OFFICE, [], None, "", [(0, "doon_movie", -8, 1.8)], {"dark"}, 4.0, pic=BR),
        duo(OFFICE, of(AWK, CRY), 0, "2月も[[12.1%]]\nへりました", [(0, "bleep_short_02", -8)], (), 1.9),
        duo(OFFICE, of(AWK, CRY), 1, "60秒サービスは\nもう終わってるぞ！？", [(0, "punch", -8, 1.0)], {"shake"}, 2.1, "red"),
        duo(OFFICE, of(AWK, CRY), 0, "安い新商品を減らしたのも\nひびいたようです", [(0, "bleep_short_01", -10)], (), 2.7),
        card("※60秒サービスだけの\nせいとは言えません", [(0.0, "hyoshigi_02", -8)], 2.4),
        *sheet("05_mac60/memo_after", OFFICE, of(DESK, CRY), [(0, "card_place", -5)],
               [(0, "60秒サービスは\n1月末で終了"), (0, "半年の売上は\n[[6.3%]]減です", (0, "tear_drop", -6)), (1, "早さだけでは\nダメか……", (0, "kaan", -8))]),
        fact(OFFICE, "この年の夏、\n会社は社長を交代した", [(0.0, "boon", -8)], 2.8),
        duo(DINER, md(NORM, TIRED), 1, "やっと\n終わった……", [(0, "chiin_01", 0, 1.6)], {"flash"}, 1.8, place="2月の店"),
        emo((KY, HAPPY), "無料券、\nたまった！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.1),
        duo(DINER, md(HAPPY, TIRED), 1, "……それ、\n使うんですよね", [(0, "sit_cute_chokon", -6)], (), 1.9),
        duo(HOME, hm(HAPPY, THINK), 0, "コーヒーの券が\n20枚ある", [(0, "chirin", -8)], {"flash"}, 1.8, place="お客さんの家"),
        duo(HOME, hm(HAPPY, GLARE), 1, "毎日\n行ってたのか", [(0, "boon_small", -6)], (), 1.6),
        duo(HOME, hm(NORM, GLARE), 0, "バーガーの券は\n1枚もない", [(0, "fall_hyuu", -8, 1.2)], (), 1.8),
        duo(HOME, hm(NORM, THINK), 1, "お店の勝ちだな", [(0, "pinpoon_correct", -10)], (), 1.5, "yellow"),
    ]
    # ---- 5. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "taiko_don", -8)], 1.2, "yellow", {"big"}),
        K(None, [], None, "売上を戻すため、[[60秒]]で出すと約束した", [(0, "button_09", -8)], (), 3.3,
          recap=duo(MEET, of(RIZZ, SMUG), 0, "60秒で出せなかったら\nバーガーの[[無料券]]をあげます")),
        K(None, [], None, "間に合っても、[[コーヒーの券]]をあげた", [(0, "button_17", -8)], (), 3.2,
          recap=duo(MEET, of(DESK, STUN), 1, "どっちにしても\n券をあげるのか")),
        K(None, [], None, "店には、[[時間のかかる注文]]をする客も来た", [(0, "click_tap_select_button", -8)], (), 3.5,
          recap=duo(DINER, md(HAPPY), 0, "ポテト、\n[[塩抜き]]で")),
        K(None, [], None, "その月の売上は、前の年より[[17%]]へった", [(0, "button_26", -8)], (), 3.4,
          recap=trio(OFFICE, (TA, AWK), (UR, CALC), (MC, PANIC), 1, "どうも、売上です。\n前の年より[[17%]]へりました")),
        duo(MEET, of(RIZZ, CRY), 0, "次の案が\nあります", [(0, "thinking_time", -12, 1.4)], {"flash"}, 1.7, place="その後・会議室", note=IMG),
        duo(MEET, of(RIZZ, CRY), 0, "[[30秒]]で\nどうでしょう", [(0, "beben", -8)], (), 1.7, "yellow"),
        solo(MEET, (MC, STUN), "…………", [(0, "freeze_kochiin", -8)], {"zoom"}, 1.2),
        pop((MC, PANIC), "お前が厨房に\n立てーー！！", [(0, "explosion_dokaan", -6, 1.6)], "purple", 2.0),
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
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_05_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_05_mac60.mp4"), bgm)   # --audio＝音だけ直す
