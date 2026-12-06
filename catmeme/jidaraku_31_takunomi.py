"""自堕落シリーズ #31：30代独身男、スーパーのつまみと日本酒で宅飲み豪遊（12/6 ユーザー指定）。約5分半。

python3 catmeme/jidaraku_31_takunomi.py → out/jidaraku_31_takunomi.mp4
- 12/6 ユーザー指定：日曜日、夕方までぐうたら寝ていた → スーパーでつまみと酒を調達 →
  刺身／鶏皮の湯引き ネギ散らし ポン酢／カモ肉の炙り → 飲みすぎて深夜3時に起きて片付けだけしてまた寝る →
  歯みがきだけはできた。エライ俺。4時間後の俺は出勤がんばれよ
- 12/6 ユーザー追加：鶏皮「まず言いたい。安くない？焼いても茹でても美味い…欠点あるのか？」・合鴨ロース「炙ってブラックペッパー、ネギを散らして神の一品」・
  刺身「値引きされた割合に反比例して満足感が向上…この定理に誰か名前を付けてほしい」
- 作り：jidaraku.STYLE = "ref2"（#29 府中・#30 串カツと同じ）。家と道は新しい家（home2）
- 写真（backgrounds/jidaraku/31_takunomi）：sm01_front スーパーの外（夕方）・sm02_fish 鮮魚売り場・sm03_sake 酒売り場／
  f_sashimi 刺身・f_torikawa 鶏皮の湯引き（ネギ・ポン酢）・f_kamo カモ肉の炙り・f_sake 日本酒の瓶・f_glass おちょこに注いだ日本酒・
  f_table つまみを並べた机。届くまでは STANDIN で仮の背景
"""
import os

import cuts_04_leak as L
import jidaraku as J

J.STYLE = "ref2"
D = os.path.join(J.HERE, "backgrounds", "jidaraku", "31_takunomi")
J.BGS.insert(0, D)
J.BGS.insert(0, os.path.join(J.HERE, "backgrounds", "jidaraku", "home2"))
J.BGS += [os.path.join(J.HERE, "backgrounds", d) for d in sorted(os.listdir(os.path.join(J.HERE, "backgrounds")))
          if os.path.isdir(os.path.join(J.HERE, "backgrounds", d)) and d != "jidaraku"]
J.BGS += [os.path.join(J.HERE, "backgrounds", "jidaraku")]
DAY, ROOM, NIGHT, MORNING, MESSY = "h01_room_day", "h03_room_evening", "h04_room_night", "h02_room_morning", "h05_room_messy"
GENKAN, EVE = "h06_genkan", "h08_street_evening"
FRONT, FISH, SAKE_BG = "sm01_front", "sm02_fish", "sm03_sake"
J.STANDIN.update({FRONT: "c02_front", FISH: "c05_food", SAKE_BG: "dk04_frozen_sake"})   # 写真が届くまでの仮
SASHIMI, TORIKAWA, KAMO, SAKE, GLASS, TABLE = "f_sashimi", "f_torikawa", "f_kamo", "f_sake", "f_glass", "f_table"
_SP_ROOM = [(930, 790, 430), (1430, 700, 380), (640, 900, 400)]
J.SPOTS.update({
    DAY: _SP_ROOM, ROOM: _SP_ROOM, NIGHT: _SP_ROOM, MORNING: _SP_ROOM, MESSY: _SP_ROOM,
    GENKAN: [(960, 920, 470), (760, 930, 440)],
    EVE: [(960, 880, 430), (760, 830, 380), (1160, 860, 400)],
    FRONT: [(960, 880, 430), (640, 880, 410), (1300, 860, 400)],
    FISH: [(960, 860, 430), (600, 880, 410), (1320, 850, 400)],
    SAKE_BG: [(960, 860, 430), (600, 880, 410), (1320, 850, 400)],
})
J.HOLD = 3
J.LOOPS = 1
J.SUB_SEC = (2.5, 3.2)
LOFI = os.path.join(L.BGM, "2_23_AM.mp3")
HIRU = os.path.join(L.BGM, "昼下がり気分.mp3")
PASTEL = os.path.join(L.BGM, "パステルハウス.mp3")
COCOA = os.path.join(L.BGM, "星降る夜のホットココア.mp3")
JITAKU = os.path.join(L.BGM, "自宅にて.mp3")
GOKU = {"f": "drink_gulp_gokugoku_thirsty_chug", "gain": -4}
DON = {"f": "don_hit", "gain": -4}
JUU = {"f": "meat_grilling_sizzle", "gain": -8}
KIRA = {"f": "shine_kiraan_maou", "gain": -6}
WIN = {"f": "fanfare_pararappara", "gain": -4}
CLOCK = {"f": "cuckoo_clock", "gain": -6}


def cuts():
    def s(*a, **k):
        auto = "dur" not in k
        c = J.line(*a, **k)
        c["auto"] = auto
        return c
    return [
        # ---- 日曜日、夕方まで寝る ----
        s(DAY, "sleep_sleeping_cat", "日曜日。", bgm={"file": LOFI, "gain": -14}),
        s(DAY, "stare_lying_tabby_cat", "30代男、独身。"),
        s(DAY, "sleepy_sleepy_cat", "彼女なし。"),
        s(DAY, "snore_snoring_dog", "昼まで寝て、"),
        s(DAY, "sleepy_old_memories_cat", "昼ごはんを食べずに、また寝た。"),
        s(ROOM, "stare_big_eyes_tabby_kitten", "目が覚めたら、夕方の4時。", se=CLOCK),
        s(ROOM, "blank_black_cat_zoning_out", "休日が、ほぼ終わっている。"),
        s(ROOM, "sad_looking_away_tabby", "何もしていない。"),
        s(ROOM, "think_chin_paw_orange_cat", "このまま日曜日を終わらせていいのか。"),
        s(ROOM, None, "……"),
        s(ROOM, "angry_aiming_cat", "{r}いいわけがない。", se=DON),
        s(ROOM, "talk_orange_white_sitting_cat", "今夜は、家で飲む。"),
        s(ROOM, "rizz_cat_rizz", "ただの宅飲みではない。"),
        s(ROOM, "showoff_gojo_cosplay_cat", "{r}宅飲み豪遊である。", se=KIRA),
        s(ROOM, "money_counting_orange_cat", "店で飲んだら、1万円コース。"),
        s(ROOM, "smug_squint_bicolor_cat", "スーパーなら、その半分で王様になれる。"),
        s(GENKAN, "leave_cat_leaves_home", "寝ぐせのまま、出発します。"),
        # ---- スーパーへ ----
        s(EVE, "walk_approaching_orange_cat", "日曜日の夕方の商店街。", bgm={"file": HIRU, "gain": -14, "fade": 0.8}),
        s(EVE, "peek_what_happen_cat", "家族連れが、楽しそうに帰っていく。"),
        s(EVE, "sad_black_dog", "こっちは、今日はじめての外出。"),
        s(FRONT, "excited_hodomoe_city_cat", "着きました。近所のスーパー。"),
        s(FRONT, "stare_interviewer_cat", "夕方のスーパーには、あれがある。"),
        s(FRONT, "surprise_big_pupils_cat", "{r}値引きシールである。", se=DON),
        # ---- 鮮魚売り場 ----
        s(FISH, "walk_white_duck", "まずは、鮮魚売り場。", bgm={"file": PASTEL, "gain": -12, "fade": 0.8}),
        s(FISH, "stare_big_eyes_tabby_kitten", "まぐろ、サーモン、ぶり、たい。", item=SASHIMI),
        s(FISH, "rizz_cat_rizz", "刺身の盛り合わせ、2割引き。", item=SASHIMI, se=WIN),
        s(FISH, "flip_emo_cat_hair", "迷わず、カゴへ。", item=SASHIMI),
        s(FISH, "read_book_orange_kitten", "となりの精肉コーナー。"),
        s(FISH, "talk_orange_white_sitting_cat", "鶏皮が、ひとパック百円ちょっと。"),
        s(FISH, "stare_tabby_wide_eyes_cat", "鶏皮。まず言いたい。", item=TORIKAWA),
        s(FISH, "scream_standing_marmot", "{r}安くない？", item=TORIKAWA, se=DON),
        s(FISH, "eat_crunchy_cat_luna", "焼いても、ゆでても、うまい。", item=TORIKAWA),
        s(FISH, "money_counting_orange_cat", "それに、安い。", item=TORIKAWA),
        s(FISH, "think_chin_paw_orange_cat", "脂だから、カロリーがある。", item=TORIKAWA),
        s(FISH, "huh_huh_cat", "……それ以外に、欠点あるのか？", item=TORIKAWA),
        s(FISH, "think_chin_paw_orange_cat", "これをゆでて、ネギとポン酢で食べる。", item=TORIKAWA),
        s(FISH, "smug_squint_bicolor_cat", "安いのに、店の味になる。", item=TORIKAWA),
        s(FISH, "stare_aloha_gray_cat", "そして、見つけてしまった。"),
        s(FISH, "scream_standing_marmot", "{r}合鴨のロース。", item=KAMO, se=DON),
        s(FISH, "money_counting_cream_cat", "ふだんなら、絶対に買わない値段。", item=KAMO),
        s(FISH, "angry_shooting_cat", "でも今日は、豪遊の日。", item=KAMO),
        s(FISH, "dance_three_kittens", "カゴへ。", item=KAMO),
        # ---- 酒売り場 ----
        s(SAKE_BG, "peek_what_happen_cat", "最後に、お酒のコーナー。"),
        s(SAKE_BG, "stare_tabby_wide_eyes_cat", "刺身があるなら、ビールじゃない。", item=SAKE),
        s(SAKE_BG, "showoff_gojo_cosplay_cat", "{r}日本酒である。", item=SAKE, se=KIRA),
        s(SAKE_BG, "read_book_orange_kitten", "ラベルの「辛口」の文字を、", item=SAKE),
        s(SAKE_BG, "realize_wet_cat_stare", "わかったような顔で、読む。", item=SAKE),
        s(SAKE_BG, "flip_emo_cat_hair", "四合瓶を、1本。", item=SAKE),
        s(SAKE_BG, "confused_i_dont_know_cat", "……いや、足りないかもしれない。", item=SAKE),
        s(SAKE_BG, "rizz_cat_rizz", "{r}もう1本。", item=SAKE, se=DON),
        s(SAKE_BG, "money_counting_orange_cat", "お会計、5千円ちょっと。"),
        s(SAKE_BG, "smug_squint_bicolor_cat", "店で飲むより、ずっと安い。"),
        s(SAKE_BG, "huh_huh_cat", "たぶん。"),
        # ---- 帰って準備 ----
        s(EVE, "walk_approaching_orange_cat", "重たい袋を持って、帰り道。", bgm={"file": HIRU, "gain": -14, "fade": 0.8}),
        s(EVE, "dance_tabby_standing_cat", "足取りは、行きより軽い。"),
        s(NIGHT, "work_typing_cat", "家に着いたら、まずは鶏皮。", item=TORIKAWA, bgm={"file": COCOA, "gain": -12, "fade": 0.8}),
        s(NIGHT, "read_book_orange_kitten", "お湯でさっとゆでて、冷水でしめる。", item=TORIKAWA),
        s(NIGHT, "talk_orange_white_sitting_cat", "細く切って、ネギを散らして、", item=TORIKAWA),
        s(NIGHT, "flip_emo_cat_hair", "ポン酢をたらり。", item=TORIKAWA),
        s(NIGHT, "think_chin_paw_orange_cat", "次に、カモ肉。", item=KAMO),
        s(NIGHT, "stare_big_eyes_tabby_kitten", "フライパンで、皮から焼く。", item=KAMO, se=JUU),
        s(NIGHT, "eat_crunchy_cat_luna", "脂がじゅわっと出てくる。", item=KAMO),
        s(NIGHT, "rizz_cat_rizz", "表面だけ炙って、中はピンク。", item=KAMO),
        s(NIGHT, "talk_orange_white_sitting_cat", "合鴨ロース。これがうまいんだ。", item=KAMO),
        s(NIGHT, "flip_emo_cat_hair", "炙ったあとに、ブラックペッパーをかけて、", item=KAMO),
        s(NIGHT, "read_book_orange_kitten", "鶏皮と同じように、ネギを散らして……", item=KAMO),
        s(NIGHT, "rizz_cat_rizz", "ほら。", item=KAMO),
        s(NIGHT, "showoff_gojo_cosplay_cat", "{r}神の一品の完成だ。", item=KAMO, se=KIRA),
        s(NIGHT, "surprise_big_pupils_cat", "刺身を皿に移したら、", item=SASHIMI),
        J.black("……", dur=1.4),
        s(NIGHT, "showoff_gojo_cosplay_cat", "{r}完成。宅飲み豪遊セット。", item=TABLE, se=WIN),
        s(NIGHT, "dance_happy_banana_cat", "机の上が、居酒屋になった。", item=TABLE),
        # ---- 宅飲み ----
        s(NIGHT, "flip_emo_cat_hair", "日本酒を、おちょこに注ぐ。", item=GLASS),
        s(NIGHT, "eat_pop_cat", "まずは、ひと口。", item=GLASS, se=GOKU),
        s(NIGHT, "realize_wet_cat_stare", "……すっきり辛口。", item=GLASS),
        s(NIGHT, "stare_interviewer_cat", "そして、まぐろ。", item=SASHIMI),
        s(NIGHT, "eat_crunchy_cat_luna", "日本酒で、追いかける。", item=SASHIMI),
        J.black("……", dur=1.6),
        J.crowd(NIGHT, "刺身と日本酒、合いすぎる。", dur=3.0),
        J.crowd(NIGHT, "脂が、すっと消えていく。", dur=2.6),
        s(NIGHT, "think_chin_paw_orange_cat", "刺身は、値引きされた割合に反比例して、", item=SASHIMI),
        s(NIGHT, "stare_interviewer_cat", "満足感が上がっていく。", item=SASHIMI),
        s(NIGHT, "eat_pop_cat", "なぜか、値引きされた分だけ、うまくなる気がするんだ。", item=SASHIMI),
        s(NIGHT, "realize_wet_cat_stare", "{r}この定理に、誰か名前を付けてほしい。", item=SASHIMI),
        s(NIGHT, "talk_orange_white_sitting_cat", "次は、鶏皮のポン酢。", item=TORIKAWA),
        s(NIGHT, "eat_crunchy_cat_luna", "ぷりっとして、さっぱり。", item=TORIKAWA),
        s(NIGHT, "dance_tabby_standing_cat", "これで百円ちょっと。天才か。", item=TORIKAWA),
        s(NIGHT, "think_chin_paw_orange_cat", "そして、本日の主役。", item=KAMO),
        s(NIGHT, "eat_pop_cat", "カモ肉の炙り。", item=KAMO),
        J.black("……", dur=1.6),
        J.crowd(NIGHT, "脂が、甘い。", dur=3.0, se=KIRA),
        J.crowd(NIGHT, "日本酒が、止まらない。", dur=2.6),
        s(NIGHT, "laugh_laughing_dog", "{r}これが豪遊なんです。", item=TABLE),
        # ---- 飲みすぎ ----
        s(NIGHT, "money_counting_cream_cat", "気づけば、1本目が空。", item=SAKE, bgm={"file": JITAKU, "gain": -12, "fade": 0.8}),
        s(NIGHT, "rizz_cat_rizz", "大丈夫。もう1本ある。", item=SAKE),
        s(NIGHT, "spin_spinning_cat", "部屋が、ちょっと回っている。"),
        s(NIGHT, "dance_wop_cat", "ひとりで、乾杯の練習をする。"),
        s(NIGHT, "laugh_laughing_dog", "なにを見ても、おもしろい。"),
        s(NIGHT, "sleepy_sleepy_cat", "明日は、月曜日。"),
        s(NIGHT, "blank_black_cat_zoning_out", "……そのことは、考えない。"),
        s(NIGHT, "snore_snoring_dog", "そのまま、床で寝落ち。"),
        # ---- 深夜3時 ----
        J.black("深夜3時", dur=2.0, se=("cuckoo_clock", -6)),
        s(MESSY, "stare_big_eyes_tabby_kitten", "目が覚めた。", bgm={"file": LOFI, "gain": -16, "fade": 1.0}),
        s(MESSY, "stare_standing_marmot", "電気、つけっぱなし。"),
        s(MESSY, "despair_dramatic_kitten", "机の上が、地獄。"),
        s(MESSY, "sad_black_dog", "空の瓶が、2本。"),
        s(MESSY, "confused_i_dont_know_cat", "2本目、いつ飲んだっけ。"),
        s(MESSY, "work_typing_cat", "とりあえず、片付けだけする。"),
        s(MESSY, "walk_white_duck", "お皿を洗って、ゴミをまとめる。"),
        s(MESSY, "think_bike_front_seat_cat", "布団に入る前に、"),
        s(MESSY, "punch_tabby_cat_reach", "歯みがきだけは、した。"),
        J.black("……", dur=1.4),
        J.crowd(NIGHT, "エライ俺。", dur=2.8, se=WIN),
        s(NIGHT, "sleep_sleeping_cat", "そして、また寝る。"),
        # ---- 4時間後の俺へ ----
        s(NIGHT, "talk_orange_white_sitting_cat", "今日やったことを、まとめると、"),
        s(NIGHT, "sleepy_old_memories_cat", "夕方まで寝て、"),
        s(NIGHT, "eat_pop_cat", "スーパーでつまみを買って、"),
        s(NIGHT, "stare_standing_marmot", "日本酒を2本、空けただけ。"),
        s(NIGHT, "realize_wet_cat_stare", "特別なことは、何もしてない。"),
        s(NIGHT, "flip_emo_cat_hair", "でも、カモ肉の脂の甘さだけは、"),
        s(NIGHT, "calm_black_face_sheep", "はっきり覚えている。"),
        s(NIGHT, "sad_looking_away_tabby", "アラームまで、あと4時間。"),
        s(NIGHT, "angry_aiming_cat", "{r}4時間後の俺、出勤がんばれよ。"),
        s(NIGHT, "excited_hodomoe_city_cat", "こういう日曜日も、悪くない。", dur=3.6),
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
        J.run(cs, os.path.join(J.HERE, "out", "jidaraku_31_takunomi.mp4"), os.path.join(J.HERE, "out", "jidaraku_31_takunomi_preview"))
