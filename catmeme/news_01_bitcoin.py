"""ニュース解説の猫ミーム #1：ビッサムのビットコイン62万枚 誤配布（12/24 ユーザー決定：候補1）。

python3 catmeme/news_01_bitcoin.py → out/news_01_bitcoin.mp4（--sheet で全コマの見本だけ）
事実（検索で確認・12/24）：
- 2026/2/6 午後7時ごろ、韓国の取引所ビッサムが「ランダムボックス」イベントの当選者249人（参加695人）に合計62万ウォン（1人2000〜5万ウォン）を配るはずが、
  単位を BTC と入れて62万BTC（約60〜62兆ウォン・AFP「6兆円分」）を配った。担当者1人で実行でき、二重の承認がなかった
- 20分ほどで気づき、午後7時35〜40分に取引と出金を止めた。その前に86人が1788BTCを売り、約30億ウォンが銀行口座へ
- ビッサムの中だけで約9770万→8111万ウォン（-17%）。5分ほどで戻る（会社の説明）
- 実際に持っているのは約4万2000〜4万2800BTC（会社のものは175BTC）。約14倍を配った。帳簿の中だけの「幽霊コイン」
- 当日中に61万8212BTC（99.7%）を回収。売られた分も約93%を回収。3月時点で7BTC相当が未返還。足りない分は会社が穴うめ
- 接続していた客に2万ウォン、安く売ってしまった客に110%の補償、7日間手数料ゼロ。2/11 国会で代表が謝罪、過去にも小さな誤配布が2回あったと認める
- 返さない4人を裁判に。8/26〜10/28 に3件で会社が勝訴（一番大きい判決は約1億9400万ウォン）。残り1件（約4億3000万ウォン）は2027/1/19 判決予定
円は 1ウォン＝約0.107円で計算した目安。実在の人物は猫で演じない（会社・監督当局・裁判所は団体として猫にする）。会話は想像。
"""
import glob
import os
import sys

import kaisetsu as N
from dopa import cat, renda
from kaisetsu import K, card
from PIL import Image, ImageDraw

import story_style as T

B = os.path.join(N.D.HERE, "backgrounds")


def bg(d, n):
    return next(p for p in glob.glob(os.path.join(B, "*", n + ".png")))


OFFICE, SERVER, HOME, PHONE = bg("04_leak", "bg25_office_desk"), bg("04_leak", "bg24_server_room"), bg("03_kodomo_nisa", "bg14_home_night"), bg("16_tenchim", "bg90_phone_post")
ROOM, MEET, PRESS, SNS = bg("01_todai", "bg02_room"), bg("16_tenchim", "bg78_agency_office"), bg("30_ohtani", "bg30_press_room"), bg("01_todai", "bg09_sns")
CITY, TRADE, BANK, COURT = bg("16_tenchim", "bg79_timeline"), bg("04_leak", "bg23_hacker_room"), bg("02_october", "bg20_counter"), bg("16_tenchim", "bg85_courtroom")
COURTOUT, POLICE, NIGHT, HALL = bg("16_tenchim", "bg84_courthouse"), bg("16_tenchim", "bg88_contract_papers"), bg("15_vambi", "bg76_roppongi_night"), bg("01_todai", "bg05_meeting")

L, C, Rr = 460, 960, 1460
BI, TA, SY, AT, TO, KY, KI, SA = "ビッサム", "担当", "システム", "当選者", "友だち", "お客さん", "監督当局", "裁判所"
WO, BC, GH = "ウォン", "ビットコイン", "幽霊コイン"   # 物を役にした猫（真ん中に小さく出す）

HUH = cat("huh_huh_cat", 0.0, -3, 0.0, 1.0)
PARIN = renda("game_persona5_cutin_dramatic_entrance", 5, 0.11, 0.0, -5, cut=0.16)
CONAN = renda("anime_conan_hirameki_idea_realize_truth", 3, 0.13, 0.0, -7, cut=0.25)


# ---------------- 図（全部こちらで描いたイメージ。実際の画面ではない） ----------------
def _panel(w, h, r=36, fill=(255, 255, 255, 255), line=(20, 30, 60, 255)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((3, 3, w - 4, h - 4), r, fill=fill, outline=line, width=8)
    return im


def _put(im, text, size, cx, cy, col=(20, 30, 60), stroke=0, sc=(255, 255, 255)):
    t = T.text_img(text, size, fill=col, stroke=stroke, stroke_col=sc)
    im.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))


def form(unit, hot):
    im = _panel(900, 520)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 891, 96), 30, fill=(20, 30, 60, 255))
    _put(im, "イベントの賞金を送る", 50, 450, 52, (255, 255, 255))
    _put(im, "人数", 46, 130, 160); _put(im, "249人", 60, 520, 160)
    _put(im, "合計", 46, 130, 260); _put(im, "620,000", 70, 520, 260)
    _put(im, "単位", 46, 130, 375)
    d.rounded_rectangle((300, 320, 740, 430), 18, fill=(255, 235, 235, 255) if hot else (235, 242, 255, 255), outline=(220, 30, 30, 255) if hot else (60, 100, 200, 255), width=8)
    _put(im, unit, 60, 520, 375, (210, 20, 20) if hot else (30, 70, 180))
    _put(im, "※イメージ図", 28, 800, 488, (120, 120, 120))
    return im


def phone(line1, line2, hot):
    im = _panel(560, 640, 60, fill=(30, 34, 52, 255), line=(240, 240, 245, 255))
    _put(im, "当たり！", 84, 280, 130, (255, 225, 0))
    _put(im, line1, 104 if len(line1) < 6 else 92, 280, 320, (255, 90, 90) if hot else (255, 255, 255))
    _put(im, line2, 48, 280, 440, (255, 255, 255))
    _put(im, "※イメージ図", 28, 280, 580, (170, 170, 170))
    return im


def chart():
    im = _panel(1160, 560)
    d = ImageDraw.Draw(im)
    p = [(80, 150), (180, 140), (290, 156), (400, 146), (500, 160), (560, 430), (610, 440), (690, 210), (780, 160), (900, 150), (1080, 156)]
    d.line(p, fill=(40, 90, 210, 255), width=12, joint="curve")
    d.line(p[4:7], fill=(220, 30, 30, 255), width=16, joint="curve")
    _put(im, "約9770万ウォン", 44, 250, 80)
    _put(im, "8111万ウォン", 56, 860, 430, (210, 20, 20))
    _put(im, "約17%下落", 66, 290, 340, (210, 20, 20))
    _put(im, "ビッサムの中での値段（イメージ図）", 30, 580, 520, (120, 120, 120))
    return im


def bars():
    im = _panel(1180, 540)
    d = ImageDraw.Draw(im)
    _put(im, "本当に持っていた枚数", 40, 260, 70); d.rectangle((60, 105, 60 + 72, 195), fill=(60, 120, 230, 255)); _put(im, "約4万2000枚", 60, 360, 150, (30, 70, 180))
    _put(im, "配った枚数", 40, 170, 275); d.rectangle((60, 310, 60 + 1060, 400), fill=(225, 40, 40, 255)); _put(im, "62万枚", 70, 590, 355, (255, 255, 255))
    _put(im, "約14倍！", 80, 590, 468, (210, 20, 20))
    return im


def meter():
    im = _panel(1120, 420)
    d = ImageDraw.Draw(im)
    _put(im, "その日のうちに取り返した分", 46, 560, 80)
    d.rounded_rectangle((60, 150, 1060, 250), 30, fill=(225, 225, 230, 255)); d.rounded_rectangle((60, 150, 1057, 250), 30, fill=(40, 170, 90, 255))
    _put(im, "61万8212枚", 60, 560, 200, (255, 255, 255))
    _put(im, "99.7%", 110, 560, 335, (30, 140, 70))
    return im


def order(lines):
    im = _panel(900, 100 + 110 * len(lines))
    for k, (a, c) in enumerate(lines):
        _put(im, a, 58, 450, 105 + 110 * k, c)
    return im


F1, F2 = (f.resize((1080, 624), Image.LANCZOS) for f in (form("ウォン", False), form("ビットコイン", True)))
P2 = phone("2,000枚", "ビットコイン", True)
CH, BR = chart(), bars().resize((1300, 595), Image.LANCZOS)
IMG = "※会話は想像です"
KROOM = bg("", "bg101_phone_chat")   # お客さんの部屋（夜・スマホ）

# 12/24 参考との比較で作り直し：役は7つだけ。2匹を左右に固定して会話で進める。役ごとに猫を固定（表情の差しかえは下の分だけ）
SMUG, PANIC, STUN, CRY, GLAD = "smug_squint_bicolor_cat", "confused_i_dont_know_cat", "realize_wet_cat_stare", "sad_banana_cat_cry", "dance_wop_cat"   # ビッサム
DESK, PEEK = "work_typing_cat", "peek_what_happen_cat"                                                          # 担当
NORM, SUR, RICH, WAIL = "stare_interviewer_cat", "surprise_big_pupils_cat", "money_counting_cream_cat", "despair_dramatic_kitten"   # 当選者
THINK, GLARE, YELL, HUHC = "think_chin_paw_orange_cat", "glare_disgusted_cat", "yell_orange_fat_cat", "huh_huh_cat"                 # 友だち
TABBY, WIDE = "sad_looking_away_tabby", "stare_tabby_wide_eyes_cat"                                             # お客さん
GRAY, MARMOT, SCREAM = "stare_aloha_gray_cat", "stare_standing_marmot", "scream_standing_marmot"                # 監督当局・裁判所


WON, BTC, SYS, GHOST = "stare_big_eyes_tabby_kitten", "money_counting_orange_cat", "work_dog_staring_computer", "dance_white_dog"   # 物の役（12/24 ユーザー指定：登場キャラを増やす）
KRF, JPF = (N.bubble(N.flag(c, 340), t) for c, t in (("kr", "r"), ("jp", "r")))   # 国旗の吹き出し

N.SCALE.update({PEEK: 1.28, GLAD: 1.15, MARMOT: 1.2, THINK: 1.08, TABBY: 1.1})   # 2匹の大きさをそろえる


def duo(bg_, lr, spk, text, se=(), fx=(), dur=None, col="white", **kw):
    """2匹を左右に固定した会話。lr＝((役, 素材), (役, 素材))、spk＝0（左）か 1（右）"""
    return K(bg_, [(lr[0][0], lr[0][1], L), (lr[1][0], lr[1][1], Rr)], spk, text, se, fx, dur, col, **kw)


def solo(bg_, who, text, se=(), fx=(), dur=None, col="white", **kw):
    """見せ場だけ：話す猫のアップ"""
    return K(bg_, [(who[0], who[1], C)], 0, text, se, set(fx) | {"up"}, dur, col, **kw)


def pop(who, text, se=(), color="purple", dur=None):
    """一番の見せ場：色の地＋水玉＋集中線、ドアップ、筆文字（参考の「80兆円って何買うの!?」の形）"""
    return K(OFFICE, [(who[0], who[1], C)], 0, text, se, {"pop"}, dur, pop=color)


def trio(bg_, l, m, r, spk, text, se=(), fx=(), dur=None, col="white", **kw):
    """3匹：真ん中は物を役にした猫（小さめ・少し奥）。参考の「日本人／ドローン／日本」の形"""
    return K(bg_, [(l[0], l[1], 340), (m[0], m[1], C, False, 0.7), (r[0], r[1], 1580)], spk, text, se, fx, dur, col, **kw)


PH = os.path.join(B, "news", "01_bitcoin")   # 実写の写真の置き場（ユーザー提供。ない写真のコマは出さない）


def photo(name, lr, spk, text, se=(), dur=3.0, bg_=None, **kw):
    """実写の写真を真ん中に大きく、猫は両はしに（参考の2枚目の形）。写真がなければ None（そのコマは入れない）"""
    f = next((q for q in glob.glob(os.path.join(PH, name + ".*"))), None)
    if not f:
        return None
    im = Image.open(f).convert("RGB")
    k = min(1150 / im.width, 650 / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    fr = Image.new("RGBA", (im.width + 20, im.height + 20), (255, 255, 255, 255))
    fr.paste(im, (10, 10))
    return K(bg_ or HOME, [(lr[0][0], lr[0][1], 200), (lr[1][0], lr[1][1], 1720)], spk, text, se, {"dark"}, dur, pic=fr, photo=True, **kw)


def sheet(name, bg_, lr, se, dur=4.8):
    """猫の形の手書きメモ（make_news_sheets.py で作った絵）を、画面のまん中に小さめに出す。猫は両はしに。なければ入れない（12/25 ユーザー指定：小道具）"""
    f = os.path.join(N.D.HERE, "parts", "news", name + ".png")
    if not os.path.exists(f):
        return None
    return K(bg_, [(lr[0][0], lr[0][1], 200), (lr[1][0], lr[1][1], 1720)], None, "", se, (), dur, pic=Image.open(f).convert("RGBA"), photo=True)


def PROFILE_BEATS(of):
    """会社紹介のメモ（くわしい1枚は parts/news/01_bitcoin/bithumb_profile.png に残してある。動画には出さない）。前後に担当とビッサムのひと言"""
    return [
        duo(OFFICE, of(PEEK, SMUG), 0, "どんな会社か、\nメモにしました", [(0, "page_turn_02", -6)], (), 2.2),
        sheet("01_bitcoin/memo_bithumb", OFFICE, of(PEEK, SMUG), [(0, "peta", -6)]),
        duo(OFFICE, of(PEEK, SMUG), 1, "な？ ちゃんとした\n会社だろ？", [(0, "hero_pose", -12, 1.2)], (), 2.0, "yellow"),
        duo(OFFICE, of(PEEK, SMUG), 0, "はい。今日の\n午後7時までは", [(0, "sit_cute_chokon", -8)], (), 2.0),
    ]


def fact(bg_, text, se, dur, col="white"):
    """数字を伝える場面。黒い画面ではなく、その場の背景を暗くして大きな字で出す"""
    return K(bg_, [], None, text, se, {"big", "dark"}, dur, col)


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"
    def of(t=PEEK, v=SMUG): return ((TA, t), (BI, v))          # 事務所：担当（左）とビッサム（右）
    def hm(a=NORM, f=THINK): return ((AT, a), (TO, f))         # 当選者の家：当選者（左）と友だち（右）
    def tr(a=RICH, k=TABBY): return ((AT, a), (KY, k))         # 取引の画面：当選者（左）とお客さん（右）
    def hl(v=CRY, g=GRAY): return ((BI, v), (KI, g))           # 監督当局：ビッサム（左）と監督当局（右）
    def pr(k=TABBY, v=CRY): return ((KY, k), (BI, v))          # 謝罪：お客さん（左）とビッサム（右）
    def ct(a=NORM, m=MARMOT): return ((AT, a), (SA, m))        # 裁判所：当選者（左）と裁判所（右）

    # ---- つかみ（0秒目から見せ場・役は3つ・黒い画面は1回） ----
    music(RUSH)
    b += [
        K(HOME, [(AT, SUR, 400)], 0, "くじの賞金\n200円のはずが…", [(0, "short_start_chirin", -6)], {"zoom", "still"}, 2.0, pic=P2),
        pop((AT, SUR), "210億円\n入ってる！？", PARIN, "purple", 1.6),
        duo(OFFICE, of(PEEK, PANIC), 1, "お前、何を\n配ったーー！？", [(0, "game_mgs_alert", -5)], {"whip", "shake"}, 1.6, "red"),
        duo(OFFICE, of(PEEK, PANIC), 0, "ウォンのつもりが\nビットコインでした", [(0, "chiin_01", -5)], (), 2.4),
        duo(OFFICE, of(PEEK, STUN), 1, "何人に！？", [(0, "kon", -4)], (), 1.0),
        duo(OFFICE, of(PEEK, STUN), 0, "……249人", [(0, "freeze_kochiin", -6)], (), 1.3),
        fact(OFFICE, "合計 約6兆円", [(0.0, "explosion_doon", -6)], 1.5, "yellow"),
        duo(OFFICE, of(PEEK, PANIC), 1, "うち、そんなに\n持ってないぞ！？", [(0, "hatena_mono_tilt", -6)], {"shake"}, 2.1),
        duo(OFFICE, of(PEEK, PANIC), 0, "はい、持ってません。\nでも配れました", [(0, "spo", -5)], (), 2.4, "red"),
        card("この6兆円、\nどうなったのか？", [(0.0, "don_hit", -8)], 2.1, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. 事件が起きるまで（説明は会話で。事件まで30秒台） ----
    music(MAIN)
    b += [
        duo(OFFICE, of(DESK), 1, "韓国2位の\n[[暗号資産]]取引所です", [(0, "store_famima_entry_chime_arrive_welcome", -10)], {"flash"}, 2.4, place="2026年2月6日・韓国 ビッサム", note=IMG, pic=KRF, bubble=True),
        photo("bithumb", of(PEEK, SMUG), 1, "これが\n[[ビッサム]]だ", [(0, "pinpon_notice", -8)], 2.4, OFFICE),
        *PROFILE_BEATS(of),
        duo(OFFICE, of(PEEK, GLAD), 1, "今日はくじ引き！\n賞金は なんと約200円！", [(0, "pafu", -6)], (), 2.7, "yellow"),
        duo(OFFICE, of(PEEK, SMUG), 0, "……ジュース\n1本分ですね", [(0, "deflate_hyororo", -16, 1.0)], (), 1.6),
        duo(OFFICE, of(PEEK, GLAD), 1, "当選は249人、\n合計[[62万ウォン]]！", [(0, "coin_chariin", -8)], (), 2.4),
        duo(OFFICE, of(PEEK, SMUG), 1, "じゃ、あとは任せた。\nおれは帰る", [(0, "whoosh_shu", -8)], (), 2.1),
        duo(OFFICE, of(PEEK, SMUG), 0, "1人で送って\nいいんですか？", [(0, "question_hatena_maou", -8)], (), 1.7),
        duo(OFFICE, of(PEEK, SMUG), 1, "いつもそうだろ？\n信じてるぞ", [(0, "button_22", -8)], (), 1.5),
        K(OFFICE, [(TA, DESK, 260)], None, "", [(0, "switch_press", -5)], (), 2.0, pic=F1, place="午後7時ごろ"),
        K(OFFICE, [(TA, DESK, C)], 0, "カタカタカタ……", renda("cursor_move_02", 5, 0.1, 0, -8, cut=0.1), {"zoom"}, 1.3),
        K(OFFICE, [(TA, DESK, 260)], None, "", [(0, "buzzer_wrong", -6)], {"shake", "zoom"}, 2.8, pic=F2),
        trio(OFFICE, (TA, DESK), (WO, WON), (BC, BTC), 1, "えっ、今日の主役\nぼくじゃないの？", [(0, "question_hatena_maou", -8)], {"flash"}, 1.7),
        trio(OFFICE, (TA, DESK), (WO, WON), (BC, BTC), 2, "どうも、代わりに来た\n1枚 約[[1000万円]]です", [(0, "coin_chariin", -6)], (), 2.6),
        trio(OFFICE, (TA, DESK), (WO, WON), (BC, BTC), 0, "はい、送信っと！", [(0, "game_ff_cursor", -5)], (), 1.5),
        card("※本人は完ぺきの\nつもりです", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.6),
    ]
    # ---- 2. 当選者（当選者と友だちの2匹） ----
    music(RUSH, 40.0)
    b += [
        duo(HOME, hm(), 0, "どうせ200円だろ。\nあけてみよ", [(0, "peta", -5)], {"flash"}, 1.7, place="当選者の家"),
        K(HOME, [(AT, SUR, 400)], None, "", [(0, "fanfare_pararappara", -6)], {"flash"}, 2.0, pic=P2),
        duo(HOME, hm(SUR), 0, "…………", [(0, "tereterere", -10)], (), 1.3),
        duo(HOME, hm(SUR), 1, "どうした、\n200円も外れたか？", [(0, "boing_01", -8)], (), 1.1),
        duo(HOME, hm(SUR), 0, "200円のくじが\n当たったんだけど", [(0, "chirin", -8)], (), 2.0),
        duo(HOME, hm(SUR), 0, "210億円\n入ってる", [(0, "shock_piano", -8, 1.5)], {"zoom"}, 1.7, "yellow"),
        duo(HOME, hm(SUR, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        pop((TO, YELL), "はああああ！？", [(0, "scream_woman_shock_horror", -10, 1.6)], "orange", 1.6),
        duo(HOME, hm(RICH, GLARE), 0, "会社やめます。\n今すぐ", [(0, "game_coin_get_money_gain_happy", -6)], (), 1.5, "yellow"),
        duo(HOME, hm(RICH, GLARE), 0, "家かう！ 島かう！\n会社ごとかう！", [(0, "power_up", -8)], (), 2.0, "yellow"),
        duo(HOME, hm(RICH, GLARE), 1, "落ち着け。200円のくじで\n人生は変わらん", [(0, "frying_pan_kaan", -8)], (), 2.2),
        duo(HOME, hm(NORM, THINK), 0, "そもそも2000枚って\nどのくらい？", [(0, "question_mark_pop_confused_huh", -8)], (), 2.1),
        duo(HOME, hm(NORM, THINK), 1, "日本円だと1枚\n約[[1000万円]]だぞ", [(0, "pinpoon_note", -8)], (), 2.3, pic=JPF, bubble=True),
        duo(HOME, hm(SUR, THINK), 0, "ビットコインって\nそんなに高いの！？", [(0, "question_hatena_maou", -10)], (), 1.9),
        duo(HOME, hm(SUR, THINK), 1, "10年で約200倍だ。\nこれを見ろ", [(0, "page_turn_02", -6)], (), 2.0),
        sheet("01_bitcoin/memo_btc", HOME, hm(SUR, THINK), [(0, "card_place", -5)], 5.2),
        duo(HOME, hm(SUR, THINK), 1, "しかも249人に\n合計62万枚", [(0, "taiko_don", -6)], (), 2.1),
        duo(HOME, hm(SUR, THINK), 1, "世界中のビットコインの\n[[約3%]]だ", [(0, "chan_light_high", -10)], {"zoom"}, 2.3),
        duo(HOME, hm(SUR, THINK), 0, "くじの景品の\n規模じゃない！", [(0, "anime_shinchan_taraan", -8)], {"shake"}, 1.5),
        duo(HOME, hm(RICH, THINK), 0, "……消される前に\n売っとくか", [(0, "sparkle_kirakira_01", -10)], (), 2.0, "yellow"),
        duo(HOME, hm(RICH, YELL), 1, "それ、あとで絶対\nもめるやつ！！", [(0, "tsukkomi_bashi", -5)], {"shake"}, 1.5, "red"),
    ]
    # ---- 3. 売る・暴落（当選者とお客さんの2匹） ----
    b += [
        duo(KROOM, tr(), 0, "売る！ 売る！ 売る！", renda("pi", 5, 0.16, 0, -9, cut=0.3), {"flash", "shake"}, 1.6, "yellow", place="そのころ・ビッサムの取引画面"),
        fact(KROOM, "当選者のうち86人が\n1788枚を売った", [(0.0, "taiko_dodon_01", -6)], 2.6),
        duo(KROOM, tr(RICH, TABBY), 1, "え、なんで急に\n下がってるの……？", [(0, "gugi", -8)], (), 2.1),
        K(KROOM, [], None, "", [(0, "fall_hyuu", -6)], {"dark"}, 4.0, pic=CH),
        duo(KROOM, tr(RICH, WIDE), 1, "17%も落ちた！\n暴落だーーー！", [(0, "siren_police", -14, 1.8)], {"shake"}, 2.0, "red"),
        duo(KROOM, tr(RICH, WIDE), 1, "逃げろ！\nぼくも売る！", [(0, "run_away_pyuun", -10)], (), 1.5),
        duo(KROOM, tr(RICH, TABBY), 1, "いちばん安い所で\n売っちゃった……", [(0, "cat_crying_sad", -8, 1.8)], (), 1.9),
        fact(KROOM, "あわてて売った人の損は\n合計 約1億円", [(0.0, "cymbal_light_maou", -8)], 2.6),
        fact(KROOM, "お金を借りて買っていた人は\n約30件が強制的に売られた", [(0.0, "taiko_kaka", -8)], 2.9),
        duo(KROOM, tr(NORM, TABBY), 0, "ほかの取引所は\n下がってないよ？", [(0, "pa", -8)], (), 2.0),
        duo(KROOM, tr(NORM, WIDE), 1, "ここだけかい！！", [(0, "tv_dokkiri_tettere", -8)], {"shake"}, 1.5, "red"),
        duo(KROOM, tr(RICH, WIDE), 1, "というか原因\nお前だろ！！", [(0, "anime_shinchan_genkotsu", -6)], {"shake"}, 1.8, "red"),
    ]
    # ---- 4. 気づく（担当とビッサム。幽霊コインもここで会話にする） ----
    music(WONDER, 60.0)
    b += [
        photo("bithumb_logo", of(PEEK, SMUG), None, "会社が気づいたのは\n約[[20分後]]", [(0.0, "cuckoo_pappo", -10, 1.4)], 2.4, OFFICE) or card("会社が気づいたのは\n約20分後", [(0.0, "cuckoo_pappo", -10, 1.4)], 1.7),
        duo(OFFICE, of(PEEK, SMUG), 0, "あの……\nさっきのくじですが", [(0, "idea_newtype_01", -8)], {"flash"}, 1.9, place="午後7時20分ごろ"),
        duo(OFFICE, of(PEEK, SMUG), 1, "62万ウォン、約6万円。\n飲み会1回分だな", [(0, "button_42", -8)], (), 2.0),
        solo(OFFICE, (TA, PEEK), "……枚", [(0, "game_undertale_encounter", -6)], {"dark"}, 1.4),
        solo(OFFICE, (BI, STUN), "…………枚？", CONAN, {"zoom"}, 1.6),
        pop((BI, PANIC), "6兆円じゃねえか！！", [(0, "anime_broly_dedeen", -7, 1.9, 2.0)], "purple", 2.0),
        duo(OFFICE, of(PEEK, PANIC), 1, "うちにあるのは\n約[[4万2000枚]]だぞ！？", [(0, "game_aceattorney_ping", -6)], (), 2.2),
        K(OFFICE, [], None, "", [(0, "doon_heavy", -6)], {"dark"}, 4.0, pic=BR),
        duo(OFFICE, of(PEEK, PANIC), 0, "持ってる分の14倍、\n気前よくいきました", [(0, "bleep_short_02", -8)], (), 1.8),
        duo(OFFICE, of(PEEK, PANIC), 1, "ない物を配るな！\n手品師か！", [(0, "game_aceattorney_desk_slam", -4)], {"shake"}, 2.1, "red"),
        duo(OFFICE, of(PEEK, STUN), 0, "帳簿の数字を\n増やしただけなので", [(0, "button_13", -8)], (), 2.1),
        trio(OFFICE, (TA, PEEK), (SY, SYS), (BI, PANIC), 2, "システム！\nなぜ止めなかった！？", [(0, "button_03", -8)], {"flash"}, 2.0),
        trio(OFFICE, (TA, PEEK), (SY, SYS), (BI, PANIC), 1, "在庫は[[見てません]]。\n聞かれてないので", [(0, "bleep_short_01", -10)], (), 2.3),
        duo(OFFICE, of(PEEK, STUN), 1, "じゃあ本物の\nコインは？", [(0, "spring_byoin", -8)], (), 1.6),
        duo(OFFICE, of(PEEK, STUN), 0, "[[1枚も]]動いてません。\nぐっすりです", [(0, "eat_taberu_01", -8)], (), 1.6),
        fact(OFFICE, "画面の中だけのお金\n「幽霊コイン」", [(0.0, "bell_tower_goon", -10, 2.0)], 2.4, "yellow"),
        trio(OFFICE, (TA, PEEK), (GH, GHOST), (BI, PANIC), 1, "どうも、\n幽霊コインです", [(0, "fall_hyuu", -10, 1.2)], (), 1.8),
        trio(OFFICE, (TA, PEEK), (GH, GHOST), (BI, PANIC), 1, "存在しませんが\n[[売り買いできます]]", [(0, "pikon", -8)], (), 2.3),
        trio(OFFICE, (TA, PEEK), (GH, GHOST), (BI, PANIC), 2, "できるなーー！！", [(0, "tsukkomi_bashi", -5)], {"shake"}, 1.5, "red"),
        duo(OFFICE, of(PEEK, PANIC), 1, "止めろ！\n全部止めろ！！", [(0, "game_smash_challenger", -8, 1.4)], {"shake"}, 1.6, "red"),
        fact(OFFICE, "午後7時35分〜40分\n取引と出金を停止", [(0.0, "gong_match_end", -10, 1.6)], 2.3),
        duo(OFFICE, of(PEEK, PANIC), 0, "ここまでを\nメモにまとめました", [(0, "page_turn_01", -6)], (), 2.0),
        sheet("01_bitcoin/memo_night", OFFICE, of(PEEK, PANIC), [(0, "card_flip", -6)]),
        duo(OFFICE, of(PEEK, PANIC), 1, "まとめてる\n場合か！！", [(0, "tsukkomi_bishi", -6)], {"shake"}, 1.5, "red"),
        duo(KROOM, tr(RICH, TABBY), 1, "あ、値段が\n元にもどった", [(0, "pikoon_retro", -8)], {"whip"}, 1.8, place="暴落から約5分"),
        duo(KROOM, tr(RICH, WIDE), 1, "5分前に売った\nぼくの立場は！？", [(0, "glass_break_01", -10)], {"shake"}, 1.9, "red"),
        duo(HOME, hm(RICH, GLARE), 0, "あれ？\n画面が動かない", [(0, "pc_warning", -10)], {"whip"}, 1.8),
        pop((AT, SUR), "ぼくの210億円が\n消えたーーー！", [(0, "game_rockman_death_tiun_fail_game_over", -8)], "blue", 2.0),
        duo(HOME, hm(SUR, GLARE), 1, "30分ちょっとの\n大富豪だったな", [(0, "game_dq_miss", -6)], (), 1.8),
        duo(HOME, hm(RICH, GLARE), 0, "でも大丈夫。\n売った分はおろした", [(0, "run_away_pyupyu", -10)], (), 2.1, "yellow"),
        duo(HOME, hm(RICH, HUHC), 1, "はぁ？", [HUH], (), 1.1),
    ]
    # ---- 5. 取り返す（担当とビッサム。数字は会話で） ----
    b += [
        duo(OFFICE, of(PEEK, CRY), 1, "みなさーん！\n返してくださーい！！", [(0, "bell_ring", -10, 1.4)], {"flash"}, 1.6, place="その夜"),
        duo(OFFICE, of(PEEK, CRY), 0, "[[61万8212枚]]、\n取り返しました！", [(0, "game_dq_level_up", -8)], (), 2.2),
        duo(OFFICE, of(PEEK, GLAD), 0, "99.7%です！", [(0, "pinpoon_correct", -8)], (), 1.4, "yellow"),
        duo(OFFICE, of(PEEK, GLAD), 1, "ほぼ全部！ 実質、\n何もなかった！", [(0, "cheer_applause", -14, 1.6)], (), 1.6, "yellow"),
        duo(OFFICE, of(PEEK, GLAD), 0, "ありました。1788枚は\nもう売られてます", [(0, "kote", -6)], (), 2.0),
        duo(OFFICE, of(PEEK, STUN), 0, "売られた分も93%は\n取り返しましたが……", [(0, "tom_high_maou", -8)], (), 2.2),
        duo(OFFICE, of(PEEK, STUN), 0, "125枚、[[約14億円分]]が\nまだ戻ってません", [(0, "crack", -8)], (), 2.4),
        duo(OFFICE, of(PEEK, STUN), 0, "[[約3億円分]]は\n銀行におろされました", [(0, "snare_maou", -8)], (), 2.2),
        duo(OFFICE, of(PEEK, STUN), 1, "足りない分は！？", [(0, "jan", -8)], (), 1.4),
        duo(OFFICE, of(PEEK, CRY), 0, "会社のお金で\nうめるしか……", [(0, "game_aceattorney_evidence_added", -8)], (), 1.9),
        duo(OFFICE, of(PEEK, CRY), 1, "賞金は6万円の\nはずがぁぁ", [(0, "tear_drop", -6)], (), 1.6),
        fact(HALL, "そもそも、なぜ\n「ない物」を配れた？", [(0.0, "shakiin_01", -6)], 2.2, "yellow"),   # 話が一段落する所に次の問い
    ]
    # ---- 6. 怒られる（ビッサムと監督当局）→ 謝罪（お客さんとビッサム） ----
    music(MAIN, 20.0)   # 60秒目からだと、この章の途中で曲の終わり（無音）に当たる
    b += [
        duo(HALL, hl(), 1, "ちょっと\nそこ座りなさい", [(0, "rumble_gogogo", -10, 1.6)], {"flash"}, 1.8, place="韓国の監督当局"),
        duo(HALL, hl(), 1, "賞金を送るとき\nだれが確認するの？", [(0, "quiz_den", -8)], (), 2.1),
        duo(HALL, hl(), 0, "担当[[1人]]で\n送れちゃって……", [(0, "tv_professional_poon", -10, 1.2, 0.6)], (), 1.9),
        duo(HALL, hl(), 1, "上司の確認は？", [(0, "kaan", -8)], (), 1.3),
        duo(HALL, hl(), 0, "いりませんでした。\n信じてたので", [(0, "puni", -6)], (), 1.5),
        duo(HALL, hl(), 1, "帳簿と本物の数は\nいつ照らし合わせるの？", [(0, "page_turn_01", -6)], (), 2.4),
        duo(HALL, hl(), 0, "[[1日1回]]です", [(0, "button_26", -8)], (), 1.4),
        duo(HALL, hl(CRY, HUHC), 1, "はぁ？", [HUH], (), 1.1),
        duo(HALL, hl(), 1, "まさか、前にも\nやってないよね？", [(0, "suupo", -8)], (), 2.0),
        solo(HALL, (BI, STUN), "……小さいのを\n2回ほど", [(0, "vibraslap", -8)], {"dark"}, 1.9),
        pop((KI, GRAY), "3回目かい！！！", [(0, "game_smash_homerun_bat", -6)], "red", 1.7),
        duo(HALL, hl(), 1, "これからは銀行なみに\n厳しく見るからね", [(0, "boon_small", -6)], (), 2.3),
        duo(HALL, hl(), 0, "はい……", [(0, "boing_fail", -8)], (), 1.1),
        photo("assembly", pr(), None, "2月11日\n会社は[[国会]]で謝罪", [(0.0, "hyoshigi_01", -8)], 2.8, PRESS) or fact(PRESS, "2月11日\n会社は国会で謝罪", [(0.0, "hyoshigi_01", -8)], 2.1),
        duo(PRESS, pr(), 1, "本当に\nすみませんでした！", renda("card_flip", 4, 0.12, 0, -8), {"flash"}, 1.9),
        duo(PRESS, pr(), 0, "安く売っちゃった\nぼくの損は？", [(0, "boing_02", -8)], (), 2.0),
        duo(PRESS, pr(), 1, "[[110%]]で\nお返しします！", [(0, "papa", -8)], (), 1.8),
        duo(PRESS, pr(WIDE), 0, "え、増えるの？", [(0, "pikon", -8)], (), 1.3),
        duo(PRESS, pr(WIDE), 1, "その時いたお客さん\n全員に [[約2000円]]も", [(0, "card_place", -5)], (), 2.3),
        duo(PRESS, pr(TABBY), 0, "……くじの賞金より\n高いじゃん", [(0, "boing_03", -8)], (), 2.0, "yellow"),
        duo(PRESS, pr(TABBY), 1, "手数料も7日間\nタダにします……", [(0, "silly", -8)], (), 2.0),
    ]
    # ---- 7. 裁判（当選者と裁判所） ----
    b += [
        card("でも、最後まで\n返さない人もいた", [(0.0, "sword_draw", -8)], 2.0),
        photo("court", of(PEEK, SMUG), None, "争いは\n[[裁判所]]へ", [(0, "taiko_don", -6)], 2.6, COURTOUT),
        duo(COURTOUT, of(PEEK, SMUG), 1, "4人を\n裁判にかけます", [(0, "gong_kaan", -10)], {"flash"}, 1.8, place="ソウルの裁判所"),
        duo(COURT, ct(RICH), 0, "くれたんだから\nもうぼくのだろ？", [(0, "eat_paku", -6)], {"whip"}, 2.0),
        duo(COURT, ct(RICH), 1, "200円のくじで\n2000枚だよ？", [(0, "button_39", -8)], (), 2.0),
        duo(COURT, ct(RICH), 0, "日ごろの\n行いがいいから", [(0, "shine_kira_01", -10)], (), 1.8),
        pop((SA, SCREAM), "返しなさい！", [cat(SCREAM, 0.0, -6, 0.0, 1.2), (0, "game_aceattorney_desk_slam_02", -6)], "red", 1.6),
        fact(COURT, "2026年8月の判決\n約2000万円の返還命令", [(0.0, "doon_movie", -8, 1.8)], 2.5),
        solo(COURT, (AT, WAIL), "うわあああああ！", [cat(WAIL, 0.0, -5, 0.0, 1.8)], {"shake"}, 1.8, "red"),
        duo(COURTOUT, of(PEEK, GLAD), 1, "ここまで3連勝！\nくじより当たる！", [(0, "explosion_baan", -12)], (), 1.6, "yellow"),
        duo(COURTOUT, of(PEEK, SMUG), 0, "まだ戻らない7枚は\n差し押さえを申し立てました", [(0, "jump_low", -8)], (), 2.6),
        duo(COURTOUT, of(PEEK, GLAD), 0, "最後の1件は\n2027年1月19日に判決です", [(0, "chime_announce", -12, 1.8)], (), 2.6),
    ]
    # ---- 8. しめ（事実のオチ：会社自身のビットコインは175枚） ----
    music(END, 0.78)   # 曲の出だしの無音を飛ばす
    b += [
        card("まとめ", [(0.0, "hyoshigi_01", -8)], 1.2, "yellow", {"big"}),
        # 総括（12/24 ユーザー指定）：前の場面を小さく見せて、下にまとめの一文。中の猫はしゃべり続ける
        K(None, [], None, "ビッサムが[[62万ビットコイン]]を誤って配った", [(0, "button_42", -8)], (), 3.6,
          recap=trio(OFFICE, (TA, DESK), (WO, WON), (BC, BTC), 0, "[[ウォン]]のつもりで\n[[ビットコイン]]を送信")),
        K(None, [], None, "[[99.7%]]はその日に回収。残りは会社が穴うめ", [(0, "button_13", -8)], (), 3.6,
          recap=duo(OFFICE, of(PEEK, CRY), 0, "125枚、[[約14億円分]]は\n戻りませんでした")),
        K(None, [], None, "原因は、[[担当1人]]で送れるしくみだった", [(0, "button_26", -8)], (), 3.4,
          recap=duo(HALL, hl(), 1, "これからは[[銀行なみ]]に\n厳しく見るからね")),
        K(None, [], None, "返さない人との裁判は[[2027年1月]]まで続く", [(0, "button_09", -8)], (), 3.4,
          recap=duo(COURT, ct(RICH), 1, "最後の判決は\n[[1月19日]]です")),
        duo(OFFICE, of(PEEK, SMUG), 1, "これからは必ず\n[[2人]]で確認だ", [(0, "thinking_time", -12, 1.4)], {"flash"}, 2.0, place="その後"),
        duo(OFFICE, of(PEEK, SMUG), 0, "はい！", [(0, "button_17", -8)], (), 1.0),
        duo(OFFICE, of(PEEK, SMUG), 0, "ところで、会社自身の\nビットコインは何枚ですか？", [(0, "kote", -8)], (), 2.6),
        duo(OFFICE, of(PEEK, SMUG), 1, "175枚だ", [(0, "beben", -8)], (), 1.4, "yellow"),
        pop((TA, PEEK), "62万枚\n配ったのに！？", [(0, "game_smash_finish", -8, 1.5)], "purple", 1.8),
        duo(OFFICE, of(PEEK, PANIC), 1, "お前が言うなーー！！", [(0, "tsukkomi_bishi", -4)], {"shake"}, 1.7, "red"),
        K(SUB, [], None, "", [(0, "tv_atsumori", -14, 1.0)], (), 4.0),
    ]
    for x in b[HOOK + 7:]:   # 参考は1カット2.3〜3.3秒：会話は少しゆっくり読ませる（つかみ・図・声の場面はそのまま）
        if x["text"] and not any(e[1].startswith("cat:") for e in x["se"]):
            n = len(x["text"].replace("\n", "").replace("[[", "").replace("]]", ""))
            x["dur"] = max(x["dur"] * 1.15, 1.0 + 0.105 * n if n > 4 else 0)
    b = [x for x in b if x is not None]   # 写真がないコマは入れない
    return b, bgm


SUB = os.path.join(N.D.HERE, "parts", "common", "subscribe.png")

if __name__ == "__main__":
    b, bgm = cuts()
    if "--sheet" in sys.argv:
        k0 = int(sys.argv[sys.argv.index("--sheet") + 1])
        N.sheet(b[k0:k0 + 48], os.path.join(N.D.HERE, "out", "news_01_sheet.jpg"), 6)
        print(len(b), round(sum(x["dur"] for x in b), 1))
    else:
        if "--head" in sys.argv:   # 冒頭だけの試し書き出し
            k = int(sys.argv[sys.argv.index("--head") + 1])
            N.run(b[:k], os.path.join(N.D.HERE, "out", "news_01_head.mp4"), [m for m in bgm if m[0] < k])
        else:
            (N.remix if "--audio" in sys.argv else N.run)(b, os.path.join(N.D.HERE, "out", "news_01_bitcoin.mp4"), bgm)   # --audio＝音だけ直す
