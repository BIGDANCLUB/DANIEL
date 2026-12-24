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
BI, TA, SY, AT, TO, KY, KI, SA = "ビッサム", "担当", "システム", "当選者", "友だち", "ふつうの客", "監督当局", "裁判所"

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
P1, P2 = phone("？？？", "箱をあけてね", False), phone("2,000枚", "ビットコイン", True)
CH, BR, MT = chart(), bars(), meter()
INK, RD, BL = (20, 30, 60), (210, 20, 20), (30, 70, 180)
OW = order([("客みんなに 約2000円", INK), ("安く売った客に 110%", INK), ("手数料 7日間タダ", INK)])

# 猫（表情で差しかえる）
def bi(n="smug_squint_bicolor_cat", x=C): return (BI, n, x)
def ta(n="work_typing_cat", x=L): return (TA, n, x)
def sy(x=Rr): return (SY, "stand_real_sheep", x)
def at(n="stare_interviewer_cat", x=L): return (AT, n, x)
def to(n="talk_orange_white_sitting_cat", x=Rr): return (TO, n, x)
def ky(n="sad_looking_away_tabby", x=L): return (KY, n, x)
def ki(n="stare_lying_tabby_cat", x=Rr): return (KI, n, x)


IMG = "※会話は想像です"


def cuts():
    b, bgm = [], []
    def music(f, ss=0.0, g=0.0): bgm.append((len(b), f, ss, g))
    MAIN, RUSH, WONDER, END = "野良猫は宇宙を目指した.mp3", "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", "なんでしょう？.mp3", "未来を創る君たちへ.mp3"

    # ---- つかみ（12/24 Fable 3周分析：1秒目から見せ場・黒い画面は1回だけ・背景を次々変える・最後に「問い」を置く） ----
    music(RUSH)
    b += [
        K(ROOM, [at("surprise_big_pupils_cat", 400)], 0, "くじの賞金\n200円のはずが…", [(0, "short_start_chirin", -6)], {"zoom", "still"}, 2.0, pic=P2),
        K(ROOM, [at("surprise_big_pupils_cat", C)], 0, "210億円\n入ってる！？", PARIN, {"up", "rays", "shake"}, 1.6, "red"),
        K(OFFICE, [bi("confused_i_dont_know_cat")], 0, "単位まちがえたーー！！", [(0, "game_mgs_alert", -5)], {"rays", "shake"}, 1.5, "red"),
        K(OFFICE, [bi("realize_wet_cat_stare", L), ("お客さん", "stare_interviewer_cat", Rr)], 1, "何人に配ったの？", [(0, "kon", -4)], (), 1.2),
        K(OFFICE, [bi("realize_wet_cat_stare")], 0, "……249人", [(0, "chiin_01", -5)], {"up"}, 1.3),
        K(CITY, [], None, "合計 約6兆円", [(0.0, "explosion_doon", -6)], {"big", "rays", "shake"}, 1.4, "yellow"),
        K(OFFICE, [bi("realize_wet_cat_stare", L), ("お客さん", "rage_talking_cat", Rr)], 1, "そんなに\n持ってたの！？", [(0, "hatena_mono_tilt", -6)], {"whip"}, 1.4),
        K(OFFICE, [bi("smug_squint_bicolor_cat", L), ("お客さん", "rage_talking_cat", Rr)], 0, "持ってません", [(0, "spo", -5)], (), 1.3, "red"),
        K(TRADE, [("当選者A", "drive_monkey_golf_cart", L), ("当選者B", "money_counting_cream_cat", Rr)], 0, "消される前に売れーー！", [(0, "run_away_pyuun", -8)], {"whip", "shake"}, 1.4, "yellow"),
        card("この6兆円、\nどうなったのか？", [(0.0, "don_hit", -8)], 1.6, "yellow", {"big"}),
    ]
    HOOK = len(b)
    # ---- 1. イベント（説明は4コマだけ。まちがいまで急ぐ） ----
    music(MAIN)
    b += [
        K(OFFICE, [bi()], 0, "韓国2位の\n暗号資産取引所です", [(0, "store_famima_entry_chime_arrive_welcome", -10)], {"flash"}, 2.2, place="2026年2月6日・韓国", note=IMG),
        K(PHONE, [bi("dance_edm_cat", C)], 0, "くじ引きイベント！\n賞金は約200円から！", [(0, "pafu", -6)], {"whip"}, 2.0, "yellow"),
        K(ROOM, [("お客さん", "glare_disgusted_cat", C)], 0, "……地味だな", [(0, "deflate_hyororo", -8)], {"whip", "zoom"}, 1.3),
        K(OFFICE, [bi("dance_wop_cat")], 0, "当選は249人！\n合計 約6万6000円！", [(0, "price_display", -6)], {"whip"}, 2.2),
        K(OFFICE, [bi(x=Rr), ta()], 0, "じゃあ、賞金を\n送りますね", [(0, "button_22", -8)], {"whip"}, place="午後7時ごろ"),
        K(OFFICE, [ta(x=260)], None, "", [(0, "switch_press", -5)], (), 1.6, pic=F1),
        K(OFFICE, [ta("work_typing_cat", C)], 0, "カタカタカタ……", renda("cursor_move_02", 5, 0.1, 0, -8, cut=0.1), {"zoom"}, 1.2),
        K(OFFICE, [ta(x=260)], None, "", [(0, "buzzer_wrong", -6)], {"shake", "zoom"}, 2.0, pic=F2),
        K(OFFICE, [ta("work_typing_cat", C)], 0, "はい、送信っと！", [(0, "game_ff_cursor", -5)], {"zoom"}, 1.4),
        card("※ウォンのつもりです", [(0.0, "mokugyo_pokupoku", -8, 1.2)], 1.5),
    ]
    # ---- 2. だれも止めない ----
    music(WONDER)
    b += [
        K(SERVER, [sy(C)], 0, "ご注文\nうけたまわりました", [(0, "boot_game_like", -10)], {"flash"}, place="ビッサムのシステム"),
        K(SERVER, [sy(C)], 0, "ビットコイン62万枚\nですね？", [(0, "pi_beep", -8)], (), 1.8),
        K(SERVER, [("常識", "stare_big_eyes_tabby_kitten", L), sy()], 0, "ちょっと待って！\nおかしくない！？", [(0, "tsukkomi_bashi", -5)], {"shake"}, 1.9, "red"),
        K(SERVER, [("常識", "stare_big_eyes_tabby_kitten", L), sy()], 1, "上司の確認は\n不要です", [(0, "pinpoon_correct", -8)], (), 1.8),
        K(SERVER, [("常識", "huh_huh_cat", L), sy()], 0, "はぁ？", [HUH], (), 1.1),
        K(SERVER, [("常識", "rage_talking_cat", L), sy()], 0, "そもそも62万枚も\n持ってるの！？", [(0, "question_mark_pop_confused_huh", -6)], (), 2.0),
        K(SERVER, [("常識", "rage_talking_cat", L), sy()], 1, "持ってません", [(0, "bleep_short_02", -8)], (), 1.2),
        K(SERVER, [], None, "", [(0, "doon_heavy", -6)], {"dark"}, 3.0, pic=BR),
        K(SERVER, [("常識", "yell_orange_fat_cat", L), sy()], 0, "ないものを\n配るなーーー！！", [(0, "game_aceattorney_desk_slam", -3)], {"rays", "shake"}, 1.9, "red"),
        K(SERVER, [("常識", "stare_big_eyes_tabby_kitten", L), sy()], 1, "帳簿の数字を\n増やすだけなので", [(0, "button_13", -8)], (), 2.0),
        K(SERVER, [("常識", "think_bike_front_seat_cat", L), sy()], 0, "じゃあ本物の\nコインは？", [(0, "whoosh_shu", -10)], (), 1.7),
        K(SERVER, [("常識", "think_bike_front_seat_cat", L), sy()], 1, "動いてません", [(0, "cursor_move_01", -8)], (), 1.3),
        K(SERVER, [("常識", "confused_i_dont_know_cat", L), sy()], 0, "画面の中だけの\nお金ってこと！？", [(0, "aura_02", -10, 1.8)], {"zoom"}, 2.1),
        card("韓国でついた名前は\n「幽霊コイン」", [(0.0, "bell_tower_goon", -10, 2.0)], 2.4, "yellow"),
        K(SERVER, [sy(C)], 0, "支給、完了です", [(0, "pinpon_notice", -6)], {"up"}, 1.5),
    ]
    # ---- 3. 当選者 ----
    music(MAIN, 30.0)
    b += [
        K(HOME, [at()], 0, "くじの箱、\nあけてみよ", [(0, "peta", -5)], {"flash"}, place="当選者の家"),
        K(HOME, [at(x=330)], None, "", [(0, "thinking_time", -10, 1.2)], (), 1.3, pic=P1),
        K(HOME, [at("surprise_big_pupils_cat", 400)], None, "", [(0, "fanfare_pararappara", -6)], {"flash"}, 1.6, pic=P2),
        K(HOME, [at("confused_i_dont_know_cat", C)], 0, "…………", [(0, "freeze_kochiin", -6)], {"up"}, 1.3),
        K(HOME, [at("sleepy_sleepy_cat", C)], 0, "疲れてるのかな", [(0, "tereterere", -10)], (), 1.5),
        K(HOME, [at(x=L), to()], 1, "どうした？", [(0, "whoosh_shu", -8)], {"whip"}, 1.1),
        K(HOME, [at(x=L), to()], 0, "2000円もらえるって\n言ったよね", [(0, "chirin", -8)], (), 1.9),
        K(HOME, [at(x=L), to()], 1, "ウォンな。\n200円くらい", [(0, "tsukkomi_bishi", -5)], (), 1.7),
        K(HOME, [at("stare_big_eyes_tabby_kitten", L), to()], 0, "210億円\n入ってる", [(0, "shock_piano", -8, 1.5)], {"zoom"}, 1.7, "yellow"),
        K(HOME, [at("stare_big_eyes_tabby_kitten", L), to("huh_huh_cat")], 1, "はぁ？", [HUH], (), 1.1),
        K(HOME, [to("yell_orange_fat_cat", C)], 0, "はああああ！？", [(0, "scream_woman_shock_horror", -10, 1.6)], {"up", "rays", "shake"}, 1.7, "red"),
        K(HOME, [at("money_counting_cream_cat", L), to("money_counting_orange_cat")], 0, "会社やめます", [(0, "game_coin_get_money_gain_happy", -6)], {"zoom"}, 1.6, "yellow"),
        K(HOME, [at("dance_happy_banana_cat", L), to("glare_disgusted_cat")], 0, "家かう！ 車かう！\n島もかう！", [(0, "power_up", -8)], (), 1.9, "yellow"),
        K(HOME, [at("money_counting_cream_cat", L), to("glare_disgusted_cat")], 1, "落ち着け。\nどう見ても間違いだろ", [(0, "frying_pan_kaan", -8)], (), 2.1),
        K(HOME, [at("rizz_cat_rizz", L), to("glare_disgusted_cat")], 0, "でも、当たりって\n書いてあるし……", [(0, "boing_02", -8)], (), 2.0),
        K(HOME, [at("rizz_cat_rizz", L), to("glare_disgusted_cat")], 1, "目がお金に\nなってるぞ", [(0, "kote", -6)], (), 1.6),
        K(HOME, [at("stare_interviewer_cat", L), to("think_chin_paw_orange_cat")], 0, "そもそも62万枚って\nどのくらい？", [(0, "hatena_mono_tilt", -8)], {"whip"}, 2.0),
        K(CITY, [to("think_chin_paw_orange_cat", C)], 0, "世界中にある\nビットコインの約3%", [(0, "chan_light_high", -10)], {"flash", "zoom"}, 2.4, "yellow"),
        K(HOME, [at("huh_huh_cat", L), to("think_chin_paw_orange_cat")], 0, "くじの景品で！？", [HUH], (), 1.6),
        K(HOME, [at("stare_interviewer_cat", L), to("listen_dancing_dog")], 1, "くじで6兆円くばる\n会社って何なの？", [(0, "beben", -8)], (), 2.4),
    ]
    # ---- 4. 売る人たち ----
    music(RUSH, 40.0)
    b += [
        card("そのころ……", [(0.0, "gong_kaan", -10)], 1.1),
        K(TRADE, [("当選者A", "drive_monkey_golf_cart", L), ("当選者B", "money_counting_cream_cat", Rr)], 0, "今のうちに売れーー！", [(0, "dash_super_fast", -10)], {"flash", "shake"}, 1.7, "yellow", place="ビッサムの取引画面"),
        K(TRADE, [("当選者A", "money_counting_orange_cat", L), ("当選者B", "work_dog_staring_computer", Rr)], 1, "売る！ 売る！ 売る！", renda("coin_chariin", 5, 0.16, 0, -9, cut=0.3), {"zoom"}, 1.5, "yellow"),
        card("売った人 86人\n売られた枚数 1788枚", [(0.0, "taiko_dodon_01", -6)], 2.2),
        K(TRADE, [], None, "", [(0, "fall_hyuu", -6)], (), 3.0, pic=CH),
        K(TRADE, [ky("sad_looking_away_tabby")], 0, "え、なんで急に\n下がってるの……？", [(0, "question_mark_pop_confused_huh", -8)], {"whip"}, 2.0),
        K(TRADE, [ky("yell_orange_fat_cat", C)], 0, "暴落だーーー！\n売らなきゃーーー！", [(0, "siren_police", -14, 1.8)], {"rays", "shake"}, 1.9, "red"),
        K(TRADE, [ky("sad_banana_cat_cry", C)], 0, "安く売っちゃった……", [(0, "cat_crying_sad", -8, 1.8)], (), 1.9),
        K(TRADE, [("借りて買ってた客", "stare_tabby_wide_eyes_cat", C)], 0, "え、勝手に全部\n売られたんだけど", [(0, "armor_damage_hit", -8)], {"shake"}, 2.0),
        card("強制的に売られたのも\n約30件", [(0.0, "taiko_kaka", -8)], 2.0),
        K(CITY, [("ほかの取引所", "slack_nail_filing_cat", C)], 0, "うちは\n下がってないけど？", [(0, "chan_light_high", -10)], {"flash"}, 1.9, place="同じ時間・ほかの取引所"),
        K(TRADE, [ky("sad_banana_cat_cry", C)], 0, "ビッサムだけかい！！", [(0, "tv_dokkiri_tettere", -8)], {"shake"}, 1.8, "red"),
    ]
    # ---- 5. 気づく ----
    music(WONDER, 60.0)
    b += [
        card("会社が気づいたのは\n約20分後", [(0.0, "cuckoo_pappo", -10, 1.4)], 1.7),
        K(OFFICE, [ta("peek_what_happen_cat"), bi(x=Rr)], 0, "あの……\nさっきのくじですが", [(0, "idea_newtype_01", -8)], {"flash"}, 1.8, place="午後7時20分ごろ"),
        K(OFFICE, [ta("peek_what_happen_cat"), bi(x=Rr)], 1, "またまた〜。\n何か配った？", [(0, "boing_01", -8)], (), 1.8),
        K(OFFICE, [ta("peek_what_happen_cat"), bi(x=Rr)], 0, "くじの賞金を\n62万……", [(0, "button_39", -8)], (), 1.6),
        K(OFFICE, [ta("peek_what_happen_cat"), bi(x=Rr)], 1, "62万ウォンね。\n6万円くらいね", [(0, "button_42", -8)], (), 1.9),
        K(OFFICE, [ta("realize_wet_cat_stare", C)], 0, "……枚", [(0, "game_undertale_encounter", -6)], {"up", "dark"}, 1.4),
        K(OFFICE, [bi("realize_wet_cat_stare", C)], 0, "…………枚？", CONAN, {"up", "zoom"}, 1.6),
        K(OFFICE, [bi("confused_i_dont_know_cat", C)], 0, "6兆円じゃねえか！！", [(0, "anime_broly_dedeen", -7, 1.9, 2.0)], {"up", "rays", "shake"}, 2.0, "red"),
        K(SERVER, [bi("rage_talking_cat", L), sy()], 0, "止めろ！\n全部止めろ！！", [(0, "game_smash_challenger", -8, 1.4)], {"whip", "shake"}, 1.6, "red"),
        K(SERVER, [bi("rage_talking_cat", L), sy()], 1, "うけたまわりました", [(0, "button_26", -8)], (), 1.3),
        K(SERVER, [bi("angry_aiming_cat", L), sy()], 0, "そこは\n素直なんだな！！", [(0, "anime_shinchan_genkotsu", -6)], (), 1.8),
        K(TRADE, [ky("stare_interviewer_cat", C)], 0, "あ、値段が\n元にもどった", [(0, "pikoon_retro", -8)], {"whip"}, 1.7, place="暴落から約5分"),
        K(TRADE, [ky("yell_orange_fat_cat", C)], 0, "さっき売った\nぼくの立場は！？", [(0, "glass_break_01", -10)], {"shake"}, 1.9, "red"),
        card("午後7時35分〜40分\n取引と出金を停止", [(0.0, "gong_match_end", -10, 1.6)], 2.2),
        K(HOME, [at("money_counting_cream_cat", C)], 0, "あれ？\n画面が動かない", [(0, "pc_warning", -10)], (), 1.7),
        K(HOME, [at("despair_dramatic_kitten", C)], 0, "ぼくの210億円が\n消えたーーー！", [(0, "game_rockman_death_tiun_fail_game_over", -8)], {"rays", "shake"}, 2.0, "yellow"),
        K(HOME, [at("despair_dramatic_kitten", L), to("glare_disgusted_cat")], 1, "最初から\nお前のじゃない", [(0, "game_dq_miss", -6)], (), 1.8),
    ]
    # ---- 6. 取り返す ----
    music(MAIN, 60.0)
    b += [
        K(OFFICE, [bi("wave_waving_cat", C)], 0, "返してくださーい！！", [(0, "bell_ring", -10, 1.4)], {"flash", "zoom"}, 1.6),
        K(OFFICE, [], None, "", [(0, "game_dq_level_up", -8)], (), 2.6, pic=MT),
        K(SNS, [("ネット民A", "laugh_laughing_dog", L), ("ネット民B", "film_phone_orange_white_cats", Rr)], 0, "史上最高額の\n当たりくじｗｗｗ", [cat("laugh_laughing_dog", 0.0, -8, 0.0, 1.9)], {"whip"}, 2.0, place="ネットの反応（想像）"),
        K(SNS, [("ネット民A", "laugh_laughing_dog", L), ("ネット民B", "eat_chips_cat", Rr)], 1, "なんでぼくは\n参加してないの？", [(0, "eat_paku", -6)], (), 2.0),
        K(OFFICE, [bi("dance_happy_banana_cat", L), ki()], 0, "ほぼ全部戻った！\nセーフ！", [(0, "cheer_applause", -14, 1.6)], (), 1.9, "yellow"),
        K(OFFICE, [bi("dance_happy_banana_cat", L), ki()], 1, "アウトだよ", [(0, "game_minecraft_anvil", -8)], (), 1.4, "red"),
        K(BANK, [("当選者A", "leave_cat_leaves_home", C)], 0, "売ったお金、\nおろしてきた♪", [(0, "run_away_pyupyu", -10)], {"flash"}, 1.8, place="銀行"),
        card("約3億円分が\n銀行口座へ", [(0.0, "taiko_don", -5)], 1.9),
        K(OFFICE, [bi("sad_banana_cat_cry", C)], 0, "お願いだから\n返してぇぇ", [(0, "tear_drop", -6)], (), 1.8),
        K(OFFICE, [bi("sad_banana_cat_cry", L), ("金庫", "realize_wet_cat_stare", Rr)], 1, "足りない分は？", [(0, "kon", -4)], (), 1.4),
        K(OFFICE, [bi("money_counting_orange_cat", L), ("金庫", "realize_wet_cat_stare", Rr)], 0, "うちのお金で\nうめます……", [(0, "game_aceattorney_evidence_added", -8)], (), 1.9),
    ]
    # ---- 7. 怒られる ----
    music(RUSH, 90.0)
    b += [
        K(HALL, [ki("stare_lying_tabby_cat", Rr), bi("sad_black_dog", L)], 0, "ちょっと\nそこ座りなさい", [(0, "rumble_gogogo", -10, 1.6)], {"flash"}, 1.8, place="韓国の監督当局"),
        K(HALL, [ki("stare_lying_tabby_cat", Rr), bi("sad_black_dog", L)], 0, "持ってない物を\nなぜ配れるの？", [(0, "quiz_den", -8)], (), 2.0),
        K(HALL, [ki("stare_lying_tabby_cat", Rr), bi("sad_black_dog", L)], 1, "数字を打ったら\n配れちゃって……", [(0, "gugi", -8)], (), 2.0),
        K(HALL, [ki("angry_aiming_cat", Rr), bi("sad_black_dog", L)], 0, "確認する人は？", [(0, "kaan", -8)], (), 1.3),
        K(HALL, [ki("angry_aiming_cat", Rr), bi("sad_black_dog", L)], 1, "1人で\nできちゃって……", [(0, "tv_professional_poon", -10, 1.2, 0.6)], (), 1.7),
        K(HALL, [ki("meow_ragdoll_chubby_cat", Rr), bi("sad_black_dog", L)], 0, "帳簿と本物の数は\nいつ照らし合わせるの？", [(0, "page_turn_01", -6)], (), 2.3),
        K(HALL, [ki("meow_ragdoll_chubby_cat", Rr), bi("sad_black_dog", L)], 1, "1日1回です", [(0, "bleep_short_01", -10)], (), 1.4),
        K(HALL, [ki("huh_huh_cat", Rr), bi("sad_black_dog", L)], 0, "はぁ？", [HUH], (), 1.1),
        K(HALL, [ki("rage_talking_cat", Rr), bi("sad_black_dog", L)], 0, "まさか、前にも\nやってないよね？", [(0, "question_hatena_maou", -8)], (), 2.0),
        K(HALL, [bi("realize_wet_cat_stare", C)], 0, "……小さいのを\n2回ほど", [(0, "vibraslap", -8)], {"up", "dark"}, 1.9),
        K(HALL, [ki("yell_orange_fat_cat", C)], 0, "3回目かい！！！", [(0, "game_smash_homerun_bat", -6)], {"up", "rays", "shake"}, 1.7, "red"),
        card("2月11日\n会社は国会で謝罪", [(0.0, "hyoshigi_01", -8)], 2.0),
        K(PRESS, [bi("sad_black_dog", C)], 0, "本当に\nすみませんでした！", renda("card_flip", 4, 0.12, 0, -8), {"zoom"}, 1.9),
        K(PRESS, [bi("sad_black_dog", 260)], None, "", [(0, "price_display", -8)], (), 3.0, pic=OW),
        K(PRESS, [ky("sulk_hungry_cat", L), bi("sad_black_dog", Rr)], 0, "2000円かぁ……", [(0, "coin_chariin", -10)], (), 1.5),
        K(PRESS, [ky("smug_squint_bicolor_cat", L), bi("sad_black_dog", Rr)], 0, "くじより\n高いじゃん", [(0, "pikon", -8)], (), 1.7, "yellow"),
    ]
    # ---- 8. 裁判 ----
    music(WONDER, 120.0)
    b += [
        card("でも、最後まで\n返さない人もいた", [(0.0, "shakiin_01", -6)], 2.0),
        K(COURTOUT, [bi("walk_approaching_orange_cat", C)], 0, "4人を\n裁判にかけます", [(0, "sword_draw", -8)], {"flash", "zoom"}, 1.8, place="ソウルの裁判所"),
        K(COURT, [("返さない人", "cocky_dj_cat", L), (SA, "call_customer_service_cat", Rr)], 0, "くれたんだから\nもう俺のだろ？", [(0, "boing_03", -8)], (), 2.0, note=IMG),
        K(COURT, [("返さない人", "cocky_dj_cat", L), (SA, "call_customer_service_cat", Rr)], 1, "200円のくじで\n2000枚だよ？", [(0, "game_aceattorney_ping", -8)], (), 2.0),
        K(COURT, [("返さない人", "rizz_cat_rizz", L), (SA, "call_customer_service_cat", Rr)], 0, "日ごろの\n行いがいいから", [(0, "sparkle_kirakira_01", -10)], (), 1.8),
        K(COURT, [("返さない人", "cocky_dj_cat", L), (SA, "call_customer_service_cat", Rr)], 1, "まちがいで\nもらったお金は……", [(0, "drumroll", -12, 1.7)], {"zoom"}, 1.9),
        K(COURT, [(SA, "call_customer_service_cat", C)], 0, "返しなさい！", [(0, "game_aceattorney_desk_slam_02", -3)], {"up", "rays", "shake"}, 1.6, "red"),
        card("2026年8月の判決\n約2000万円の返還命令", [(0.0, "doon_movie", -8, 1.8)], 2.4),
        K(COURT, [("返さない人", "despair_dramatic_kitten", C)], 0, "うわあああああ！", [cat("despair_dramatic_kitten", 0.0, -5, 0.0, 1.8)], {"shake"}, 1.8, "red"),
        K(COURTOUT, [bi("dance_edm_cat", C)], 0, "ここまで3連勝！", [(0, "fanfare_pararappara", -8)], (), 1.6, "yellow"),
        card("最後の1件の判決は\n2027年1月19日の予定", [(0.0, "chime_announce", -12, 1.8)], 2.4),
    ]
    # ---- 9. しめ ----
    music(END)
    b += [
        K(NIGHT, [at(), to()], 0, "結局、なんで\nこうなったの？", [(0, "thinking_time", -12, 1.4)], {"flash"}, 1.9),
        K(NIGHT, [at(), to()], 1, "単位をまちがえて、\nだれも確認しなかった", [(0, "pinpoon_note", -8)], (), 2.4),
        K(NIGHT, [at("stare_big_eyes_tabby_kitten"), to()], 0, "それだけで6兆円……", [(0, "beben", -8)], (), 1.8),
        K(NIGHT, [at(), to()], 1, "急にお金が増えてたら\nまず連絡しような", [(0, "shine_kira_01", -10)], (), 2.3, "yellow"),
        K(NIGHT, [at("smug_squint_bicolor_cat"), to()], 0, "だいじょうぶ。\nさっき増えてたから", [(0, "chirin", -8)], (), 2.0),
        K(NIGHT, [at("money_counting_cream_cat"), to()], 0, "もう売った", [(0, "coin_chariin", -6)], {"zoom"}, 1.4, "yellow"),
        K(NIGHT, [to("yell_orange_fat_cat", C)], 0, "返してこーーーい！！", [(0, "game_smash_finish", -8, 1.5)], {"up", "rays", "shake"}, 1.9, "red"),
        K(SUB, [], None, "", [(0, "tv_atsumori", -14, 1.0)], (), 4.0),
    ]
    for x in b[HOOK + 4:]:   # 参考は1カット2〜4秒（つかみと最初の説明はテンポ優先でのばさない）：字幕を読む時間を少しのばす（図と声の場面はそのまま）
        if x["text"] and not any(e[1].startswith("cat:") for e in x["se"]):
            n = len(x["text"].replace("\n", ""))
            x["dur"] = max(x["dur"] * 1.12, 0.9 + 0.1 * n if n > 4 else 0)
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
            N.run(b, os.path.join(N.D.HERE, "out", "news_01_bitcoin.mp4"), bgm)
