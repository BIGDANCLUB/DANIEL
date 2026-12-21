"""ドパドパ寸劇 #1：市長、子猫に落ちる（12/21 ユーザー指定：猫ニュース 1＝岡山県総社市長の保護子猫）。約3分。
12/21 直し（ユーザー指定）：題名に場所と日付／「保護！！」の SE を小さく／同じ SE を使いまわさない／事実の説明（アナウンサー）を増やす。
  結末は 12/20 の発表（子猫を家族に迎える・名前は「ニャアちゃん」）に合わせる。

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
                  "アナウンサー": (180, 40, 40)})
ANA, ANC = "アナウンサー", "stare_aloha_gray_cat"
NOTE = "※実際のニュースをもとにした再現ドラマです（登場人物はすべて猫）"
NOTE2 = "※ここからの会話は想像です（再現ドラマ）"

# 役ごとの猫（表情で差しかえる）
S_N, S_DOYA, S_BIKKURI, S_DERE, S_KOMARU, S_SHAKKI = ("stare_interviewer_cat", "smug_squint_bicolor_cat", "surprise_big_pupils_cat",
                                                      "happy_hamster_open_arms", "confused_i_dont_know_cat", "showoff_gojo_cosplay_cat")
K_N, K_ME, K_JOY = "meow_gray_white_kitten", "stare_big_eyes_tabby_kitten", "dance_three_kittens"
H_N, H_TYPE = "talk_orange_white_sitting_cat", "work_typing_cat"
MEOW = cat(K_N, 0.05, -2, 0.0, None)           # 子猫の「ミャー」（素材の声・12/21 ユーザー指定で最後まで鳴らす）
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


def cuts():
    bs = []
    # ---- 0. つかみ（いちばんの見せ場を先に） ----
    bs += [
        beat(OFFICE, [L(SHI, S_DERE), Rt(KO, K_N)], 1, "ゴロゴロゴロ……", se=[MEOW, (0.0, "puni", -6)], fx={"zoom"}, dur=1.6, note=NOTE),
        beat(SNS, [M(A, "scream_phone_orange_cat")], None, "4万いいね！？", se=[(0.0, "cymbal_maou", -6), (0.15, "explosion_doon", -8)],
             fx={"rays", "hype", "big", "shake"}, dur=1.9, col="yellow", note=NOTE),
        beat(PRESS, [M(SHI, S_KOMARU)], 0, "……いまは、悩み中です", se=CONAN, fx={"up", "zoom"}, dur=1.8, note=NOTE),
        beat(OFFICE, [], None, "2026年12月 岡山県総社市\n市長、子猫に落ちる。", se=[(0.0, "tv_gakitsuka_dedeen", -6)],
             fx={"rays", "big", "flash"}, dur=2.6, col="red"),
    ]
    # ---- 0.5 ニュース（事実） ----
    bs += [
        beat(TV, [M(ANA, ANC)], 0, "12月16日、岡山県総社市の\n片岡聡一市長が", se=[(0.0, "chime_announce", -8)], fx={"flash"}, place="ニュース 12月16日"),
        beat(TV, [M(ANA, ANC)], 0, "子猫を保護したと\nXに投稿しました", se=[(0.0, "page_turn_02", -6)]),
        beat(TV, [], None, "生後およそ4か月の\nシャム猫", se=[(0.0, "game_ff_cursor", -6), (0.2, "sparkle_kirakira_01", -10)], fx={"big", "zoom"},
             col="yellow", dur=1.6),
        beat(TV, [M(ANA, ANC)], 0, "里親を募集する投稿でした", se=[(0.0, "pinpoon_note", -8)]),
    ]
    # ---- 1. 出会い（再現） ----
    bs += [
        beat(ROAD, [M(SHI, S_DOYA)], 0, "今日も市政、がんばるぞ", se=[WHOOSH, (0.3, "shine_kira_01", -8)], fx={"whip"}, place="再現ドラマ", note=NOTE2),
        beat(ROAD, [M(SHI, S_N)], None, "", se=[MEOW], dur=0.9),
        beat(ROAD, [M(SHI, S_BIKKURI)], 0, "……ん？", se=[(0.0, "question_mark_pop_confused_huh", -6)], fx={"up", "shake"}, dur=1.3),
        beat(ROAD, [L(SHI, S_BIKKURI), Rt(KO, K_ME)], 1, "ミャ……", se=[MEOW], fx={"zoom"}),
        beat(ROAD, [M(SHI, S_BIKKURI)], 0, "こ、子猫！？", se=[(0.0, "anime_broly_dedeen", -6)], fx={"up", "rays", "shake"}, col="yellow"),
        beat(ROAD, [L(SHI, S_N), Rt(KO, K_ME)], 1, "（じーっ）", se=[(0.0, "freeze_kochiin", -6)], dur=1.4),
        beat(ROAD, [L(SHI, S_KOMARU), Rt(KO, K_ME)], 0, "いや、わしは市長だ\nこれから公務が……", se=[(0.0, "hatena_mono_tilt", -6)]),
        beat(ROAD, [L(SHI, S_KOMARU), Rt(KO, K_N)], 1, "ミャ〜〜ン", se=[MEOW, (0.4, "sit_cute_chokon", -4)], fx={"zoom"}),
        beat(ROAD, [M(SHI, S_SHAKKI)], 0, "放っておけるかーっ！！", se=[(0.0, "game_smash_challenger", -5), (0.0, "explosion_dokaan", -10)],
             fx={"up", "rays", "hype", "shake"}, col="red"),
        beat(ROAD, [M(SHI, "walk_approaching_orange_cat")], 0, "保護！！", se=[(0.0, "run_away_pyuun", -16)],   # 12/21 耳障り → 小さく・やわらかい音に
             fx={"whip"}, dur=1.1, col="yellow"),
    ]
    # ---- 2. 市役所（再現） ----
    bs += [
        beat(YAKUSHO, [L(HISHO, H_TYPE), Rt(SHI, S_DOYA)], 1, "おはよう！", se=[(0.0, "store_famima_entry_chime_arrive_welcome", -10)],
             fx={"flash"}, place="市役所"),
        beat(YAKUSHO, [L(HISHO, "peek_what_happen_cat"), Rt(SHI, S_DOYA)], 0, "市長、その胸もとの\nモフモフは……？", se=[(0.0, "idea_newtype_01", -6)]),
        beat(YAKUSHO, [L(HISHO, "peek_what_happen_cat"), Rt(KO, K_ME)], 1, "ミャ", se=[MEOW], dur=1.0),
        beat(YAKUSHO, [M(HISHO, "surprise_big_pupils_cat")], 0, "子猫ーーー！？", se=[(0.0, "game_mgs_alert", -6)],
             fx={"up", "shake", "rays"}, col="yellow"),
        beat(YAKUSHO, [L(HISHO, H_N), Rt(SHI, S_N)], 1, "保護したんだ\n里親を探そうと思う", se=[(0.0, "pinpon_notice", -8)]),
        beat(YAKUSHO, [L(HISHO, H_N), Rt(SHI, S_N)], 0, "では SNS で\n募集しましょう", se=[(0.0, "click_tap_select_button", -6)]),
        beat(YAKUSHO, [L(HISHO, H_N), Rt(SHI, S_DOYA)], 1, "よし、投稿！", se=[(0.0, "switch_press", -4), (0.25, "button_22", -6)],
             fx={"zoom"}),
        beat(PHONE, [], None, "子猫を保護しました\n里親を募集します", se=[(0.0, "game_aceattorney_evidence_added", -6)], fx={"whip", "big"},
             col="white", dur=1.8),
    ]
    # ---- 3. SNS 爆発 ----
    likes = [("100いいね", 1.0, "pi"), ("1000いいね", 1.0, "pikon_boot"), ("1万いいね", 1.1, "coin_chariin"), ("2万いいね", 1.0, "game_coin_get_money_gain_happy")]
    for t, d, s in likes:
        bs.append(beat(SNS, [], None, t, se=renda(s, 3, 0.1, 0, -7, cut=0.18), fx={"big", "punch", "hype"}, dur=d, col="yellow"))
    bs += [
        beat(SNS, [M(A, "scream_phone_orange_cat")], None, "4万いいね！！！", se=PARIN + [(0.5, "explosion_chudoon", -6), (0.6, "cheer_applause", -10)],
             fx={"big", "rays", "hype", "shake"}, dur=2.0, col="red"),
        beat(TV, [M(ANA, ANC)], 0, "投稿は数時間で\n4万いいねを超えました", se=[(0.0, "pinpoon_correct", -8)], fx={"whip"}, place="ニュース"),
        beat(PHONE, [M(A, "film_phone_orange_white_cats")], 0, "市長に懐きすぎでは？", se=[(0.0, "cursor_move_01", -6)], fx={"whip"}),
        beat(PHONE, [M(Bm, "laugh_laughing_dog")], 0, "もう完全に市長の猫", se=[(0.0, "pikoon_retro", -6)], fx={"whip"}),
        beat(PHONE, [M(C, "yell_orange_fat_cat")], 0, "里親、市長でよくない？", se=[(0.0, "button_09", -6)], fx={"whip"}),
        beat(PHONE, [M(A, "dance_edm_cat")], 0, "市長が飼えーーー！！", se=renda("pikon", 5, 0.09, 0, -6, cut=0.12) + [(0.5, "air_horn", -10)],
             fx={"whip", "hype"}, col="yellow"),
        beat(SNS, [L(A, "dance_edm_cat"), M(Bm, "dance_cute_dog"), Rt(C, "dance_wop_cat")], None, "（市長が飼え！市長が飼え！）",
             se=renda("taiko_don", 6, 0.28, 0, -6), fx={"hype", "zoom"}, dur=2.0),
    ]
    # ---- 3.5 里親さんの面接（ここからは創作） ----
    bs += [
        beat(OFFICE, [L(HISHO, H_N), Rt(SHI, S_N)], 0, "市長、里親の希望が\nたくさん来ています！", se=[(0.0, "bell_ring", -8)], fx={"flash"}, place="市長室（想像）"),
        beat(OFFICE, [M(SHI, S_SHAKKI)], 0, "よし、面接だ！", se=[(0.0, "game_monhun_quest_start", -6)], fx={"up", "rays"}, col="yellow"),
        beat(OFFICE, [L("希望者1", "rizz_cat_rizz"), Rt(SHI, S_N)], 0, "毎日ちゅ〜るを\n10本あげます", se=[(0.0, "quiz_question_01", -6)], fx={"whip"}),
        beat(OFFICE, [L("希望者1", "rizz_cat_rizz"), Rt(SHI, S_SHAKKI)], 1, "多すぎる！！", se=[(0.0, "buzzer_wrong", -4), (0.05, "tsukkomi_bishi", -4)], fx={"shake"}, col="red"),
        beat(OFFICE, [L("希望者2", "dance_three_kittens"), Rt(SHI, S_N)], 0, "うちには\n猫が15匹います", se=[(0.0, "quiz_question_02", -6)], fx={"whip"}),
        beat(OFFICE, [L("希望者2", "dance_three_kittens"), Rt(SHI, S_SHAKKI)], 1, "多すぎる！！", se=[(0.0, "game_smash_homerun_bat", -6)], fx={"shake"}, col="red"),
        beat(OFFICE, [L("希望者3", "flip_emo_cat_hair"), Rt(SHI, S_N)], 0, "毎日、市長室まで\n会いに来ます", se=[(0.0, "quiz_den", -6)], fx={"whip"}),
        beat(OFFICE, [L("希望者3", "flip_emo_cat_hair"), Rt(SHI, S_SHAKKI)], 1, "それは里親ではない！！", se=[(0.0, "game_minecraft_anvil", -6), (0.05, "tsukkomi_bashi", -6)],
             fx={"shake"}, col="red"),
        beat(OFFICE, [L(HISHO, "glare_disgusted_cat"), Rt(SHI, S_KOMARU)], 0, "市長……\n全員落としてません？", se=[(0.0, "gugi", -6)]),
        beat(OFFICE, [M(SHI, S_KOMARU)], 0, "い、いや、たまたまだ", se=[(0.0, "deflate_hyororo", -6)], fx={"up"}),
        beat(OFFICE, [L(HISHO, "glare_disgusted_cat"), Rt(KO, K_N)], 1, "ミャ", se=[MEOW], dur=1.0),
        beat(OFFICE, [M(HISHO, "glare_disgusted_cat")], 0, "（この人、手放す気ないな）", se=[(0.0, "rumble_gogogo", -8)], fx={"up", "dark"}),
    ]
    # ---- 3.6 会議に乱入（創作） ----
    bs += [
        beat(VET, [L("部長", "work_dog_staring_computer"), Rt(SHI, S_N)], 0, "では、来年度の予算ですが……", se=[(0.0, "page_turn_01", -4)], fx={"flash"}, place="会議室（想像）"),
        beat(VET, [L("部長", "work_dog_staring_computer"), Rt(KO, K_N)], 1, "ミャ〜", se=[MEOW, (0.1, "dash_super_fast", -10)], fx={"whip"}),
        beat(VET, [M("部長", "surprise_big_pupils_cat")], 0, "資料の上に子猫が！？", se=[(0.0, "anime_yugioh_summon_powerful_appearance", -6)],
             fx={"up", "rays", "shake"}, col="yellow"),
        beat(VET, [L(SHI, S_DERE), Rt(KO, K_N)], 0, "あらあら〜\nどうしたの〜", se=[(0.0, "chirin", -6)], fx={"hype", "zoom"}),
        beat(VET, [L("部長", "blank_black_cat_zoning_out"), Rt(SHI, S_DERE)], 0, "市長……会議中です", se=[(0.0, "chin_bell_failure_sad_ending", -6)]),
        beat(VET, [M(SHI, S_SHAKKI)], 0, "これも大事な公務だ！", se=[(0.0, "game_aceattorney_desk_slam", -2), (0.1, "explosion_baan", -10)],
             fx={"up", "rays", "shake"}, col="red"),
        beat(VET, [L("部長", "blank_black_cat_zoning_out"), M(HISHO, "blank_black_cat_zoning_out"), Rt(KO, K_JOY)], 2, "ミャミャ〜♪",
             se=[MEOW, (0.2, "tereterere", -8)], fx={"zoom"}, dur=1.6),
    ]
    # ---- 4. デレデレ（創作） ----
    bs += [
        beat(OFFICE, [L(SHI, S_KOMARU), Rt(KO, K_N)], 0, "こら、書類の上に\n乗るんじゃない", se=[(0.0, "card_place", -4)], fx={"flash"}, place="市長室（想像）"),
        beat(OFFICE, [L(SHI, S_KOMARU), Rt(KO, K_ME)], 1, "（じーーーっ）", se=[(0.0, "vibraslap", -8), (0.5, "tear_drop", -6)], fx={"zoom"}),
        beat(OFFICE, [M(SHI, S_DERE)], 0, "……かわいいでちゅね〜", se=[(0.0, "shine_kiraan_maou", -6), (0.3, "sparkle_kirakira_01", -8)],
             fx={"up", "hype"}, col="red"),
        beat(OFFICE, [L(HISHO, "peek_what_happen_cat"), Rt(SHI, S_DERE)], 0, "市長、声が\n赤ちゃん言葉に……", se=CONAN),
        beat(OFFICE, [L(HISHO, "peek_what_happen_cat"), Rt(SHI, S_SHAKKI)], 1, "言ってない！！", se=[(0.0, "game_aceattorney_desk_slam_02", -3)],
             fx={"shake", "punch"}, col="yellow"),
        beat(OFFICE, [L(HISHO, "peek_what_happen_cat"), Rt(KO, K_N)], 1, "ミャ〜♡", se=[MEOW], dur=1.0),
        beat(OFFICE, [M(SHI, S_DERE)], 0, "……言ったかもしれない", se=[(0.0, "chiin_01", -6)], fx={"up"}),
    ]
    # ---- 5. 記者会見（事実：12/18） ----
    bs += [
        beat(TV, [M(ANA, ANC)], 0, "12月18日、市長は\n報道陣の取材に答えました", se=[(0.0, "xylophone_transition", -8)], fx={"flash"}, place="ニュース 12月18日"),
        beat(PRESS, [M(KISHA, "call_customer_service_cat")], None, "", se=renda("game_switch_snap", 8, 0.08, 0, -6, cut=0.1), fx={"flash", "zoom"},
             dur=1.0, place="取材"),
        beat(PRESS, [L(KISHA, "call_customer_service_cat"), Rt(SHI, S_N)], 0, "市長！\n子猫はどうするんですか！？", se=[(0.0, "question_hatena_maou", -6)]),
        beat(PRESS, [M(SHI, S_N)], 0, "", se=[(0.0, "drumroll", -8)], fx={"zoom"}, dur=1.5),
        beat(PRESS, [M(SHI, S_KOMARU)], 0, "「もう家族会議です。\nいまは悩み中です」", se=[(0.0, "tv_professional_poon", -6, None, 0.6)], fx={"up", "zoom"}, dur=2.4),
        beat(PRESS, [L(KISHA, "surprise_big_pupils_cat"), Rt(SHI, S_KOMARU)], 0, "家族会議ーー！？", se=[(0.0, "voice_uuwaa", -8), (0.1, "cymbal_light_maou", -8)],
             fx={"shake", "rays"}, col="yellow"),
        beat(TV, [M(ANA, ANC)], 0, "市長は、保健所などの\n受け皿が足りないことにも", se=[(0.0, "pa", -8)], place="ニュース"),
        beat(TV, [M(ANA, ANC)], 0, "ふれていました", se=[(0.0, "button_17", -8)], dur=1.3),
    ]
    # ---- 6. 家族会議（創作） ----
    bs += [
        beat(HOME, [], None, "家族会議", se=[(0.0, "game_smash_ready_go", -6), (0.0, "gong_match_start", -8)], fx={"big", "flash", "rays"}, dur=1.6,
             col="yellow", place="市長の家（想像）"),
        beat(HOME, [L("家族", "meow_ragdoll_chubby_cat"), Rt(SHI, S_N)], 1, "ただいま……\nちょっと話がある", se=[(0.0, "kon", -4)]),
        beat(HOME, [L("家族", "glare_disgusted_cat"), Rt(SHI, S_N)], 0, "SNS、見たけど", se=[(0.0, "thinking_time", -8)], fx={"zoom"}),
        beat(HOME, [L("家族", "glare_disgusted_cat"), Rt(SHI, S_BIKKURI)], 1, "ギクッ", se=[(0.0, "hit_dogo_maou", -4)], fx={"shake"}, dur=1.0, col="yellow"),
        beat(HOME, [L("家族", "meow_ragdoll_chubby_cat"), Rt(SHI, S_KOMARU)], 0, "誰がお世話するの？", se=[(0.0, "game_aceattorney_ping", -4)]),
        beat(HOME, [M(SHI, S_SHAKKI)], 0, "わしがするーーー！", se=[(0.0, "power_up", -6), (0.2, "taiko_dodon_02", -6)], fx={"up", "rays", "hype"}, col="red"),
        beat(HOME, [L("家族", "meow_ragdoll_chubby_cat"), Rt(SHI, S_SHAKKI)], 0, "公務は？", se=[(0.0, "kaan", -6)], fx={"punch"}, dur=1.0),
        beat(HOME, [M(SHI, S_KOMARU)], 0, "…………", se=[(0.0, "game_dq_miss", -6)], fx={"up"}, dur=1.0),
        beat(HOME, [L("家族", "meow_ragdoll_chubby_cat"), Rt(KO, K_ME)], 1, "ミャ", se=[MEOW], fx={"flash"}, dur=1.0),
        beat(HOME, [M("家族", "happy_hamster_open_arms")], 0, "かわいいーーー！！", se=renda("game_mario_1up", 3, 0.14, 0, -8, cut=0.3) + [(0.5, "shine_kiraan_maou", -8)],
             fx={"up", "rays", "hype", "shake"}, col="yellow"),
        beat(HOME, [L(SHI, S_BIKKURI), Rt("家族", "happy_hamster_open_arms")], 0, "家族も落ちたーー！！", se=renda("taiko_dodon_01", 2, 0.4, 0, -4),
             fx={"shake", "zoom"}, col="red"),
    ]
    # ---- 7. 結論（事実：12/20） ----
    bs += [
        beat(NIGHT, [M(SHI, S_N)], 0, "決めた……", se=renda("snare_maou", 8, 0.07, 0, -10, cut=0.1), fx={"zoom", "flash"}, dur=1.6, place="そして"),
        beat(NIGHT, [M(SHI, S_SHAKKI)], 0, "この子は……！", se=[(0.0, "shakiin_01", -4)], fx={"up", "rays"}, dur=1.4),
        beat(NIGHT, [M(SHI, S_SHAKKI)], 0, "うちの子にする！！", se=[(0.0, "game_dq_level_up", -4), (0.3, "explosion_bokaan", -10)],
             fx={"up", "rays", "hype", "shake"}, col="red", dur=1.8),
        beat(NIGHT, [L(HISHO, "joy_happy_happy_happy_cat"), M("家族", "dance_edm_cat"), Rt(KISHA, "dance_happy_banana_cat")], None,
             "（おめでとーーー！！）", se=[(0.0, "bravo_applause", -8), (0.1, "cheer_applause", -10)], fx={"hype", "zoom"}, dur=1.8, col="yellow"),
        beat(TV, [M(ANA, ANC)], 0, "12月20日、市長は\n子猫を家族に迎えると発表", se=[(0.0, "short_start_chirin", -8)], fx={"flash"}, place="ニュース 12月20日"),
        beat(TV, [], None, "名前は\n「ニャアちゃん」", se=[(0.0, "fanfare_pararappara", -6)], fx={"big", "rays", "flash"}, col="yellow", dur=2.0),
        beat(OFFICE, [L(SHI, S_DERE), Rt(KO, K_JOY)], 1, "ミャ〜〜♡", se=[MEOW, (0.3, "jingle_bell_maou", -8)], fx={"flash", "hype", "zoom"}, place="（想像）"),
        beat(OFFICE, [L(SHI, S_DERE), Rt(KO, K_N)], 0, "一緒に暮らそうな", se=[(0.0, "chan_light_high", -8)], fx={"zoom"}),
        beat(TV, [M(ANA, ANC)], 0, "保護された猫を\n家族に迎えるという選択肢も", se=[(0.0, "pinpon_notice", -10)], place="ニュース"),
        beat(OFFICE, [], None, "ニャアちゃん、\n幸せにな！", se=[(0.0, "anime_shinchan_taraan", -6)], fx={"big", "rays", "flash"}, col="yellow", dur=2.6),
    ]
    return bs


if __name__ == "__main__":
    bs = cuts()
    out = os.path.join(D.HERE, "out", "dopa_01_shichou.mp4")
    D.run(bs, out, bgm=BGM, bgm_gain=-17, preview=os.path.join(D.HERE, "out", "dopa_01_preview") if "--preview" in sys.argv else None)
