"""自堕落シリーズ #32：30代独身男、休日の予定がないので、ららぽーと（12/10 ユーザー指定）。約5分半。

python3 catmeme/jidaraku_32_lalaport.py → out/jidaraku_32_lalaport.mp4
- 12/10 ユーザー指定：自堕落シリーズ候補（イオン案）を、ららぽーとで
- ベンチマーク（11/21）：「休日の予定がないのでイオン」159万回。身近な大型施設で、ひたすら「ささやかな幸せ」を描く
- 12月の土曜日：クリスマスの飾り・カップルと家族連れ・イルミネーション。自虐は少なめ、最後は「悪くない」
- 作り：jidaraku.STYLE = "ref2"（#29〜#31 と同じ）。家と道は新しい家（home2）
- 写真（backgrounds/jidaraku/32_lalaport）：lp01_front 外観・lp02_mall 吹き抜けの通路（クリスマスの飾り）・lp03_shop 服屋・
  lp04_game ゲームコーナー・lp05_foodcourt フードコート・lp06_illumi 夜のイルミネーション／
  f_ufo UFOキャッチャーで取った猫のぬいぐるみ・f_don ローストビーフ丼・f_bell 呼び出しベル・f_crepe クレープ・f_popcorn キャラメルポップコーン・
  f_socks 買った靴下。届くまでは STANDIN で仮の背景
"""
import os

import cuts_04_leak as L
import jidaraku as J

J.STYLE = "ref2"
D = os.path.join(J.HERE, "backgrounds", "jidaraku", "32_lalaport")
os.makedirs(D, exist_ok=True)
J.BGS.insert(0, D)
J.BGS.insert(0, os.path.join(J.HERE, "backgrounds", "jidaraku", "home2"))
J.BGS += [os.path.join(J.HERE, "backgrounds", d) for d in sorted(os.listdir(os.path.join(J.HERE, "backgrounds")))
          if os.path.isdir(os.path.join(J.HERE, "backgrounds", d)) and d != "jidaraku"]
J.BGS += [os.path.join(J.HERE, "backgrounds", "jidaraku")]
MORNING, DAY, NIGHT = "h02_room_morning", "h01_room_day", "h04_room_night"
GENKAN, STREET, EVE = "h06_genkan", "h07_street_day", "h08_street_evening"
FRONT, MALL, SHOP, GAME, FOOD, ILLUMI = "lp01_front", "lp02_mall", "lp03_shop", "lp04_game", "lp05_foodcourt", "lp06_illumi"
UFO, DON, BELL, CREPE, POP, SOCKS = "f_ufo", "f_don", "f_bell", "f_crepe", "f_popcorn", "f_socks"
_SP_ROOM = [(930, 790, 430), (1430, 700, 380), (640, 900, 400)]
_SP_OUT = [(960, 880, 430), (640, 880, 410), (1300, 860, 400)]
J.SPOTS.update({
    MORNING: _SP_ROOM, DAY: _SP_ROOM, NIGHT: _SP_ROOM,
    GENKAN: [(960, 920, 470), (760, 930, 440)],
    STREET: [(960, 880, 430), (760, 830, 380), (1160, 860, 400)],
    EVE: [(960, 880, 430), (760, 830, 380), (1160, 860, 400)],
    FRONT: _SP_OUT, MALL: _SP_OUT, SHOP: _SP_OUT, GAME: _SP_OUT, FOOD: _SP_OUT, ILLUMI: _SP_OUT,
})
J.HOLD = 3
J.LOOPS = 1
J.SUB_SEC = (2.7, 3.4)
LOFI = os.path.join(L.BGM, "2_23_AM.mp3")
HIRU = os.path.join(L.BGM, "昼下がり気分.mp3")
PASTEL = os.path.join(L.BGM, "パステルハウス.mp3")
NANDE = os.path.join(L.BGM, "なんでしょう？.mp3")
COCOA = os.path.join(L.BGM, "星降る夜のホットココア.mp3")
JITAKU = os.path.join(L.BGM, "自宅にて.mp3")
DON_SE = {"f": "don_hit", "gain": -4}
KIRA = {"f": "shine_kiraan_maou", "gain": -6}
WIN = {"f": "fanfare_pararappara", "gain": -4}
LOSE = {"f": "chin_bell_failure_sad_ending", "gain": -4}
COIN = {"f": "coin_chariin", "gain": -6}
PINPON = {"f": "pinpon_notice", "gain": -4}
JINGLE = {"f": "jingle_bell_maou", "gain": -10}
GOKU = {"f": "drink_gulp_gokugoku_thirsty_chug", "gain": -4}


def cuts():
    def s(*a, **k):
        auto = "dur" not in k
        c = J.line(*a, **k)
        c["auto"] = auto
        return c
    return [
        # ---- 土曜日の朝、予定がない ----
        s(MORNING, "stare_lying_tabby_cat", "12月の土曜日。", bgm={"file": LOFI, "gain": -14}),
        s(MORNING, "sleepy_sleepy_cat", "30代男、独身。"),
        s(MORNING, "smug_squint_bicolor_cat", "彼女なし。貯金は、そこそこ。"),
        s(MORNING, "read_book_orange_kitten", "スマホのカレンダーを開く。"),
        s(MORNING, "blank_black_cat_zoning_out", "今日も、真っ白。"),
        s(MORNING, "think_chin_paw_orange_cat", "このまま家にいたら、夕方まで寝てしまう。"),
        s(MORNING, None, "……"),
        s(MORNING, "surprise_big_pupils_cat", "{r}よし、ららぽーとに行こう。", se=DON_SE),
        s(DAY, "talk_orange_white_sitting_cat", "ららぽーとは、すごい。"),
        s(DAY, "flip_emo_cat_hair", "あったかくて、なんでもあって、"),
        s(DAY, "rizz_cat_rizz", "{r}一日いても、だれにも怒られない。"),
        s(GENKAN, "leave_cat_leaves_home", "いちばんマシな服を着て、出発します。"),
        # ---- 到着 ----
        s(STREET, "walk_approaching_orange_cat", "バスに揺られて、20分。", bgm={"file": HIRU, "gain": -14, "fade": 0.8}),
        s(FRONT, "excited_hodomoe_city_cat", "着きました。ららぽーと。"),
        s(FRONT, "stare_big_eyes_tabby_kitten", "……でかい。"),
        s(FRONT, "peek_what_happen_cat", "入口に、大きなクリスマスツリー。", se=JINGLE),
        s(FRONT, "dance_three_kittens", "12月のショッピングモールは、無敵である。"),
        # ---- 吹き抜けの通路 ----
        s(MALL, "walk_white_duck", "吹き抜けの通路を、ゆっくり歩く。", bgm={"file": PASTEL, "gain": -12, "fade": 0.8}),
        s(MALL, "stare_aloha_gray_cat", "カップル。家族連れ。カップル。"),
        s(MALL, "sad_looking_away_tabby", "ひとりで歩いているのは、たぶん自分だけ。"),
        s(MALL, "realize_wet_cat_stare", "……気にしない。"),
        s(MALL, "smug_squint_bicolor_cat", "{r}ここでは、ウインドウショッピングが主役。"),
        # ---- 服屋 ----
        s(SHOP, "read_book_orange_kitten", "まずは、服屋さん。"),
        s(SHOP, "flip_emo_cat_hair", "冬物のセーターを、手に取る。"),
        s(SHOP, "stare_interviewer_cat", "「よかったら、ご試着どうぞ〜」"),
        s(SHOP, "scream_standing_marmot", "{r}店員さんに、話しかけられた。", se=DON_SE),
        s(SHOP, "walk_white_duck", "「あ、見てるだけで……」"),
        s(SHOP, "sad_black_dog", "セーターを戻して、早足で店を出る。"),
        s(SHOP, "talk_orange_white_sitting_cat", "結局、となりの店で靴下を買った。", item=SOCKS),
        s(SHOP, "rizz_cat_rizz", "3足で千円。これも立派な買い物である。", item=SOCKS),
        # ---- ゲームコーナー ----
        s(GAME, "peek_what_happen_cat", "ゲームコーナーの前を通りかかる。", bgm={"file": NANDE, "gain": -12, "fade": 0.8}),
        s(GAME, "stare_big_eyes_tabby_kitten", "UFOキャッチャーの中に、猫のぬいぐるみ。", item=UFO),
        s(GAME, "think_chin_paw_orange_cat", "……あの猫、こっちを見ている。", item=UFO),
        s(GAME, "angry_aiming_cat", "百円だけ。百円だけ、やってみる。", se=COIN),
        s(GAME, "confused_i_dont_know_cat", "アームが、つかんで……", item=UFO),
        s(GAME, "huh_huh_cat", "落ちた。", se=LOSE),
        s(GAME, "angry_shooting_cat", "もう一回。"),
        s(GAME, "despair_dramatic_kitten", "もう一回。"),
        s(GAME, "money_counting_orange_cat", "財布の千円札が、両替機に吸いこまれていく。", se=COIN),
        J.black("……", dur=1.4),
        s(GAME, "stare_tabby_wide_eyes_cat", "3千円目。アームが、しっぽに引っかかった。", item=UFO),
        J.crowd(GAME, "取れた。", dur=3.0, se=WIN),
        J.crowd(GAME, "3千円の猫、ゲット。", dur=2.6),
        s(GAME, "showoff_gojo_cosplay_cat", "{r}お店で買えば、千円だった気がする。", item=UFO),
        s(GAME, "flip_emo_cat_hair", "でも、この猫は、自分で取った猫。", item=UFO),
        # ---- フードコート ----
        s(FOOD, "walk_approaching_orange_cat", "お昼は、フードコート。", bgm={"file": HIRU, "gain": -12, "fade": 0.8}),
        s(FOOD, "stare_aloha_gray_cat", "ラーメン、うどん、ハンバーガー、たこ焼き。"),
        s(FOOD, "think_chin_paw_orange_cat", "ぐるっと3周して、迷う。"),
        s(FOOD, "smug_squint_bicolor_cat", "この迷っている時間が、いちばん楽しい。"),
        s(FOOD, "rizz_cat_rizz", "{r}決めた。ローストビーフ丼。", item=DON, se=DON_SE),
        s(FOOD, "read_book_orange_kitten", "呼び出しベルを、受け取る。", item=BELL),
        s(FOOD, "peek_what_happen_cat", "家族連れのあいだの、ひとり席を確保。"),
        s(FOOD, "stare_standing_marmot", "ベルを、じっと見つめる。", item=BELL),
        s(FOOD, "surprise_big_pupils_cat", "ブルブルブル！", item=BELL, se=PINPON),
        s(FOOD, "scream_standing_marmot", "{r}毎回、びっくりする。", item=BELL),
        s(FOOD, "eat_pop_cat", "お肉が、花びらみたいに並んでいる。", item=DON),
        s(FOOD, "eat_crunchy_cat_luna", "ひと口。", item=DON),
        J.black("……", dur=1.4),
        J.crowd(FOOD, "やわらかい。", dur=2.8, se=KIRA),
        J.crowd(FOOD, "タレと卵黄が、ごはんにしみる。", dur=2.8),
        s(FOOD, "dance_tabby_standing_cat", "フードコートの丼は、なぜこんなにうまいのか。", item=DON),
        # ---- おやつ ----
        s(MALL, "walk_white_duck", "おなかがいっぱいになったら、また歩く。", bgm={"file": PASTEL, "gain": -12, "fade": 0.8}),
        s(MALL, "sleepy_old_memories_cat", "ベンチに座って、20分休憩。"),
        s(MALL, "snore_snoring_dog", "ちょっと寝た。"),
        s(MALL, "stare_big_eyes_tabby_kitten", "目を開けたら、クレープ屋さんの行列。", item=CREPE),
        s(MALL, "think_chin_paw_orange_cat", "並んでいるのは、女子高生とカップル。", item=CREPE),
        s(MALL, "angry_aiming_cat", "{r}30代独身男性、並びます。", item=CREPE, se=DON_SE),
        s(MALL, "eat_pop_cat", "いちごと生クリームのクレープ。", item=CREPE),
        s(MALL, "dance_happy_banana_cat", "甘い。幸せ。", item=CREPE),
        # ---- 家電屋さんのマッサージチェア ----
        s(MALL, "peek_what_happen_cat", "家電屋さんの奥に、マッサージチェアが並んでいる。"),
        s(MALL, "think_chin_paw_orange_cat", "ひとつ、40万円。"),
        s(MALL, "smug_squint_bicolor_cat", "買う気は、まったくない。"),
        s(MALL, "rizz_cat_rizz", "でも、座る。"),
        s(MALL, "snore_snoring_dog", "肩、腰、ふくらはぎ。全自動コース15分。"),
        s(MALL, "dance_tabby_standing_cat", "{r}ここが、ららぽーとでいちばんの天国。", se=KIRA),
        s(MALL, "stare_interviewer_cat", "店員さんと、目が合った。"),
        s(MALL, "walk_white_duck", "そっと立ち上がる。"),
        # ---- 映画 ----
        s(MALL, "read_book_orange_kitten", "まだ時間がある。映画も観ていこう。", bgm={"file": NANDE, "gain": -12, "fade": 0.8}),
        s(MALL, "money_counting_cream_cat", "映画館では、キャラメルポップコーン。", item=POP),
        s(MALL, "flip_emo_cat_hair", "これがないと、映画が始まらない。", item=POP),
        s(MALL, "eat_crunchy_cat_luna", "予告編で、半分なくなった。", item=POP),
        s(MALL, "stare_lying_tabby_cat", "観たのは、家族の感動ものの映画。"),
        s(MALL, "sad_banana_cat_cry", "{r}ひとりで、号泣した。"),
        # ---- イルミネーション ----
        s(ILLUMI, "peek_what_happen_cat", "映画館を出ると、外はもう真っ暗。", bgm={"file": COCOA, "gain": -12, "fade": 1.0}),
        s(ILLUMI, "surprise_big_pupils_cat", "広場が、イルミネーションで光っている。", se=KIRA),
        s(ILLUMI, "stare_aloha_gray_cat", "まわりは、カップルばかり。"),
        s(ILLUMI, "film_phone_orange_white_cats", "スマホで、写真を1枚。"),
        s(ILLUMI, "realize_wet_cat_stare", "写っているのは、光と、知らないカップルの後ろ姿。"),
        s(ILLUMI, "calm_black_face_sheep", "{r}でも、きれいなものは、きれい。"),
        # ---- 帰り道 ----
        s(EVE, "walk_approaching_orange_cat", "帰りのバス。", bgm={"file": JITAKU, "gain": -12, "fade": 1.0}),
        s(EVE, "read_book_orange_kitten", "スマホの歩数は、1万5千歩。"),
        s(EVE, "smug_squint_bicolor_cat", "運動も、した。"),
        s(NIGHT, "talk_orange_white_sitting_cat", "今日、買ったものを、まとめると、"),
        s(NIGHT, "rizz_cat_rizz", "靴下3足と、", item=SOCKS),
        s(NIGHT, "stare_big_eyes_tabby_kitten", "3千円の猫。", item=UFO),
        s(NIGHT, "realize_wet_cat_stare", "特別なことは、何もしてない。"),
        s(NIGHT, "sleepy_old_memories_cat", "でも、ローストビーフ丼の味と、"),
        s(NIGHT, "flip_emo_cat_hair", "取れた瞬間の、あの気持ちは、"),
        s(NIGHT, "calm_black_face_sheep", "はっきり覚えている。"),
        s(NIGHT, "sleep_sleeping_cat", "猫のぬいぐるみを、枕もとに置いて寝る。", item=UFO),
        s(NIGHT, "excited_hodomoe_city_cat", "こういう土曜日も、悪くない。", dur=3.6),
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
        J.run(cs, os.path.join(J.HERE, "out", "jidaraku_32_lalaport.mp4"), os.path.join(J.HERE, "out", "jidaraku_32_lalaport_preview"))
