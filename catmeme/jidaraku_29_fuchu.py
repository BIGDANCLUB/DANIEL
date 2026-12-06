"""自堕落シリーズ #29：30代独身男、日曜日に府中の東京競馬場で熱中する（11/29 ユーザー指定）。約5分半（11/29 ユーザー指定：5〜6分）。

python3 catmeme/jidaraku_29_fuchu.py → out/jidaraku_29_fuchu.mp4
- 11/29 ユーザー指定：参考動画3〜11（30代女の休日にイオン）の作りをまねる → jidaraku.STYLE = "ref2"
  （明朝体の1行字幕・句読点あり・オチは赤・猫は小さめでゆっくり大きく・猫の切り替えはふわっと・場所が変わると暗転・
  ためる所は猫なし・山場は真っ暗＋ドーン → 群れで踊る・料理の写真は出さない）
  文章：ひとりごと・ためて落とす・自分へのツッコミと言い訳・大げさな言い換え・最後は1日のふり返り（research/bench_jidaraku_style_20261129.md）
- 11/30 ユーザー指定：素材のサイズなど参考をもっとまねる → 猫は画面の4割ほど・背景の家具や場所の上に置いて、替わるたびに場所も替える・ぐっと寄るズーム
- 11/30 ユーザー指定：もっと多様な素材（1つの素材は2回まで・手もちのほぼ全部を使う）
- 11/30 ユーザー指定：毎週ではなく「たまに来ると血が騒ぐ」・先に腹ごしらえ（飯がうまい→心に余裕→パドック）
- 11/29 ユーザー指定：5〜6分・もっとギャンブルにハマっている感じ（毎週日曜は府中・投資である・回収率は聞かないで・ATMで下ろした・来週こそ取り返す…先週も同じことを言った）
- 実在の馬や騎手の名前は出さない。入場料200円（東京競馬場の通常の入場料）。概要欄に「馬券は20歳から」「無理のない範囲で」
- 11/29 ユーザー指定：家と道は新しい画像（backgrounds/jidaraku/home2：昼の部屋・玄関・昼の道・夕方の道・夜の部屋）
- 背景は #22 の競馬場の写真（backgrounds/jidaraku/22_keiba）を使い回す
"""
import os

import cuts_04_leak as L
import jidaraku as J

J.STYLE = "ref2"
J.BGS.insert(0, os.path.join(J.HERE, "backgrounds", "jidaraku", "22_keiba"))
J.BGS.insert(0, os.path.join(J.HERE, "backgrounds", "jidaraku", "home2"))   # 11/29 新しいチャンネル用の新しい家
J.BGS += [os.path.join(J.HERE, "backgrounds", d) for d in sorted(os.listdir(os.path.join(J.HERE, "backgrounds")))
          if os.path.isdir(os.path.join(J.HERE, "backgrounds", d)) and d != "jidaraku"]
J.BGS += [os.path.join(J.HERE, "backgrounds", "jidaraku")]
ROOM, STREET, EVE = "h01_room_day", "h07_street_day", "h08_street_evening"
GENKAN, NIGHT = "h06_genkan", "h04_room_night"
MOTSU, BEER, SOBA, SOFT = "f_motsuni", "f_beer_cup", "f_yakisoba", "f_softcream"   # 12/1 ユーザー提供の写真
GATE, STAND, PADDOCK, TRACK, FOOD, HORSE = "kb01_gate", "kb02_stand", "kb03_paddock", "kb04_track", "kb05_food", "f_horse"
J.SPOTS.update({   # 11/30 参考どおり：猫は背景の上の決まった場所に、画面の高さの3〜5割の大きさで（猫が替わるたびに場所も替える）
    "h01_room_day": [(930, 790, 430), (1430, 700, 380), (640, 900, 400)],     # テーブルの上・ベッドの上・クッションのあたり
    "h04_room_night": [(930, 790, 430), (1430, 700, 380), (640, 900, 400)],
    "h06_genkan": [(960, 920, 470), (760, 930, 440)],
    "h07_street_day": [(960, 880, 430), (760, 830, 380), (1160, 860, 400)],
    "h08_street_evening": [(960, 880, 430), (760, 830, 380), (1160, 860, 400)],
    "kb01_gate": [(960, 860, 430), (640, 880, 410), (1300, 850, 400)],
    "kb02_stand": [(960, 840, 430), (1360, 800, 390), (620, 860, 400)],
    "kb03_paddock": [(960, 760, 380), (1320, 740, 350), (620, 770, 360)],
    "kb04_track": [(760, 900, 420), (1000, 820, 360)],
    "kb05_food": [(1000, 820, 430), (1460, 840, 410), (560, 860, 400)],
    "f_horse": [(560, 930, 400), (1420, 930, 400)],     # 馬に重ならないように左右
})
J.HOLD = 3   # 11/30 ユーザー指定：猫の切り替えが頻繁すぎる → 1匹で2〜3文（参考どおり）
J.LOOPS = 1
J.SUB_SEC = (2.0, 2.7)
LOFI = os.path.join(L.BGM, "2_23_AM.mp3")
HIRU = os.path.join(L.BGM, "昼下がり気分.mp3")
PASTEL = os.path.join(L.BGM, "パステルハウス.mp3")
NANDE = os.path.join(L.BGM, "なんでしょう？.mp3")
JITAKU = os.path.join(L.BGM, "自宅にて.mp3")


def cuts():
    def s(*a, **k):
        auto = "dur" not in k
        c = J.line(*a, **k)
        c["auto"] = auto
        return c
    return [
        # ---- 日曜の朝 ----
        s(ROOM, "stare_lying_tabby_cat", "30代男、独身。", bgm={"file": LOFI, "gain": -14}),
        s(ROOM, "sleepy_sleepy_cat", "彼女なし。"),
        s(ROOM, "smug_squint_bicolor_cat", "貯金は、そこそこ。"),   # 12/1 ユーザー指定
        s(ROOM, "talk_orange_white_sitting_cat", "今日は待ちに待った日曜日。"),
        s(ROOM, None, "予定は……"),
        s(ROOM, "surprise_big_pupils_cat", "{r}府中に行く。", se={"f": "don_hit", "gain": -4}),
        s(ROOM, "read_book_orange_kitten", "府中といえば、東京競馬場。"),
        s(ROOM, "flip_emo_cat_hair", "これをギャンブルだと思う人もいるだろう。"),
        s(ROOM, "rizz_cat_rizz", "でも私にとっては、"),
        s(ROOM, "showoff_gojo_cosplay_cat", "日曜日の聖地である。"),
        s(ROOM, "talk_orange_white_sitting_cat", "府中に来るのは、半年ぶり。"),
        s(ROOM, "think_bike_front_seat_cat", "でも、たまに来ると、"),
        s(ROOM, "angry_shooting_cat", "{r}血が騒ぐ。"),
        s(ROOM, "read_book_orange_kitten", "前の晩から、新聞を読みこんでしまった。"),
        s(ROOM, "flip_emo_cat_hair", "競馬はギャンブルではない。"),
        s(ROOM, "rizz_cat_rizz", "{r}投資である。"),
        s(ROOM, "sad_black_dog", "回収率は、聞かないでほしい。"),
        s(ROOM, "money_counting_cream_cat", "しかも入場料は200円。"),
        s(ROOM, "eat_chips_cat", "映画より財布に優しい。"),
        s(ROOM, "money_counting_orange_cat", "本日の予算は5,000円。"),
        s(GENKAN, "leave_cat_leaves_home", "夢と希望と競馬新聞を握りしめて、出発します。"),
        # ---- 道 ----
        s(STREET, "walk_approaching_orange_cat", "府中本町の駅から、", bgm={"file": HIRU, "gain": -14, "fade": 0.8}),
        s(STREET, "walk_white_duck", "専用の通路をまっすぐ。"),
        s(STREET, "stare_standing_marmot", "同じ新聞を持ったおじさんたちと、"),
        s(STREET, "listen_dancing_dog", "同じ方向に歩く。"),
        s(STREET, "stare_aloha_gray_cat", "謎の一体感。"),
        s(STREET, "ignore_orange_cat_sniffed", "誰とも話していないのに、"),
        s(STREET, "dance_three_kittens", "なぜか仲間がいる気がする。"),
        # ---- 到着 ----
        s(GATE, "excited_hodomoe_city_cat", "着きました。東京競馬場。"),
        s(GATE, "stare_big_eyes_tabby_kitten", "相変わらずデカくて圧倒されるなぁ。"),
        s(GATE, "dance_three_kittens", "半年ぶりのこの空気で、少年に戻る。"),
        s(GATE, "work_dog_staring_computer", "とりあえず、新聞を広げる。"),
        s(GATE, "stare_interviewer_cat", "赤ペンで丸をつける。"),
        s(GATE, "think_bike_front_seat_cat", "本命、対抗、穴。"),
        s(GATE, None, "……"),
        s(GATE, "confused_i_dont_know_cat", "{r}全部の馬に丸がついた。"),
        s(GATE, "slack_nail_filing_cat", "これでは予想の意味がない。"),
        s(GATE, "think_chin_paw_orange_cat", "まず手始めに……"),
        # ---- 先に腹ごしらえ（11/29 ユーザー指定：飯がうまい流れ・腹を満たして心に余裕を持ってパドックへ） ----
        s(FOOD, "walk_approaching_orange_cat", "腹ごしらえ。", bgm={"file": HIRU, "gain": -14, "fade": 0.8}),
        s(FOOD, "sulk_hungry_cat", "腹が減っては、予想はできぬ。"),
        s(FOOD, "stare_standing_marmot", "フードコートは大行列。"),
        s(FOOD, "listen_dancing_dog", "並んでいる間も、"),
        s(FOOD, "meow_gray_white_kitten", "片手に新聞を離さない。"),
        s(FOOD, "eat_crunchy_cat_luna", "競馬場のモツ煮。", item=MOTSU),
        s(FOOD, "eat_pop_cat", "そしてビール。", item=BEER),
        s(FOOD, "lick_talking_goat", "昼から飲むビールは、", item=BEER),
        s(FOOD, "stare_aloha_gray_cat", "どうしてこんなにおいしいのか。", item=BEER),
        s(FOOD, "realize_wet_cat_stare", "…うまい。", item=MOTSU),
        s(FOOD, "eat_crunchy_cat_luna", "モツがやわらかい。", item=MOTSU),
        s(FOOD, "dance_tabby_standing_cat", "七味をかけて、もう一口。", item=MOTSU),
        s(FOOD, "eat_chips_cat", "ついでに、焼きそばも。", item=SOBA),
        s(FOOD, "happy_hamster_open_arms", "お腹が満たされると、"),
        s(FOOD, "calm_black_face_sheep", "心にも余裕が生まれる。"),
        s(FOOD, "calmdown_dancing_cat", "今なら、どんな負けも許せる気がする。"),
        s(FOOD, "drive_driving_cat", "さぁ、パドックへ。"),
        # ---- パドック ----
        s(PADDOCK, "peek_what_happen_cat", "まずはパドック。"),
        s(PADDOCK, "stare_interviewer_cat", "馬を見る。"),
        s(PADDOCK, "huh_goat_talks_to_huh_cat", "毛ヅヤがいい。"),
        s(PADDOCK, "punch_tabby_cat_reach", "歩き方が力強い。"),
        s(PADDOCK, "stare_tabby_wide_eyes_cat", "……と言ってみたものの、"),
        s(PADDOCK, "blank_black_cat_zoning_out", "{r}正直、違いはわからない。"),
        s(PADDOCK, "meow_ragdoll_chubby_cat", "でも、なんとなくこの子だと思う。"),
        s(PADDOCK, "slack_nail_filing_cat", "根拠はない。"),
        s(PADDOCK, "smug_squint_bicolor_cat", "根拠がないほうが、当たる気がする。"),
        # ---- 1レース目 ----
        s(STAND, "work_typing_cat", "マークシートを塗る。", bgm={"file": PASTEL, "gain": -14, "fade": 0.8}),
        s(STAND, "money_counting_cream_cat", "単勝、500円。"),
        s(STAND, "yell_orange_fat_cat", "小さく賭けて、大きく叫ぶ。"),
        s(STAND, "cocky_dj_cat", "これが大人の楽しみ方だ。"),
        s(STAND, "dance_edm_cat", "ファンファーレが鳴る。", se={"f": "fanfare_pararappara", "gain": -6}),
        s(STAND, "tense_two_cats_face_off", "周りのおじさんたちが、"),
        s(STAND, "scream_standing_marmot", "一斉に新聞を丸める。"),
        s(TRACK, None, "ゲートが開いた。"),
        s(TRACK, "ride_kitten_bike", "第4コーナー。"),
        s(HORSE, "scream_phone_orange_cat", "最後の直線。"),
        s(HORSE, "angry_shooting_cat", "そのまま！"),
        s(HORSE, "rage_talking_cat", "そのままーー！！"),
        J.black("……", dur=2.0),
        J.crowd(STAND, "当たりました。", dur=3.0),
        J.crowd(STAND, "でもこれは運じゃない。", dur=2.6),
        J.crowd(STAND, "実力なんです。", dur=2.4),
        s(STAND, "money_counting_orange_cat", "払い戻しは、1,200円。"),
        s(STAND, "dance_happy_banana_cat", "700円のプラス。"),
        s(STAND, "showoff_gojo_cosplay_cat", "今日の私は、無敵である。"),
        # ---- 勝ったごほうび ----
        s(FOOD, "dance_cute_dog", "勝ったので、ご褒美。"),
        s(FOOD, "eat_pop_cat", "ソフトクリームも追加。", item=SOFT),
        s(FOOD, "dance_tabby_standing_cat", "勝った日の甘いものは、格別だ。", item=SOFT),
        s(STAND, "sleepy_sleepy_cat", "お腹がいっぱいになって、"),
        s(STAND, "sleep_sleeping_cat", "スタンドで少しうとうと。"),
        s(STAND, "scream_standing_marmot", "歓声で目が覚める。"),
        s(STAND, "surprise_big_pupils_cat", "1レース、見逃した。"),
        s(STAND, "itchy_kitten_butt", "でも賭けていないので、"),
        s(STAND, "realize_wet_cat_stare", "{r}実質、勝ちである。"),
        # ---- 調子に乗る ----
        s(STAND, "mock_swinging_cat", "調子に乗って、", bgm={"file": NANDE, "gain": -14, "fade": 0.8}),
        s(STAND, "taunt_cat_and_scared_dog", "次のレースは2,000円。"),
        s(HORSE, "fight_cat_fight", "差せ！"),
        s(HORSE, "rage_talking_cat", "差せーー！！"),
        s(HORSE, None, "……"),
        s(HORSE, "sad_banana_cat_cry", "{r}差せなかった。"),
        s(STAND, "confused_i_dont_know_cat", "そこから3レース、"),
        s(STAND, "despair_dramatic_kitten", "2着と3着を行ったり来たり。"),
        s(STAND, "huh_huh_cat", "惜しい。全部惜しい。"),
        s(STAND, "blank_black_cat_zoning_out", "でも惜しいは、"),
        s(STAND, "sad_looking_away_tabby", "払い戻されない。"),
        s(STAND, "spit_not_my_taste_cat", "財布の中が、予算を切った。"),
        s(STAND, "call_customer_service_cat", "ATMの前で、3分迷う。"),
        s(STAND, None, "……"),
        s(STAND, "weird_meowing_cat", "{r}下ろした。", se={"f": "don_hit", "gain": -4}),
        s(STAND, "scold_talking_cats_close", "でもこれは、追加の予算じゃない。"),
        s(STAND, "angry_aiming_cat", "取り返すための資金なんです。"),
        # ---- メインレース ----
        s(TRACK, None, "そして、メインレース。", bgm={"file": PASTEL, "gain": -14, "fade": 0.8}),
        s(TRACK, "film_phone_orange_white_cats", "財布には、4,500円。"),
        s(TRACK, "angry_aiming_cat", "全部いく。"),
        s(TRACK, "stare_big_eyes_tabby_kitten", "私は意志の弱い男。"),
        s(TRACK, "punch_boxing_white_cat", "そう簡単には諦めない。"),
        s(TRACK, "wakeup_dog_hits_bowl", "新聞を、もう一度読み直す。"),
        s(TRACK, "dance_wop_cat", "朝、丸をつけたあの馬。"),
        s(TRACK, "stare_lying_tabby_cat", "なんとなく、目が合った気がした。"),
        s(TRACK, "dance_koto_nai_cat", "これは運命だ。"),
        s(STAND, "dance_white_dog", "ファンファーレが鳴る。", se={"f": "fanfare_pararappara", "gain": -6}),
        s(STAND, "happy_hamster_open_arms", "十何万人が、"),
        s(STAND, None, "一瞬、静かになる。"),
        s(STAND, "angry_cat_hits_cat", "スタンドが揺れるほどの歓声。", se={"f": "cheer_applause", "gain": -10}),
        s(HORSE, "scream_phone_orange_cat", "いけーー！！"),
        s(STAND, None, "2分ちょっとで、"),
        s(STAND, "stand_real_sheep", "全部終わった。"),
        J.black("{r}ハズレ。", dur=2.4),
        # ---- 帰り道とふり返り ----
        s(EVE, "walk_white_duck", "帰り道。", bgm={"file": JITAKU, "gain": -12, "fade": 1.0}),
        s(EVE, "sad_looking_away_tabby", "財布は軽い。"),
        s(EVE, "dance_trending_cat", "でも、なぜか足取りも軽い。"),
        s(EVE, "despair_dramatic_kitten", "使ったのは、8,000円。"),
        s(EVE, "huh_huh_cat", "予算は5,000円だった。"),
        s(EVE, "wave_waving_cat", "入場料200円で、"),
        s(EVE, "dance_edm_cat", "1日中叫べる場所は、"),
        s(EVE, "cocky_dj_cat", "ほかにない。"),
        s(EVE, "think_chin_paw_orange_cat", "今日、何をしたかと言われたら、"),
        s(EVE, "work_dog_staring_computer", "新聞を読んで、"),
        s(EVE, "stare_tabby_wide_eyes_cat", "馬を見て、"),
        s(EVE, "eat_crunchy_cat_luna", "モツ煮を食べて、"),
        s(EVE, "yell_orange_fat_cat", "叫んだだけ。"),
        s(NIGHT, "stare_lying_tabby_cat", "特別なことは、何もしてない。"),
        s(NIGHT, "sleepy_old_memories_cat", "でも、なんだか満たされている。"),
        s(NIGHT, "calmdown_dancing_cat", "誰かと予定を合わせなくてもいい。"),
        s(NIGHT, "dance_cute_dog", "好きな馬を選んで、"),
        s(NIGHT, "scream_phone_orange_cat", "好きなだけ叫んで、"),
        s(NIGHT, "walk_white_duck", "好きな時間に帰る。"),
        s(NIGHT, "snore_snoring_dog", "これがひとりのいいところだ。"),
        s(NIGHT, "film_phone_orange_white_cats", "寝る前に、来週の出馬表を見る。"),
        s(NIGHT, "punch_boxing_white_cat", "{r}来週こそ、取り返す。"),
        s(NIGHT, "blank_black_cat_zoning_out", "……先週も、同じことを言った。"),
        s(NIGHT, "calm_black_face_sheep", "こういう日曜日も、"),
        s(NIGHT, "excited_hodomoe_city_cat", "悪くないなと思う。", dur=3.6),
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
        J.run(cs, os.path.join(J.HERE, "out", "jidaraku_29_fuchu.mp4"), os.path.join(J.HERE, "out", "jidaraku_29_fuchu_preview"),
              only=None)
