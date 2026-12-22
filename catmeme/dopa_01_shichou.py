"""ドパドパ寸劇 #1：市長、子猫に落ちる（12/21 ユーザー指定：猫ニュース 1＝岡山県総社市長の保護子猫）。約3分。
12/21 直し（ユーザー指定）：題名に場所と日付／「保護！！」の SE を小さく／同じ SE を使いまわさない／事実の説明（アナウンサー）を増やす。
  結末は 12/20 の発表（子猫を家族に迎える・名前は「ニャアちゃん」）に合わせる。
12/21 Astra と3往復チェック（ユーザー指定）：子猫は倉敷市の住民が駐車場で見つけ、引き取り先も見つからず、保護猫活動をする市長に
  SNSで里親探しを頼んだ（市長が道で拾ったのではない）／取材は17日／山場は「里親を募集した市長が、自分が面接されて採用される」
  2回目：名前は「ニャアちゃん」ではなく「総（そう）」君、市長の「私設秘書官」にする意向（時事通信 12/20）／希望者は約30人（J-CAST）／
  会議の場面と重い説明を削る／想像の連打の前に静かな間を作る
  12/22 ユーザー指定：アナウンサーのセリフには全部 SE をつける／子猫の字幕はかわいい鳴き声（「にゃ」は使わない）／
  子猫の声が終わるまで次へ行かない／デデーンは短く／場面を足して2分すぎ
  3回目：字幕を読む時間をのばす／12/20 は「発表」／名前と秘書官は「時事通信の報道より」と札で出す（92点・直してから公開可）

python3 catmeme/dopa_01_shichou.py → out/dopa_01_shichou.mp4（--preview でコマの絵も）
- もとのニュース（12/16〜）：市長が子猫を保護して X で里親を募集 → 市長に甘える動画が4万いいね以上 →「市長が飼って」の声 → 市長は「いまは悩み中」「家族会議」
- 実在の人をけなさない：市長は名前を出さず「市長」とだけ。やさしくて子猫に弱い、好かれる役にする。
  「秘書官に任命」は正式な発表が確認できないので使わない
- 事実（検索で確認）：12/16 X に投稿・生後約4か月のシャム猫・数時間で4万いいね超／12/18「もう家族会議です。いまは悩み中です」
  ／保健所などの受け皿が足りないとも発言／12/20 家族に迎えると決断、名前は「ニャアちゃん」
- 登場人物はみんな猫ミーム。語りなし、セリフの字幕だけ。冒頭に「実際のニュースをもとにした創作」の小さな札
"""
import os
import sys

import dopa as D
from dopa import beat, cat, renda

B = os.path.join(D.HERE, "backgrounds")
ROAD = os.path.join(B, "14_japan", "bg48_clean_street.png")
OFFICE = os.path.join(B, "31_escon", "bg31_city_meeting.png")        # 市長室
YAKUSHO = os.path.join(B, "04_leak", "bg25_office_desk.png")        # 市役所の事務室
SNS = os.path.join(B, "01_todai", "bg09_sns.png")
PHONE = os.path.join(B, "16_tenchim", "bg90_phone_post.png")
PRESS = os.path.join(B, "30_ohtani", "bg30_press_room.png")
HOME = os.path.join(B, "jidaraku", "home2", "h03_room_evening.png")   # 12/21 家具店のロゴが写る背景をやめる
NIGHT = os.path.join(B, "14_japan", "bg51_night_street.png")
VET = os.path.join(B, "01_todai", "bg05_meeting.png")
TV = os.path.join(B, "17_imamori", "bg99_tv_station.png")
BGM = os.path.join(D.HERE, "bgm", "なんでしょう？.mp3")

SHI, KO, HISHO, KISHA, A, Bm, C = "市長", "子猫", "秘書", "記者", "市民A", "市民B", "市民C"
D.ROLECOL.update({SHI: (30, 70, 160), KO: (220, 90, 140), HISHO: (40, 130, 90), KISHA: (150, 60, 30),
                  A: (90, 90, 90), Bm: (90, 90, 90), C: (90, 90, 90), "家族": (120, 70, 150),
                  "アナウンサー": (180, 40, 40), "住民": (110, 90, 40), "面接官": (220, 90, 140)})
ANA, ANC = "アナウンサー", "stare_aloha_gray_cat"
NOTE = "※実際のニュースをもとにした再現ドラマです（登場人物はすべて猫）"
NOTE2 = "※想像の再現ドラマ"

# 役ごとの猫（表情で差しかえる）
S_N, S_DOYA, S_BIKKURI, S_DERE, S_KOMARU, S_SHAKKI = ("stare_interviewer_cat", "smug_squint_bicolor_cat", "surprise_big_pupils_cat",
                                                      "happy_hamster_open_arms", "confused_i_dont_know_cat", "showoff_gojo_cosplay_cat")
K_N, K_ME, K_JOY = "meow_gray_white_kitten", "stare_big_eyes_tabby_kitten", "dance_three_kittens"
H_N, H_TYPE = "talk_orange_white_sitting_cat", "work_typing_cat"
MEOW = cat(K_N, 0.05, -2, 0.0, 1.9)            # 子猫の声（12/21 ユーザー指定：最初の一文だけ＝素材の0〜1.9秒）
CONAN = renda("anime_conan_hirameki_idea_realize_truth", 4, 0.13, 0.0, -5, cut=0.25)     # コナン連打
PARIN = renda("game_persona5_cutin_dramatic_entrance", 5, 0.11, 0.0, -4, cut=0.16)        # パリパリパリパリーン
DON = (0.0, "don_hit", -4)
WHOOSH = (0.0, "whoosh_shu", -6)


def L(role, name, flip=False):
    return (role, name, 520, flip)


def Rt(role, name, flip=False):
    return (role, name, 1400, flip)


def M(role, name):
    return (role, name, 960)


def F(*a, **k):
    """想像の場面（右上に「想像の再現ドラマ」の札を出しつづける）"""
    k.setdefault("note", NOTE2)
    return beat(*a, **k)


def cuts():
    bs = []
    Q = []   # 静かな間（SE なし）
    # ---- 0. つかみ（逆転のネタを先に） ----
    bs += [
        F(OFFICE, [M(SHI, S_DOYA)], 0, "子猫の里親、\n募集します！", se=[(0.0, "pikon", -6)], fx={"zoom"}, dur=1.5),
        F(SNS, [L(A, "scream_phone_orange_cat"), Rt(Bm, "yell_orange_fat_cat")], None, "市長がいい！！", se=PARIN,
          fx={"rays", "hype", "shake"}, dur=1.5, col="yellow"),
        F(OFFICE, [M(SHI, S_BIKKURI)], 0, "募集したの\n私だぞ！？", se=[(0.0, "tsukkomi_bishi", -4)], fx={"up", "shake"}, dur=1.6, col="red"),
        F(OFFICE, [L(SHI, S_KOMARU), Rt(KO, K_N)], 1, "（スリスリスリ）", se=[MEOW], fx={"zoom"}, dur=1.4),
        beat(OFFICE, [], None, "岡山県総社市長が\n里親を募集した結果…", se=[(0.0, "tv_gakitsuka_dedeen", -6)],
             fx={"rays", "big", "flash"}, dur=2.2, col="red", place="2026年12月"),
    ]
    # ---- 1. ニュース（事実・短く） ----
    bs += [
        beat(TV, [M(ANA, ANC)], 0, "倉敷市の住民が、駐車場で\n箱に入った子猫を発見", se=[(0.0, "chime_announce", -8)], fx={"flash"}, place="ニュース", dur=2.5),
        beat(TV, [M(ANA, ANC)], 0, "家では飼えず、愛護センターなども\n手いっぱいでした", se=[(0.0, "button_26", -8)], dur=2.4),
        beat(TV, [M(ANA, ANC)], 0, "保護猫活動をしている市長に\nSNSで相談しました", se=[(0.0, "pikon_boot", -8)], dur=2.4, place="総社市・片岡聡一市長"),
    ]
    # ---- 2. 預かる（想像） ----
    bs += [
        F(PHONE, [M("住民", "sad_looking_away_tabby")], 0, "この子の里親を\n探してもらえませんか", se=[(0.0, "pikoon_retro", -6)], fx={"whip"}, place="SNSでの相談（再現）"),
        F(PHONE, [M(SHI, S_DOYA)], 0, "わかりました！\nおまかせください", se=[(0.0, "shine_kira_01", -8)], fx={"whip"}),
        F(OFFICE, [L(SHI, S_N), Rt(KO, K_N)], 1, "ミャ〜ン♡", se=[MEOW], fx={"flash", "zoom"}, dur=1.0, place="市長の事務所"),
        F(OFFICE, [M(SHI, S_DOYA)], 0, "まずは里親探しだな", se=[(0.0, "click_tap_select_button", -6)], dur=1.3),
        F(OFFICE, [L(SHI, S_N), Rt(KO, K_N)], 1, "（スリスリスリ）", se=[MEOW, (0.0, "puni", -10)], fx={"zoom"}, dur=1.2),
        F(OFFICE, [M(SHI, S_BIKKURI)], 0, "……距離、近くない？", se=Q, fx={"up"}),
        F(OFFICE, [L(SHI, S_BIKKURI), Rt(KO, K_N)], 1, "（ゴロゴロゴロ）", se=[(0.0, "sit_cute_chokon", -6)], dur=1.2),
        F(OFFICE, [M(SHI, S_SHAKKI)], 0, "お前、もう\n決めたの！？", se=[(0.0, "game_mgs_alert", -6)], fx={"up", "rays", "shake"}, col="yellow"),
        F(OFFICE, [L(SHI, S_N), Rt(KO, K_N)], 1, "ミュ〜ン♡", se=[MEOW], fx={"zoom"}),
        F(OFFICE, [M(SHI, S_KOMARU)], 0, "……か、かわいい", se=[(0.0, "sparkle_kirakira_01", -10)], fx={"up", "hype"}, dur=1.3),
        F(OFFICE, [M(SHI, S_SHAKKI)], 0, "いかん！\n仕事に戻るぞ！", se=[(0.0, "sword_draw", -8)], fx={"up"}, dur=1.3),
        F(OFFICE, [L(SHI, "work_typing_cat"), Rt(KO, K_N)], 0, "カタカタカタ……", se=renda("cursor_move_02", 4, 0.09, 0, -8, cut=0.1), fx={"whip"}, dur=1.2),
        F(OFFICE, [M(KO, K_N)], 0, "（キーボードの上にゴロン）", se=[MEOW, (0.0, "pafu", -6)], fx={"zoom"}),
        F(OFFICE, [], None, "ｍｍｍｍｍｍｍｍｍｍ", se=renda("button_39", 5, 0.07, 0, -8, cut=0.08), fx={"big", "shake"}, col="white", dur=1.1),
        F(OFFICE, [M(SHI, S_BIKKURI)], 0, "資料が\nｍだらけに！？", se=[(0.0, "glass_break_01", -10)], fx={"up", "shake"}, col="yellow", dur=1.4),
        F(OFFICE, [M(SHI, S_KOMARU)], 0, "……打ち直そう", se=[(0.0, "deflate_hyororo", -8)], fx={"up"}, dur=1.2),
        F(OFFICE, [M(SHI, S_DOYA)], 0, "とにかく、\nXで里親募集だ！", se=[(0.0, "switch_press", -4)], fx={"zoom"}, dur=1.4),
        beat(PHONE, [], None, "子猫を保護しました\n里親を募集します", se=[(0.0, "game_aceattorney_evidence_added", -6)], fx={"whip", "big"},
             col="white", dur=1.8, place="12月16日の投稿（要約）"),
    ]
    # ---- 3. SNS ----
    bs += [
        beat(SNS, [], None, "100いいね", se=[(0.0, "pi", -7)], fx={"big", "hype"}, dur=0.8, col="yellow"),
        beat(SNS, [], None, "1万いいね", se=[(0.0, "coin_chariin", -7)], fx={"big", "hype"}, dur=0.8, col="yellow"),
        beat(SNS, [M(A, "scream_phone_orange_cat")], None, "数時間で\n4万いいね超！", se=[(0.0, "explosion_chudoon", -6)],
             fx={"big", "rays", "hype", "shake"}, dur=1.7, col="red"),
        F(PHONE, [M(A, "film_phone_orange_white_cats")], 0, "めっちゃ懐いてる", se=[(0.0, "cursor_move_01", -6)], fx={"whip"},
          place="SNSの反応（脚色）", dur=1.3),
        F(PHONE, [M(Bm, "laugh_laughing_dog")], 0, "もう里親、\n決まってない？", se=[(0.0, "button_09", -6)], fx={"whip"}, dur=1.4),
        F(PHONE, [M(C, "yell_orange_fat_cat")], 0, "市長の顔が\nゆるんでる", se=[(0.0, "button_42", -6)], fx={"whip"}, dur=1.3),
        F(PHONE, [M(A, "dance_wop_cat")], 0, "秘書にして\nあげて", se=[(0.0, "button_03", -6)], fx={"whip"}, dur=1.3),
        F(PHONE, [M(C, "dance_edm_cat")], 0, "市長さんがいい！", se=[(0.0, "air_horn", -10)], fx={"whip", "hype"}, col="yellow", dur=1.4),
        F(OFFICE, [M(SHI, S_BIKKURI)], 0, "わ、私！？", se=[(0.0, "anime_broly_dedeen", -8, 1.8, 2.0)], fx={"up", "shake"}, dur=1.8, col="yellow"),   # 12/21 デデーンを頭から（前の2秒の無音を飛ばす）・猫が終わったら音も切る／12/22 もっと短く
        beat(TV, [M(ANA, ANC)], 0, "投稿は\n5000万回表示を突破！", se=[(0.0, "pinpoon_correct", -8)], fx={"whip"}, place="ニュース", dur=2.2),
    ]
    # ---- 4. 逆面接（想像） ----
    bs += [
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_N)], 0, "市長、里親の希望者は\n約30人です", se=[(0.0, "bell_ring", -8)], fx={"flash"}, place="市長の事務所"),
        F(OFFICE, [M(SHI, S_SHAKKI)], 0, "よし！\n一人ずつ面接だ！", se=[(0.0, "game_monhun_quest_start", -6)], fx={"up", "rays"}, col="yellow", dur=1.4),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 0, "では、最初の方", se=Q, fx={"zoom"}, dur=1.2),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 0, "猫のお世話の\n経験は？", se=[(0.0, "quiz_question_01", -6)], dur=1.4),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 1, "あります！", se=Q, dur=1.0),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 0, "この子とは\n仲良しですか？", se=[(0.0, "quiz_question_02", -6)], dur=1.4),
        F(OFFICE, [L(SHI, S_DERE), Rt(KO, K_N)], 0, "もうベッタリです！", se=Q, fx={"hype"}, dur=1.3),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 0, "ご家族の\n同意は？", se=[(0.0, "quiz_den", -6)], dur=1.3),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 1, "これからです！", se=Q, dur=1.1),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 0, "毎日なでて\nくれますか？", se=[(0.0, "pinpoon_note", -8)], dur=1.3),
        F(OFFICE, [L(SHI, S_DERE), Rt(KO, K_N)], 0, "1日100回！", se=[(0.0, "spo", -6)], fx={"hype"}, dur=1.1),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 0, "おやつは？", se=[(0.0, "button_13", -8)], dur=1.0),
        F(OFFICE, [L(HISHO, H_N), Rt(SHI, S_SHAKKI)], 1, "1日の量を\nきちんと守ります！", se=[(0.0, "pinpon_notice", -8)], dur=1.5),
        F(OFFICE, [M(SHI, S_N)], 0, "", se=Q, dur=0.4),
        F(OFFICE, [M(SHI, S_BIKKURI)], 0, "……ん？", se=CONAN, fx={"up", "zoom"}, dur=1.3),
        F(OFFICE, [M(SHI, S_SHAKKI)], 0, "なんで私が\n面接されてる！？", se=[(0.0, "game_aceattorney_desk_slam", -3)], fx={"up", "rays", "shake"}, col="red"),
        F(OFFICE, [L(HISHO, "smug_squint_bicolor_cat"), Rt(SHI, S_BIKKURI)], 0, "ちなみに、\n面接官はこちらです", se=Q, fx={"zoom"}, dur=1.5),
        F(OFFICE, [M("面接官", K_N)], 0, "ミュッ♪", se=[MEOW, (0.0, "shakiin_01", -8)], fx={"up", "rays"}, dur=1.3),
    ]
    # ---- 5. 取材（事実：12/17） ----
    bs += [
        beat(TV, [M(ANA, ANC)], 0, "12月17日、市長は\n取材にこう話しました", se=[(0.0, "xylophone_transition", -8)], fx={"flash"}, place="ニュース 12月17日", dur=1.8),
        beat(OFFICE, [M(SHI, S_KOMARU)], 0, "「もう家族会議です。\nいまは悩み中です」", se=Q, fx={"up", "zoom"}, dur=2.4, place="取材での発言"),
        beat(TV, [M(ANA, ANC)], 0, "行政だけでは、保護猫の\n受け皿が足りないとも", se=[(0.0, "chirin", -12)], dur=2.5, place="ニュース"),
    ]
    # ---- 6. 家族会議（想像） ----
    bs += [
        F(HOME, [], None, "家族会議", se=[(0.0, "gong_match_start", -8)], fx={"big", "flash", "rays"}, dur=1.3, col="yellow", place="市長の家"),
        F(HOME, [L("家族", "meow_ragdoll_chubby_cat"), Rt(SHI, S_N)], 1, "この子を\n迎えたいんだけど……", se=Q, col="blue"),
        F(HOME, [L("家族", "meow_ragdoll_chubby_cat"), Rt(SHI, S_N)], 0, "お世話の分担は？", se=[(0.0, "game_aceattorney_ping", -4)], dur=1.4, col="pink"),
        F(HOME, [L("家族", "meow_ragdoll_chubby_cat"), Rt(SHI, S_SHAKKI)], 1, "ごはんもトイレも\n私がやる！", se=[(0.0, "power_up", -8)], dur=1.5, col="blue"),
        F(HOME, [L("家族", "glare_disgusted_cat"), Rt(SHI, S_N)], 0, "爪とぎは？", se=[(0.0, "kote", -6)], dur=1.0, col="pink"),
        F(HOME, [L("家族", "glare_disgusted_cat"), Rt(SHI, S_SHAKKI)], 1, "壁は\n私が守る！", se=[(0.0, "shield_block", -6)], fx={"shake"}, dur=1.3, col="blue"),
        F(HOME, [L("家族", "glare_disgusted_cat"), Rt(SHI, S_N)], 0, "寝る場所は？", se=Q, dur=1.1, col="pink"),
        F(HOME, [L("家族", "glare_disgusted_cat"), Rt(SHI, S_DOYA)], 1, "猫用ベッドを\n買って……", se=Q, dur=1.3, col="blue"),
        F(HOME, [L(SHI, S_N), Rt(KO, "sleep_sleeping_cat")], 1, "（市長のひざで熟睡）", se=[(0.0, "puni", -10)], fx={"zoom"}, dur=1.5),
        F(HOME, [M("家族", "happy_hamster_open_arms")], 0, "もう決まってるね", se=[(0.0, "chiin_01", -6)], fx={"up"}, dur=1.3, col="pink"),
        F(HOME, [M(SHI, S_BIKKURI)], 0, "私、ベッドなの！？", se=[(0.0, "tsukkomi_bashi", -4)], fx={"up", "shake"}, col="blue", dur=1.4),
    ]
    # ---- 7. 結末（事実：12/20）＋面接の結果（想像） ----
    bs += [
        beat(TV, [M(ANA, ANC)], 0, "12月20日、市長は\n子猫を自分で飼うと発表", se=[(0.0, "short_start_chirin", -8)], fx={"flash"}, place="ニュース 12月20日", dur=2.2),
        beat(TV, [], None, "名前は\n「総（そう）」君", se=[(0.0, "fanfare_pararappara", -6)], fx={"big", "rays", "flash"}, col="yellow", dur=1.9, place="時事通信の報道より"),
        beat(TV, [M(ANA, ANC)], 0, "さらに市長の\n「私設秘書官」にする意向", se=[(0.0, "game_dq_level_up", -6)], fx={"zoom"}, dur=2.4, place="時事通信の報道より"),
        F(OFFICE, [M(SHI, S_DERE)], 0, "よし、\n君を採用だ！", se=Q, fx={"up"}, dur=1.4, place="市長の事務所"),
        F(OFFICE, [L(SHI, S_DERE), Rt("面接官", K_N)], 1, "ピャ〜♡（ペタッ）", se=[MEOW, (0.0, "peta", -4)], fx={"zoom"}, dur=1.2),
        F(OFFICE, [], None, "採用\n総社市長 様", se=PARIN, fx={"big", "rays", "hype", "shake"}, col="red", dur=1.6),
        F(OFFICE, [M(SHI, S_BIKKURI)], 0, "採用されたの\n私！？", se=[(0.5, "tv_dokkiri_tettere", -10)], fx={"up", "shake"}, col="yellow", dur=2.4),
        F(OFFICE, [L(SHI, S_DERE), Rt("面接官", K_JOY)], 1, "ミャ〜ン♡\n（よろしくね）", se=[MEOW, (0.0, "jingle_bell_maou", -10)], fx={"hype", "zoom"}),
        # 12/21 ユーザー指定：最後に「想像の再現ドラマです」の画面
        beat(OFFICE, [], None, "この動画は\n実際のニュースをもとにした\n想像の再現ドラマです", se=[(0.0, "chime_announce", -12)],
             fx={"big", "dark", "flash"}, col="white", dur=3.0),
    ]
    # 12/22 ユーザー指定：子猫の声（最初の一文）が鳴る場面は、声が終わるまで次の場面へ行かない
    for b in bs:
        for e in b["se"]:
            if e[1].startswith("cat:") and len(e) > 3 and e[3]:
                b["dur"] = max(b["dur"], e[0] + e[3] + 0.05)
    return bs


if __name__ == "__main__":
    bs = cuts()
    out = os.path.join(D.HERE, "out", "dopa_01_shichou.mp4")
    D.run(bs, out, bgm=BGM, bgm_gain=-17, preview=os.path.join(D.HERE, "out", "dopa_01_preview") if "--preview" in sys.argv else None)
