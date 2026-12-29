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
12/27 ユーザー指定の直し（#4 と同じ）：「どうも、◯◯です」の役（砂時計・ポテト・売上）をなくす／広告の図と売上のグラフはやめて大きいメモに／同じ猫・同じBGMを続けない／連打は特徴のある音で
決まり：実在の人は猫で演じない（会社は団体として猫にする。社長の名前は出さない）。会話は想像。版権の音は使わない。会社のロゴや商品の写真は出さない。
確かめられなかったので入れていない話：配った無料券の数、成人の日のビッグマック無料の中身、メニュー表をなくした話。
"""
import os
import sys

import kaisetsu as N
import news_01_bitcoin as M
from kaisetsu import K, card
from dopa import renda
from news_01_bitcoin import C, HUH, IMG, bg, duo, fact, pop, solo
from news_02_hoover import emo, monies, pace, ph, shout
from PIL import Image
from news_04_kura import (ALOHA, AWK, CALL, COOK, COUNT, CRY, DESK, DOGS, EAT, EAT2, EXC, FLIP, GF, GLAD, GLARE, GRUMP, HAM, HUHC, IGN, KIT, LAUGH, LYING, MARM, MEOWK, MOP, NORM, OLD, PANIC,
                          PEEK, PUNCH, RAGE, RIZZ, SHOW, SMUG, STUN, SULK, SUR, TALK, THINK, WAVE, WIDE, YELL)

DINER, BACK, MEET, OFFICE, HOME = bg("", "bg28_ny_diner"), bg("", "bg18_backyard"), bg("", "bg78_agency_office"), bg("", "bg25_office_desk"), bg("", "bg02_room")
PHONE, PRESS = bg("", "bg90_phone_post"), bg("", "bg07_press")
MC, TA, KY, TO, MS = "マクドナルド", "担当", "お客さん", "友だち", "お店"
TIRED = "sleepy_sleepy_cat"   # お店：へとへと。ほかの猫は news_04_kura と同じ持ち役（役ごとに何匹も用意して、ほぼ1コマごとに変える・12/27 ユーザー指定）
N.SCALE.update({CALL: 1.05})
JPF = N.bubble(N.flag("jp", 340), "r")
PH5 = os.path.join(N.D.HERE, "backgrounds", "news", "05_mac60")   # 実写の写真（12/28 ユーザー提供の5枚。人が写っている所は切ってある）。README.md に中身と注意


def _card(name, w, edge=10):
    """写真に白いふちをつけた小物（なければ None）"""
    f = os.path.join(PH5, name)
    if not os.path.exists(f):
        return None
    im = Image.open(f).convert("RGBA")
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if not edge:
        return im
    fr = Image.new("RGBA", (im.width + 2 * edge, im.height + 2 * edge), (255, 255, 255, 255))
    fr.paste(im, (edge, edge))
    return fr


LOGO, KSIGN = _card("logo.png", 300, 0), os.path.join(PH5, "bg_sign.png")   # ロゴ／青空の看板（会社紹介の背景）
KSIGN2, KRED = os.path.join(PH5, "bg_sign_low.png"), os.path.join(PH5, "bg_red.png")   # 看板の板まで入る切り方／ロゴの赤の背景
WEBP, TICKETP, GLASSP, FRIESP = _card("web.jpg", 1150), _card("ticket.jpg", 300, 0), _card("glass_cut.png", 300, 0), _card("fries_cut.png", 420, 0)   # 告知の絵・無料券・砂時計（「Enjoy! 60 seconds」の本物・切り抜き）・ポテト（切り抜き）
GLASS, BURGER, POTATO = N.emoji("\u23f3", 300), N.emoji("\U0001F354", 240), N.emoji("\U0001F35F", 240)
BURGER, POTATO = _card("burger_cut.png", 320, 0) or BURGER, FRIESP or POTATO   # 12/28 飛ぶバーガーとポテトは、本物の写真の切り抜き（なければ絵文字）
NOPE, TICKET, CHART, QM, BULB = N.emoji("\U0001F6AB", 300), N.emoji("\U0001F39F", 260), N.emoji("\U0001F4C9", 300), N.emoji("\u2753", 220), N.emoji("\U0001F4A1", 260)
KAAN = renda("gong_kaan", 4, 0.15, 0.0, -9, cut=0.16) + [(0.6, "doon_heavy", -6)]   # 12/27 ユーザー指定：連打は特徴のある音で → ゴングの連打（カンカンカンカーン）＋ドーン。版権の音ではない


def burgers(n, x0, x1, y0, vy=-150, front=1):
    """ハンバーガーとポテトを n 個、飛ばす"""
    return [dict(img=BURGER if k % 3 else POTATO, x=x0 + (x1 - x0) * k / max(1, n - 1), y=y0 + (k % 3) * 150, w=210 + (k % 3) * 40, mo="fly", vy=vy, ph=k * 0.23, wob=12, amp=10, t0=0.06 * k,
                 front=k < front) for k in range(n)]


def pops(img, xs, ys, w, t0=0.0, front=False):
    """同じ小物を、少しずつずらしてポンポン出す"""
    return [dict(img=img, x=x, y=y, w=w, mo="pop", t0=t0 + 0.12 * k, amp=10, wob=8, ph=k * 0.27, front=front) for k, (x, y) in enumerate(zip(xs, ys))]


def rglass(x, y, w=250, front=True):
    """本物の砂時計（切り抜き）。なければ絵文字の砂時計"""
    return glass(x, y, w, front)


def glass(x, y, w=300, front=False):
    if GLASSP is not None:   # 12/28 ユーザー提供の写真：キャンペーンの砂時計の実物
        return dict(img=GLASSP, x=x, y=y, w=int(w * 0.62), mo="bob", amp=10, wob=6, front=front)
    return dict(img=GLASS, x=x, y=y, w=w, mo="bob", amp=10, wob=10, front=front)


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    # 12/28 ユーザー提供の4曲：暴れん坊（いさましい・急ぐ場面）／コミカルに追いかけっこ（店のドタバタ）／リコーダー脱力小人の行進（まぬけな作戦）／やる気のないダースベイダーのテーマ（へとへとの店の裏）
    ABARE, CHASE, RECO, VADER = "暴れん坊.mp3", "コミカルに追いかけっこ.mp3", "リコーダー脱力小人の行進.mp3", "～やる気のないダースベイダーのテーマ～ (320  kbps).mp3"
    KAMI, SAD, LOFI = "神の怒り.mp3", "手紙のさよなら.mp3", "2_23_AM.mp3"   # ショッキングな場面・悲しい場面・落ち着いた場面（12/27 ユーザー指定：BGMをこまめに切り替える）
    def of(t=PEEK, v=SMUG): return ((TA, t), (MC, v))            # 会社：担当（左）とマクドナルド（右）
    def hm(a=NORM, f=THINK): return ((KY, a), (TO, f))           # お客さん（左）と友だち（右）
    def md(a=NORM, m=CALL): return ((KY, a), (MS, m))            # 店：お客さん（左）とお店（右）
    def bk(a=COOK, c=TIRED): return ((MS, a), (MS, c))           # 店の裏：お店の2匹
    def big(name, bg_, says, se=(), dur=2.7): return N.bigmemo("05_mac60/" + name, bg_, (TA, MC), says, se, dur)

    # ---- つかみ（0秒目から見せ場。①どんな決まり ②店が急ぐ ③客のいじわる ④結果、の順） ----
    # 12/28 ユーザー指定「最初の30秒が勝負」：最初の35秒は、全部のコマで何かが動く（砂時計・飛ぶバーガー・数字のカウント・券・？マーク）。止まった絵に字だけ、のコマは作らない
    music(ABARE, 0.0, -1)
    b += [
        # 12/28 ユーザー指定「冒頭の画面、マックの話題だと分かるような背景か演出に」：
        # ①0秒目は、青空のマクドナルドの看板を画面いっぱい（黄色いMと McDonald's の板）＋題名 ②つぎに、ロゴの赤の背景に当時の告知の絵・ロゴ・無料券
        K(KSIGN2, [], None, "[[2013年1月]] マクドナルドの60秒サービス", [(0, "short_start_chirin", -6)], {"big", "zoom", "flash"}, 1.7, capy=940, place="2013年1月・日本",   # 12/28 ユーザー指定：いつの話かが分かるように
          sprites=[dict(img=BURGER if k % 2 else POTATO, x=-220 - 380 * k, y=250 + (k % 2) * 330, w=230, mo="fly", vx=1150, wob=10, amp=10, ph=k * 0.3, front=False) for k in range(5)]),
        K(KRED, [(KY, EXC, 180), (MS, WAVE, 1740)], 0, "60秒で出なかったら\nバーガーが[[無料]]！", [(0, "shine_kira_01", -8), (0.15, "pikon", -10)], {"flash"}, 2.7, pic=WEBP, photo=True, memo=True,
          sprites=[dict(img=TICKETP, x=x_, y=y_, w=250, mo="pop", t0=0.45 + 0.16 * k, amp=10, wob=10, ph=k * 0.3, ang=a_, front=True) for k, (x_, y_, a_) in enumerate(((190, 330, -12), (1740, 310, 10), (470, 800, -6)))]
          + ([dict(img=LOGO, x=960, y=96, w=150, mo="pop", t0=0.1, amp=4, front=True)] if LOGO is not None else []))
        if WEBP is not None else
        K(DINER, [(KY, EXC, 330)], 0, "60秒で出なかったら\nバーガーが無料！", [(0, "short_start_chirin", -6), (0.2, "shine_kira_01", -10)], {"zoom", "still"}, 2.6, "red", font="brush",
          sprites=[glass(1180, 560, 420)] + pops(TICKET, (1500, 1680, 1560), (430, 600, 800), 230, 0.25)),
    ]
    b += [
        K(BACK, [(MS, COOK, 420)], 0, "あと[[{n}秒]]！\n急げーー！！", [(0, "pc_warning", 2), (0.3, "run_away_pyupyupyun", -12)], {"slide", "shake"}, 2.3, "red", font="brush", count=("{:.0f}", 10, 3, 1.9),
          sprites=burgers(9, 150, 1770, 620) + [glass(1560, 520, 480, True)]),
    ]
    music(KAMI, 0.2, -3)
    b += [
        duo(DINER, md(EAT, CALL), 0, "ポテト、\n塩抜きで", [(0, "explosion_doon", -6)], {"lines", "big"}, 2.0, "red", font="dela", sprites=pops(FRIESP or POTATO, (960,), (740,), 360, 0.1) + pops(NOPE, (960,), (760,), 380, 0.45, True)),
        duo(DINER, md(EAT, COOK), 1, "は！？", [(0, "kon", -4)], {"shake"}, 1.0, "red"),
        K(BACK, [(MS, MOP, 330)], None, "塩抜きは[[作り直し]]。\n60秒には間に合わない", [(0.0, "doon_heavy", -8)], {"big", "dark"}, 2.7,
          sprites=[glass(1520, 640, 480)] + pops(FRIESP or POTATO, (1040, 1240), (720, 860), 260, 0.2) + pops(NOPE, (1520,), (640,), 430, 0.9, True)),
        K(MEET, [], None, "このキャンペーンの月、\n売上は [[{n}%]]減った", [(0.0, "shock_piano", -6, 1.6), (0.2, "fall_hyuu", -12, 1.2)], {"big", "dark"}, 2.9, "yellow", count=("{:.0f}", 0, 17, 1.4),
          sprites=pops(CHART, (330, 1590), (820, 820), 330, 0.15) + monies(6, 420, 1500, 1000, -260) + (pops(LOGO, (960,), (800,), 240, 0.05) if LOGO is not None else [])),
        # 12/28 ユーザー指定「演出変えて」：黒い画面に「？」をやめた。青空の看板を暗くして集中線、無料券が上から降ってくる、両わきに本物の砂時計、字は筆文字で大きく
        K(KSIGN if os.path.exists(KSIGN) else MEET, [], None, "なぜ、こんなキャンペーンを\n始めてしまったのか？", [(0.0, "don_hit", -8), (0.1, "whoosh_shu", -8)], {"big", "dark", "zoom", "rays", "flash"}, 2.8, "yellow", font="brush",
          sprites=([dict(img=TICKETP, x=130 + 150 * k, y=-260 - (k * 97) % 330, w=200 + (k % 3) * 30, mo="fly", vy=520 + (k % 3) * 90, wob=22, amp=0, ph=k * 0.19, ang=(k % 5) * 9 - 18, t0=0.11 * (k % 6), front=False) for k in range(12)]
                   if TICKETP is not None else pops(QM, (220, 520, 1400, 1700, 960), (230, 860, 880, 250, 160), 190, 0.12))
          + [glass(230, 850, 500, True), glass(1690, 850, 500, True)]),
    ]
    HOOK = len(b)
    # ---- 1. キャンペーンを決める（担当とマクドナルド） ----
    music(MAIN)
    b += [
        duo(KSIGN if os.path.exists(KSIGN) else MEET, of(PEEK, SMUG), 1, "日本でいちばん大きい\n[[ハンバーガーチェーン]]です", [(0, "pinpon_notice", -12, 1.4)], {"flash", "zoom"}, 2.7, place="2012年12月・マクドナルド", note=IMG,
            sprites=[dict(img=BURGER if k % 2 else POTATO, x=-200 - 330 * k, y=800 + (k % 3) * 50, w=190, mo="fly", vx=520, wob=10, amp=14, ph=k * 0.3, front=False) for k in range(6)]),   # 12/28 写真：青空の看板
        duo(MEET, of(TALK, SHOW), 1, "うちの今の様子を\n言ってみろ", [(0, "quiz_question_01", -10, 1.2)], {"whip"}, 2.1),
        *big("memo_mac", MEET, [(0, "バーガーでは\n日本で[[いちばん]]です", (DESK, SHOW)), (0, "でも売上が\n[[9年ぶり]]にへりました", (AWK, STUN), (0, "boing_fail", -8)),
                                (1, "お客さんを\n呼びもどしたい……", (SULK, CRY), (0, "tear_drop", -6))], [(0, "peta", -6)]),
    ]
    music(RECO, 0.0, -3)
    b += [
        duo(MEET, of(RIZZ, OLD), 0, "いい案が\nあります", [(0, "idea_newtype_01", -8)], {"flash"}, 1.5, sprites=pops(BULB, (760,), (430,), 280, 0.05)),
        duo(MEET, of(RIZZ, SMUG), 0, "うちの強みは\n[[早さ]]です", [(0, "run_away_pyuun", -12)], (), 1.8,
            sprites=[dict(img=BURGER, x=-200 - 420 * k, y=560 + (k % 2) * 120, w=230, mo="fly", vx=1500, amp=6, ph=k * 0.3, front=False) for k in range(4)]),
        ph("ticket", of(TALK, SMUG), 0, "60秒で出せなかったら\nこの[[無料券]]をあげます", [(0, "coin_chariin", -8)], 3.0, MEET, d=PH5)   # 12/28 写真：バーガーの無料券の実物
        or duo(MEET, of(TALK, SMUG), 0, "60秒で出せなかったら\nバーガーの[[無料券]]をあげます", [(0, "coin_chariin", -8)], (), 2.8, sprites=[glass(960, 600, 300)] + pops(TICKET, (760, 1160), (840, 840), 200, 0.5)),
        duo(MEET, of(PEEK, STUN), 1, "出せなかったら\n損するじゃないか", [(0, "question_hatena_maou", -8)], (), 2.0),
        duo(MEET, of(RIZZ, GRUMP), 0, "出せば\nいいんです", [(0, "button_22", -8)], (), 1.4),
        duo(MEET, of(PEEK, GLAD), 1, "……それも\nそうだな", [(0, "sparkle_kirakira_01", -10)], (), 1.6, "yellow"),
        duo(MEET, of(DESK, FLIP), 0, "時間は[[砂時計]]で\n計ります", [(0, "pikon", -8)], {"flash"}, 2.0, sprites=[glass(960, 640, 300)]),
        duo(MEET, of(DESK, SMUG), 1, "間に合った\nときは？", [(0, "button_03", -8)], (), 1.5),
        duo(MEET, of(COUNT, SMUG), 0, "コーヒーの無料券を\nあげます", [(0, "pinpoon_note", -8)], (), 2.0),
        duo(MEET, of(PEEK, STUN), 1, "どっちにしても\n券をあげるのか", [(0, "boing_01", -8)], (), 2.0),
        duo(MEET, of(RIZZ, SHOW), 0, "また来てもらう\n作戦です", [(0, "hero_pose", -12, 1.2)], (), 1.8),
        duo(MEET, of(TALK, SMUG), 0, "やるのは昼の\n[[11時から14時]]です", [(0, "price_display", -8)], (), 2.0),
        duo(MEET, of(WIDE, PANIC), 1, "いちばん混む\n時間じゃないか！？", [(0, "hit_dogo_maou", -8)], {"shake"}, 1.9, "red"),
        duo(MEET, of(RIZZ, GRUMP), 0, "混む時間に早いから\n意味があるんです", [(0, "sword_shakiin", -10)], (), 2.3),
    ]
    music(MAIN, 30.0)
    b += [
        *big("memo_rule", MEET, [(0, "1月4日から31日まで\n昼の3時間だけです", (DESK, SMUG)), (0, "ドライブスルーは\nタイマーで計ります", (TALK, FLIP), (0, "pi_beep", -8)),
                                 (1, "よし、これで\nお客さんがもどるぞ", (PEEK, GLAD), (0, "power_up", -8))], [(0, "card_flip", -6)]),
        duo(MEET, of(AWK, SMUG), 0, "ただ、店は\n大変になりますが", [(0, "button_42", -8)], (), 2.0),
        duo(MEET, of(SULK, SHOW), 1, "がんばれば\nできる！", [(0, "fanfare_pararappara", -10, 1.4)], (), 1.6, "yellow"),
        card("※がんばるのは、\nお店です", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.7),
        fact(PRESS, "2012年12月20日に発表", [(0.0, "hyoshigi_01", -8)], 2.4),
    ]
    # ---- 2. 発表のあと（お客さんと友だち） ----
    music(RUSH, 40.0)
    b += [
        duo(HOME, hm(EXC, THINK), 0, "60秒で出ないと\nバーガーが無料だって", [(0, "card_place", -5)], {"flash"}, 2.2, place="お客さんの家", note=IMG),
        duo(HOME, hm(NORM, LYING), 1, "60秒なんて\n無理だろ", [(0, "button_13", -8)], (), 1.7),
        duo(HOME, hm(NORM, ALOHA), 1, "店の人が\n大変そうだな", [(0, "kote", -8)], (), 1.8),
        duo(HOME, hm(GF, GLARE), 0, "……時間のかかる物を\n頼めばいいのでは", [(0, "newtype_like", -8)], (), 2.4, "yellow"),
        duo(HOME, hm(GF, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        pop((TO, YELL), "店をいじめるな！！", [(0, "scream_woman_shock_horror", -10, 1.6)], "orange", 1.8),
        fact(PHONE, "ネットには「60秒マック攻略法」\nまで作られた", [(0.0, "page_turn_01", -6)], 3.0),
        fact(PHONE, "「店の人の仕事が\nきつくなる」という声も多かった", [(0.0, "pikon_boot", -8)], 3.0),
    ]
    # ---- 3. 当日の店（お客さんとお店） ----
    music(CHASE, 0.0, -1)
    b += [
        duo(DINER, md(NORM, CALL), 0, "ビッグマック\nください", [(0, "bell_ring", -4)], {"whip"}, 1.7, place="2013年1月4日・昼の店", note=IMG),
        duo(DINER, md(NORM, WAVE), 1, "会計が終わったら\nスタートです", [(0, "switch_press", -8)], (), 2.0, sprites=[glass(960, 640, 280)]),
        solo(BACK, (MS, COOK), "急げーー！！", [(0, "taiko_dodon_02", -6)], {"shake"}, 1.4, "red"),
        duo(DINER, md(EAT2, MEOWK), 1, "お待たせ\nしました！", [(0, "shine_kiraan_maou", -10)], (), 1.5),
        duo(DINER, md(KIT, CALL), 1, "[[52秒]]。\nセーフです", [(0, "pinpoon_correct", -10)], (), 1.6, sprites=[glass(960, 640, 280)]),
        duo(DINER, md(NORM, CALL), 0, "……おしい", [(0, "puni", -6)], (), 1.2),
        duo(DINER, md(NORM, WAVE), 1, "コーヒーの\n無料券です", [(0, "papa", -8)], (), 1.6),
        fact(DINER, "記者が見た店では\nほとんどが[[60秒以内]]", [(0.0, "chime_announce", -12, 1.8)], 2.8),
        fact(DINER, "バーガーの券が出たのは\n7人目のお客さんだった", [(0.0, "pi", -9)], 2.8),
        duo(DINER, md(SUR, MEOWK), 0, "7人目は\n何を頼んだの？", [(0, "cursor_move_02", -8)], (), 1.7),
        duo(DINER, md(SUR, MARM), 1, "持ち帰りを\n[[山ほど]]です", [(0, "armor_damage_hit", -10)], (), 1.7),
    ]
    music(VADER, 1.0, -1)
    b += [
        duo(BACK, bk(COOK, TIRED), 1, "昼の3時間が\n毎日 戦いだ……", [(0, "rumble_gogogo", -12, 1.6)], {"whip"}, 2.1, place="店の裏", note=IMG),
        duo(BACK, bk(MOP, TIRED), 0, "レジの人数を\nふやそう", [(0, "jump_low", -8)], (), 1.7),
        fact(BACK, "先に始めた店は\n店員をふやして間に合わせた", [(0.0, "taiko_kaka", -8)], 3.0),
    ]
    music(KAMI, 0.2, -4)
    b += [
        duo(DINER, md(GF, CALL), 0, "ポテト、\n[[塩抜き]]で", [(0, "gugi", -8)], {"flash"}, 1.7, "yellow", place="別の日"),
        solo(DINER, (MS, MARM), "…………塩抜き？", KAAN, {"zoom", "shake"}, 2.0),
        duo(BACK, bk(COOK, MEOWK), 0, "塩なしは、いちから\n[[作り直し]]だ！", [(0, "tsukkomi_bashi", -6)], {"shake"}, 2.0, "red", sprites=burgers(5, 500, 1420, 700, -120, 0)),
        duo(DINER, md(EAT, WAVE), 0, "会計のあとで言うけど、\nバーガーは[[4等分]]に", [(0, "silly", -8)], (), 2.6),
        duo(DINER, md(EAT, COOK), 1, "それは先に\n言えーー！！", [(0, "explosion_chudoon", -4, 1.9)], {"shake"}, 2.1, "red", emo="oko"),
        fact(DINER, "店員の話では、こういう\n変わった注文がふえたという", [(0.0, "bell_tower_goon", -10, 2.0)], 3.0),
    ]
    music(WONDER, 75.0)
    b += [
        duo(DINER, md(NORM, CALL), 0, "この砂時計、\n席に持っていくね", [(0, "boing_02", -8)], (), 2.0, sprites=[glass(960, 640, 280)]),
        duo(DINER, md(NORM, MARM), 1, "持っていかないで\nください", [(0, "buzzer_wrong", -10)], (), 1.8),
        duo(DINER, md(KIT, MEOWK), 0, "砂が落ちるの、\n早くない？", [(0, "kon", -4)], (), 1.8, sprites=[glass(960, 640, 280)]),
        duo(DINER, md(SUR, CALL), 1, "うたがわないで\nください", [(0, "eat_taberu_01", -8)], (), 1.7),
    ]
    music(VADER, 15.0, -1)
    b += [
        duo(BACK, bk(MOP, COOK), 0, "会計の前から\n作り始めよう", [(0, "xylophone_transition", -10)], {"whip"}, 2.0),
        duo(BACK, bk(TIRED, COOK), 0, "注文が変わると\n[[2回]]作ることになるけど", [(0, "tom_high_maou", -8)], (), 2.5),
        duo(BACK, bk(TIRED, MARM), 1, "…………", [(0, "vibraslap", -8)], (), 1.2),
        ph("burgers", bk(TIRED, COOK), 0, "形の悪いバーガーが出て\n批判された、という記事もある", [(0.0, "gong_match_end", -10, 1.6)], 3.5, BACK, d=PH5, note="※写真はイメージです（当時の物ではありません）")   # 12/28 写真
        or fact(BACK, "形の悪いバーガーが出て\n批判された、という記事もある", [(0.0, "gong_match_end", -10, 1.6)], 3.3),
        fact(DINER, "一方で、目立った混乱の\nなかった店もあった", [(0.0, "pafu", -6)], 2.8),
    ]
    music(LOFI, 30.0)
    b += [
        duo(HOME, hm(EAT2, THINK), 0, "今日もコーヒーの券を\nもらった", [(0, "suupo", -6)], {"flash"}, 2.0, place="お客さんの家"),
        duo(HOME, hm(NORM, GLARE), 1, "バーガーの券は\nもらえたのか？", [(0, "question_mark_pop_confused_huh", -8)], (), 1.9),
        duo(HOME, hm(KIT, IGN), 0, "店の人が\n速すぎる", [(0, "dash_super_fast", -10, 1.2)], (), 1.6),
        duo(HOME, hm(NORM, LAUGH), 1, "それ、ふつうに\nいい店じゃないか", [(0, "frying_pan_kaan", -8)], (), 2.1),
    ]
    # ---- 4. 結果（担当とマクドナルド） ----
    music(MAIN, 30.0)
    b += [
        duo(OFFICE, of(DESK, SMUG), 0, "1月の成績が\n出ました", [(0, "quiz_den", -8)], {"flash"}, 1.8, place="2013年2月・本社", note=IMG),
        duo(OFFICE, of(PEEK, GLAD), 1, "お客さんは\nふえたか？", [(0, "button_39", -8)], (), 1.6),
        solo(OFFICE, (TA, WIDE), "……[[8.1%]]\nへりました", [(0, "gong_dora_jaan", -6, 1.5)], {"dark"}, 1.9),
    ]
    music(KAMI, 0.2, -4)
    b += [
        solo(OFFICE, (MC, STUN), "…………へった？", [(0, "crack", -8), (0.25, "glass_break_01", -6)], {"zoom"}, 1.6),
        duo(OFFICE, of(AWK, PANIC), 0, "売上は前の年より\n[[17%]]へりました", [(0, "fall_hyuu", -8, 1.2)], {"flash"}, 2.4),
        pop((MC, PANIC), "へってるじゃねえか！！", [(0, "explosion_02", -5, 1.6)], "purple", 1.9),
    ]
    music(SAD, 1.0, 2)
    b += [
        *big("memo_result", OFFICE, [(0, "お客さんも、使う\nお金もへりました", (DESK, CRY)), (1, "無料券まで\n配ったのに……", (AWK, DOGS), (0, "deflate_hyororo", -16, 1.0)),
                                     (0, "2月も[[12.1%]]\nへりました", (SULK, OLD), (0, "bleep_short_02", -8))], [(0, "whoosh_shu", -6)]),
        duo(OFFICE, of(WIDE, RAGE), 1, "60秒サービスは\nもう終わってるぞ！？", [(0, "punch", -8, 1.0)], {"shake"}, 2.1, "red"),
        duo(OFFICE, of(TALK, GRUMP), 0, "安い新商品を減らしたのも\nひびいたようです", [(0, "bleep_short_01", -10)], (), 2.7),
        card("※60秒サービスだけの\nせいとは言えません", [(0.0, "hyoshigi_02", -8)], 2.4),
        *big("memo_after", OFFICE, [(0, "60秒サービスは\n1月末で終了です", (DESK, CRY)), (0, "半年の売上は\n[[6.3%]]減です", (COUNT, DOGS), (0, "tear_drop", -6)), (1, "早さだけでは\nダメか……", (AWK, OLD), (0, "kaan", -8))],
             [(0, "page_turn_02", -6)]),
        fact(PRESS, "この年の夏、\n会社は社長を交代した", [(0.0, "boon", -8)], 2.8),
    ]
    music(RECO, 20.0, -3)
    b += [
        duo(DINER, md(NORM, TIRED), 1, "やっと\n終わった……", [(0, "chiin_01", 0, 1.6)], {"flash"}, 1.8, place="2月の店"),
        emo((KY, HAM), "無料券、\nたまった！", "ureshii", [(0, "bravo_applause", -12, 2.0)], 2.1),
        duo(DINER, md(GF, MOP), 1, "……それ、\n使うんですよね", [(0, "sit_cute_chokon", -6)], (), 1.9),
        duo(HOME, hm(EXC, THINK), 0, "コーヒーの券が\n20枚ある", [(0, "chirin", -8)], {"flash"}, 1.8, place="お客さんの家"),
        duo(HOME, hm(EXC, LYING), 1, "毎日\n行ってたのか", [(0, "boon_small", -6)], (), 1.6),
        duo(HOME, hm(KIT, ALOHA), 0, "バーガーの券は\n1枚もない", [(0, "cat_crying_sad", -10, 1.2)], (), 1.8),
        duo(HOME, hm(NORM, PUNCH), 1, "お店の勝ちだな", [(0, "jingle_bell_maou", -10, 1.2)], (), 1.5, "yellow"),
    ]
    # ---- 5. 総括 → オチ ----
    music(END, 0.78)
    b += [
        card("まとめ", [(0.0, "taiko_don", -8)], 1.2, "yellow", {"big"}),
        K(None, [], None, "売上を戻すため、[[60秒]]で出すと約束した", [(0, "button_09", -8)], (), 3.3,
          recap=duo(MEET, of(TALK, SMUG), 0, "60秒で出せなかったら\nバーガーの[[無料券]]をあげます")),
        K(None, [], None, "間に合っても、[[コーヒーの券]]をあげた", [(0, "button_17", -8)], (), 3.2,
          recap=duo(MEET, of(PEEK, STUN), 1, "どっちにしても\n券をあげるのか")),
        K(None, [], None, "店には、[[時間のかかる注文]]をする客も来た", [(0, "click_tap_select_button", -8)], (), 3.5,
          recap=duo(DINER, md(GF, CALL), 0, "ポテト、\n[[塩抜き]]で", col="yellow")),
        K(None, [], None, "その月の売上は、前の年より[[17%]]へった", [(0, "button_26", -8)], (), 3.4,
          recap=duo(OFFICE, of(AWK, PANIC), 0, "売上は前の年より\n[[17%]]へりました")),
        duo(MEET, of(RIZZ, CRY), 0, "次の案が\nあります", [(0, "thinking_time", -12, 1.4)], {"flash"}, 1.7, place="その後・会議室", note=IMG),
        duo(MEET, of(RIZZ, OLD), 0, "[[30秒]]で\nどうでしょう", [(0, "beben", -8)], (), 1.7, "yellow"),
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
