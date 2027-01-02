"""自堕落シリーズ #30：30代独身男、串カツ田中でチンチロハイボールを振りまくる（12/1 ユーザー指定）。約5分半。

python3 catmeme/jidaraku_30_kushikatsu.py → out/jidaraku_30_kushikatsu.mp4
- 12/1 ユーザー指定：チンチロハイボールを振りまくる・ゾロ目も引くがハズレも引きまくる・メガハイボールを飲みまくってベロンベロン・
  紅ショウガ串がうますぎる・ポテサラがすごい・ほかはおすすめや口コミを参考に・作りは競馬（#29）と同じ
- チンチロのルール（ホットペッパーの各店ドリンクページ・12/1 調べ）：ハイボール・酎ハイ・サワーでサイコロ2個。
  ゾロ目＝無料、偶数＝半額、奇数＝倍量・倍額（＝メガ）、ピンゾロ＝メガが無料。店によって違うことがあるので概要欄に注意書き
- 口コミ・おすすめ：ソース二度漬け禁止・ソースはさらっとしていてキャベツですくってかける・名物の紅しょうが串・定番5本盛り
- 12/1 ユーザー指定：サイコロの目が出る所（ジャン）・半額やゾロ目（パラララッパラー）に SE。奇数（メガ）はチーン
- 12/1 ユーザー指定：店内では BGM を少し聞こえるように（-14 → -9）
- 作り：jidaraku.STYLE = "ref2"（#29 府中と同じ）。家と道は新しい家（home2）
- 写真（backgrounds/jidaraku/30_kushikatsu）：kt01_front 店の外・kt02_inside 店内のテーブル／
  f_dice サイコロ・f_highball ハイボール・f_mega メガハイボール・f_moriawase 串の盛り合わせ・f_benishoga 紅しょうが串・
  f_potesara ポテサラ・f_nikusui 肉吸い（12/1 キャベツの代わり）・f_sauce ソース。12/1 届いた：盛り合わせ・紅しょうが串・ポテサラ・肉吸い・メガ。届くまでは STANDIN で仮の背景
"""
import os

import cuts_04_leak as L
import jidaraku as J

J.STYLE = "ref2"
D = os.path.join(J.HERE, "backgrounds", "jidaraku", "30_kushikatsu")
J.BGS.insert(0, D)
J.BGS.insert(0, os.path.join(J.HERE, "backgrounds", "jidaraku", "home2"))
J.BGS += [os.path.join(J.HERE, "backgrounds", d) for d in sorted(os.listdir(os.path.join(J.HERE, "backgrounds")))
          if os.path.isdir(os.path.join(J.HERE, "backgrounds", d)) and d != "jidaraku"]
J.BGS += [os.path.join(J.HERE, "backgrounds", "jidaraku")]
ROOM, NIGHT, MORNING = "h03_room_evening", "h04_room_night", "h02_room_morning"
GENKAN, EVE = "h06_genkan", "h08_street_evening"
FRONT, INSIDE = "kt01_front", "kt02_inside"
# J.STANDIN.update({FRONT: "bg13_izakaya", INSIDE: "bg13_izakaya"})
DICE, HB, MEGA, MORI, BENI, POTE, NIKU, SAUCE = ("f_dice", "f_highball", "f_mega", "f_moriawase", "f_benishoga", "f_potesara",
                                                 "f_nikusui", "f_sauce")
J.SPOTS.update({
    "h03_room_evening": [(930, 790, 430), (1430, 700, 380), (640, 900, 400)],
    "h04_room_night": [(930, 790, 430), (1430, 700, 380), (640, 900, 400)],
    "h02_room_morning": [(930, 790, 430), (1430, 700, 380), (640, 900, 400)],
    "h06_genkan": [(960, 920, 470), (760, 930, 440)],
    "h08_street_evening": [(960, 880, 430), (760, 830, 380), (1160, 860, 400)],
    FRONT: [(960, 880, 430), (640, 880, 410), (1300, 860, 400)],
    INSIDE: [(960, 860, 430), (600, 880, 410), (1320, 850, 400)],
})
J.HOLD = 3
J.LOOPS = 1
J.SUB_SEC = (2.4, 3.1)
LOFI = os.path.join(L.BGM, "2_23_AM.mp3")
HIRU = os.path.join(L.BGM, "昼下がり気分.mp3")
PASTEL = os.path.join(L.BGM, "パステルハウス.mp3")
NANDE = os.path.join(L.BGM, "なんでしょう？.mp3")
JITAKU = os.path.join(L.BGM, "自宅にて.mp3")
GOKU = {"f": "drink_gulp_gokugoku_thirsty_chug", "gain": -4}
DON = {"f": "don_hit", "gain": -4}
ME = {"f": "jan", "gain": -4}                              # 12/1 ユーザー指定：サイコロの目が出る所
WIN = {"f": "fanfare_pararappara", "gain": -4}             # 半額・ゾロ目はパラララッパラー
LOSE = {"f": "chin_bell_failure_sad_ending", "gain": -4}   # 奇数（メガ）はチーン
KIRA = {"f": "shine_kiraan_maou", "gain": -6}


def cuts():
    def s(*a, **k):
        auto = "dur" not in k
        c = J.line(*a, **k)
        c["auto"] = auto
        return c
    return [
        # ---- 金曜の夕方 ----
        s(ROOM, "stare_lying_tabby_cat", "30代男、独身。", bgm={"file": LOFI, "gain": -14}),
        s(ROOM, "sleepy_sleepy_cat", "彼女なし。"),
        s(ROOM, "smug_squint_bicolor_cat", "貯金は、そこそこ。"),
        s(ROOM, "talk_orange_white_sitting_cat", "今日は金曜日。"),
        s(ROOM, None, "今夜の予定は……"),
        s(ROOM, "surprise_big_pupils_cat", "{r}串カツ田中。", se=DON),
        s(ROOM, "read_book_orange_kitten", "目的は、串カツではない。"),
        s(ROOM, "flip_emo_cat_hair", "いや、串カツも食べる。"),
        s(ROOM, "rizz_cat_rizz", "でも本当の目的は、"),
        s(ROOM, "showoff_gojo_cosplay_cat", "チンチロハイボールである。"),
        s(ROOM, "talk_orange_white_sitting_cat", "サイコロを2個振って、"),
        s(ROOM, "money_counting_cream_cat", "ゾロ目なら、ハイボールが無料。"),
        s(ROOM, "stare_aloha_gray_cat", "偶数なら、半額。"),
        s(ROOM, "huh_huh_cat", "奇数なら、倍の量で倍の値段。"),
        s(ROOM, "think_bike_front_seat_cat", "つまり、これはギャンブルである。"),
        s(ROOM, "angry_shooting_cat", "{r}先週の府中の借りを、ここで返す。"),
        s(GENKAN, "leave_cat_leaves_home", "財布とやる気を握りしめて、出発します。"),
        # ---- 店へ ----
        s(EVE, "walk_approaching_orange_cat", "駅前の商店街。", bgm={"file": HIRU, "gain": -14, "fade": 0.8}),
        s(EVE, "peek_what_happen_cat", "見えてきた、あの看板。"),
        s(FRONT, "excited_hodomoe_city_cat", "着きました。串カツ田中。"),
        s(FRONT, "stare_big_eyes_tabby_kitten", "金曜の夜は、もう満席に近い。"),
        s(FRONT, "dance_three_kittens", "ひとり席が、ひとつだけ空いていた。"),
        s(FRONT, "rizz_cat_rizz", "{r}今日はツイている。"),
        # ---- 注文 ----
        s(INSIDE, "work_typing_cat", "席に座って、メニューを開く。", bgm={"file": PASTEL, "gain": -9, "fade": 0.8}),
        s(INSIDE, "read_book_orange_kitten", "まずは定番の5本盛り。", item=MORI),
        s(INSIDE, "stare_interviewer_cat", "そして、口コミで評判のポテサラ。", item=POTE),
        s(INSIDE, "call_customer_service_cat", "最後に、名物の紅しょうが串。", item=BENI),
        s(INSIDE, "talk_orange_white_sitting_cat", "ドリンクは、もちろん、"),
        s(INSIDE, "angry_aiming_cat", "チンチロハイボールで。"),
        s(INSIDE, "stare_standing_marmot", "店員さんが、サイコロを持ってくる。", item=DICE),
        # ---- 1投目 ----
        s(INSIDE, "think_chin_paw_orange_cat", "最初の1投目。", item=DICE),
        s(INSIDE, "flip_emo_cat_hair", "肩の力を抜いて……"),
        J.black("コロコロ……", dur=1.8, se=("don_hit", -6)),
        s(INSIDE, "surprise_big_pupils_cat", "2と4。", item=DICE, se=ME),
        s(INSIDE, "dance_happy_banana_cat", "偶数。半額。", item=HB, se=WIN),
        s(INSIDE, "smug_squint_bicolor_cat", "まずまずの滑り出しだ。", item=HB),
        s(INSIDE, "eat_pop_cat", "まずは一口。", item=HB, se=GOKU),
        s(INSIDE, "realize_wet_cat_stare", "…うまい。", item=HB),
        # ---- 串カツ ----
        s(INSIDE, "stare_big_eyes_tabby_kitten", "串カツが来た。", item=MORI),
        s(INSIDE, "read_book_orange_kitten", "ソースの二度漬けは、禁止。", item=SAUCE),
        s(INSIDE, "flip_emo_cat_hair", "これが大人のマナーだ。", item=SAUCE),
        s(INSIDE, "eat_crunchy_cat_luna", "串カツをソースにくぐらせて……", item=MORI),
        s(INSIDE, "surprise_big_pupils_cat", "サクッ。", item=MORI),
        s(INSIDE, "dance_tabby_standing_cat", "衣が軽い。何本でもいける。", item=MORI),
        s(INSIDE, "eat_chips_cat", "そして、ポテサラ。", item=POTE),
        s(INSIDE, "stare_aloha_gray_cat", "見た目は、普通のポテサラ。", item=POTE),
        s(INSIDE, None, "……"),
        s(INSIDE, "scream_standing_marmot", "{r}ポテサラは、すごい。", item=POTE, se=DON),
        s(INSIDE, "talk_orange_white_sitting_cat", "ごろっとしたじゃがいもに、味玉まで。", item=POTE),
        s(INSIDE, "meow_gray_white_kitten", "ハイボールが止まらない。", item=HB),
        s(INSIDE, "eat_pop_cat", "そして、紅しょうが串。", item=BENI),
        s(INSIDE, "huh_goat_talks_to_huh_cat", "紅しょうがを、揚げる？", item=BENI),
        s(INSIDE, "eat_crunchy_cat_luna", "ひと口。", item=BENI),
        J.black("……", dur=1.6),
        J.crowd(INSIDE, "紅しょうが串、うますぎる。", dur=3.0),
        J.crowd(INSIDE, "サクッと揚がって、", dur=2.4),
        J.crowd(INSIDE, "中はじゅわっと酸っぱい。", dur=2.6),
        s(INSIDE, "rizz_cat_rizz", "追加で2本。", item=BENI),
        s(INSIDE, "talk_orange_white_sitting_cat", "ポテサラと紅しょうが串を、", item=POTE),
        s(INSIDE, "flip_emo_cat_hair", "交互に食べる。これが正解。", item=BENI),
        # ---- 振りまくる ----
        s(INSIDE, "mock_swinging_cat", "ハイボールが空いた。", bgm={"file": NANDE, "gain": -9, "fade": 0.8}),
        s(INSIDE, "angry_shooting_cat", "もちろん、もう一回振る。", item=DICE),
        J.black("コロコロ……", dur=1.6, se=("don_hit", -6)),
        s(INSIDE, "confused_i_dont_know_cat", "3と6。", item=DICE, se=ME),
        s(INSIDE, "huh_huh_cat", "奇数。", item=DICE, se=LOSE),
        s(INSIDE, "stare_standing_marmot", "倍の量で、倍の値段。", item=MEGA),
        s(INSIDE, "surprise_big_pupils_cat", "メガハイボールが来た。", item=MEGA),
        s(INSIDE, "flip_emo_cat_hair", "でもこれは、ハズレじゃない。", item=MEGA),
        s(INSIDE, "rizz_cat_rizz", "{r}量が増えたので、実質当たりである。", item=MEGA),
        s(INSIDE, "eat_pop_cat", "ゴクゴク。", item=MEGA, se=GOKU),
        s(INSIDE, "angry_aiming_cat", "次こそ、ゾロ目。", item=DICE),
        J.black("コロコロ……", dur=1.6, se=("don_hit", -6)),
        s(INSIDE, "sad_black_dog", "1と4。奇数。", item=MEGA, se=[ME, LOSE]),
        s(INSIDE, "sad_looking_away_tabby", "またメガ。", item=MEGA),
        J.black("コロコロ……", dur=1.4, se=("don_hit", -6)),
        s(INSIDE, "despair_dramatic_kitten", "5と2。奇数。", item=MEGA, se=[ME, LOSE]),
        s(INSIDE, "weird_meowing_cat", "{r}またメガ。", item=MEGA, se=LOSE),
        s(INSIDE, "peek_what_happen_cat", "となりのテーブルから、歓声。"),
        s(INSIDE, "stare_standing_marmot", "大学生グループが、ゾロ目を出した。", se={"f": "fanfare_pararappara", "gain": -14}),
        s(INSIDE, "glare_disgusted_cat", "……うらやましくなんか、ない。"),
        s(INSIDE, "think_bike_front_seat_cat", "おかしい。", item=DICE),
        s(INSIDE, "talk_orange_white_sitting_cat", "確率的には、そろそろ来るはず。", item=DICE),
        s(INSIDE, "angry_shooting_cat", "ここでやめたら、負けだ。", item=DICE),
        J.black("コロコロ……", dur=2.0, se=("don_hit", -4)),
        s(INSIDE, "stare_big_eyes_tabby_kitten", "3と3。", item=DICE, se=ME),
        J.black("……", dur=1.4),
        J.crowd(INSIDE, "ゾロ目。", dur=3.0, se=[WIN, {"f": "cheer_applause", "gain": -8}]),
        J.crowd(INSIDE, "ハイボール、無料。", dur=2.6, se=KIRA),
        J.crowd(INSIDE, "これが実力なんです。", dur=2.4),
        s(INSIDE, "showoff_gojo_cosplay_cat", "今日の私は、無敵である。", item=HB),
        s(INSIDE, "dance_trending_cat", "無料のハイボールは、どうしてこんなにおいしいのか。", item=HB),
        # ---- ベロンベロン ----
        s(INSIDE, "money_counting_cream_cat", "気づけば、テーブルの伝票が長い。", bgm={"file": PASTEL, "gain": -9, "fade": 0.8}),
        s(INSIDE, "confused_i_dont_know_cat", "ハイボール、何杯目だっけ。", item=MEGA),
        s(INSIDE, "dance_cute_dog", "指で数えると、7杯。", item=MEGA),
        s(INSIDE, "stare_tabby_wide_eyes_cat", "そのうち、メガが5杯。", item=MEGA),
        s(INSIDE, "blank_black_cat_zoning_out", "{r}ゾロ目は、1回だけ。"),
        s(INSIDE, "spin_spinning_cat", "店がちょっと回っている。"),
        s(INSIDE, "dance_wop_cat", "店員さんの声が、遠い。"),
        s(INSIDE, "laugh_laughing_dog", "なにを見ても、おもしろい。"),
        s(INSIDE, "eat_crunchy_cat_luna", "紅しょうが串を、もう1本。", item=BENI),
        s(INSIDE, "dance_koto_nai_cat", "やっぱり、うますぎる。", item=BENI),
        s(INSIDE, "talk_orange_white_sitting_cat", "締めは、肉吸い。", item=NIKU),
        s(INSIDE, "read_book_orange_kitten", "肉うどんの、うどん抜き。", item=NIKU),
        s(INSIDE, "huh_huh_cat", "それはもう、ただの肉では？", item=NIKU),
        s(INSIDE, "eat_crunchy_cat_luna", "だしを、ひと口。", item=NIKU),
        s(INSIDE, "realize_wet_cat_stare", "…酔った胃に、しみる。", item=NIKU),
        s(INSIDE, "dance_three_kittens", "とろっとした豆腐と、甘い牛肉。", item=NIKU),
        s(INSIDE, "sleepy_sleepy_cat", "お会計。"),
        s(INSIDE, "money_counting_orange_cat", "ハイボール代だけで、半分以上。"),
        s(INSIDE, "talk_orange_white_sitting_cat", "チンチロで得をしたのか、"),
        s(INSIDE, "huh_huh_cat", "損をしたのか、"),
        s(INSIDE, "slack_nail_filing_cat", "もう、計算する頭が残っていない。"),
        # ---- 帰り道と翌朝 ----
        s(EVE, "walk_white_duck", "千鳥足で、帰り道。", bgm={"file": JITAKU, "gain": -12, "fade": 1.0}),
        s(EVE, "snore_snoring_dog", "夜風が、気持ちいい。"),
        s(EVE, "dance_tabby_standing_cat", "鼻歌が、止まらない。"),
        s(NIGHT, "sleep_sleeping_cat", "家に着いて、服のまま、布団へ。"),
        s(MORNING, "sad_black_dog", "翌朝。"),
        s(MORNING, "despair_dramatic_kitten", "頭が、痛い。"),
        s(MORNING, "stare_lying_tabby_cat", "水を飲んで、天井を見る。"),
        s(MORNING, "talk_orange_white_sitting_cat", "昨日、何をしたかと言われたら、"),
        s(MORNING, "read_book_orange_kitten", "串カツを食べて、"),
        s(MORNING, "eat_pop_cat", "サイコロを振って、"),
        s(MORNING, "stare_standing_marmot", "メガを飲んだだけ。"),
        s(MORNING, "realize_wet_cat_stare", "特別なことは、何もしてない。"),
        s(MORNING, "sleepy_old_memories_cat", "でも、紅しょうが串の味だけは、"),
        s(MORNING, "flip_emo_cat_hair", "はっきり覚えている。"),
        s(MORNING, "angry_aiming_cat", "{r}次こそ、ピンゾロを出す。"),
        s(MORNING, "calm_black_face_sheep", "こういう金曜日も、"),
        s(MORNING, "excited_hodomoe_city_cat", "悪くないなと思う。", dur=3.6),
        J.end_card(),
    ]


def place(cs):
    J.auto_tempo(cs)
    return cs


if __name__ == "__main__":
    cs = place(cuts())
    if os.environ.get("LEN"):
        print(len(cs), round(sum(c["dur"] for c in cs), 1))
    else:
        J.run(cs, os.path.join(J.HERE, "out", "jidaraku_30_kushikatsu.mp4"), os.path.join(J.HERE, "out", "jidaraku_30_kushikatsu_preview"))
