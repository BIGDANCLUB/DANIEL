"""自堕落シリーズ #29：30代独身男、日曜日に府中の東京競馬場で熱中する（11/29 ユーザー指定）。約5分。

python3 catmeme/jidaraku_29_fuchu.py → out/jidaraku_29_fuchu.mp4
- 11/29 ユーザー指定：参考動画3〜11（30代女の休日にイオン）の作りをまねる → jidaraku.STYLE = "ref2"
  （明朝体の1行字幕・句読点あり・オチは赤・猫は小さめでゆっくり大きく・猫の切り替えはふわっと・場所が変わると暗転・
  ためる所は猫なし・山場は真っ暗＋ドーン → 群れで踊る・料理の写真は出さない）
  文章：ひとりごと・ためて落とす・自分へのツッコミと言い訳・大げさな言い換え・最後は1日のふり返り（research/bench_jidaraku_style_20261129.md）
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
GATE, STAND, PADDOCK, TRACK, FOOD, HORSE = "kb01_gate", "kb02_stand", "kb03_paddock", "kb04_track", "kb05_food", "f_horse"
J.HOLD = 2
J.LOOPS = 1
J.SUB_SEC = (2.5, 3.3)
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
        s(ROOM, "sad_black_dog", "貯金も、ほぼなし。"),
        s(ROOM, "talk_orange_white_sitting_cat", "今日は待ちに待った日曜日。"),
        s(ROOM, None, "予定は……"),
        s(ROOM, "surprise_big_pupils_cat", "{r}府中に行く。", se={"f": "don_hit", "gain": -4}),
        s(ROOM, "read_book_orange_kitten", "府中といえば、東京競馬場。"),
        s(ROOM, "flip_emo_cat_hair", "これをギャンブルだと思う人もいるだろう。"),
        s(ROOM, "rizz_cat_rizz", "でも私にとっては、"),
        s(ROOM, "showoff_gojo_cosplay_cat", "日曜日の聖地である。"),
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
        # ---- 到着 ----
        s(GATE, "excited_hodomoe_city_cat", "着きました。東京競馬場。"),
        s(GATE, "stare_big_eyes_tabby_kitten", "相変わらずデカくて圧倒されるなぁ。"),
        s(GATE, "dance_three_kittens", "来るたびに、少年に戻る。"),
        s(GATE, "think_bike_front_seat_cat", "まず手始めに……"),
        # ---- パドック ----
        s(PADDOCK, "peek_what_happen_cat", "パドックへ。"),
        s(PADDOCK, "stare_interviewer_cat", "馬を見る。"),
        s(PADDOCK, "talk_orange_white_sitting_cat", "毛ヅヤがいい。"),
        s(PADDOCK, "flip_emo_cat_hair", "歩き方が力強い。"),
        s(PADDOCK, "rizz_cat_rizz", "……と言ってみたものの、"),
        s(PADDOCK, "blank_black_cat_zoning_out", "{r}正直、違いはわからない。"),
        s(PADDOCK, "think_bike_front_seat_cat", "でも、なんとなくこの子だと思う。"),
        s(PADDOCK, "slack_nail_filing_cat", "根拠はない。"),
        s(PADDOCK, "smug_squint_bicolor_cat", "根拠がないほうが、当たる気がする。"),
        # ---- 1レース目 ----
        s(STAND, "work_typing_cat", "マークシートを塗る。", bgm={"file": PASTEL, "gain": -14, "fade": 0.8}),
        s(STAND, "money_counting_cream_cat", "単勝、500円。"),
        s(STAND, "stare_aloha_gray_cat", "小さく賭けて、大きく叫ぶ。"),
        s(STAND, "rizz_cat_rizz", "これが大人の楽しみ方だ。"),
        s(STAND, "stare_standing_marmot", "ファンファーレが鳴る。", se={"f": "fanfare_pararappara", "gain": -6}),
        s(STAND, "listen_dancing_dog", "周りのおじさんたちが、"),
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
        # ---- ごはん ----
        s(FOOD, "walk_approaching_orange_cat", "勝ったので、ご褒美。", bgm={"file": HIRU, "gain": -14, "fade": 0.8}),
        s(FOOD, "eat_crunchy_cat_luna", "競馬場のモツ煮。"),
        s(FOOD, "eat_pop_cat", "そしてビール。"),
        s(FOOD, "talk_orange_white_sitting_cat", "昼から飲むビールは、"),
        s(FOOD, "stare_aloha_gray_cat", "どうしてこんなにおいしいのか。"),
        s(FOOD, "realize_wet_cat_stare", "…うまい。"),
        s(FOOD, "eat_crunchy_cat_luna", "モツがやわらかい。"),
        s(FOOD, "dance_tabby_standing_cat", "七味をかけて、もう一口。"),
        # ---- 調子に乗る ----
        s(STAND, "mock_swinging_cat", "調子に乗って、", bgm={"file": NANDE, "gain": -14, "fade": 0.8}),
        s(STAND, "money_counting_cream_cat", "次のレースは2,000円。"),
        s(HORSE, "angry_shooting_cat", "差せ！"),
        s(HORSE, "rage_talking_cat", "差せーー！！"),
        s(HORSE, None, "……"),
        s(HORSE, "sad_banana_cat_cry", "{r}差せなかった。"),
        s(STAND, "confused_i_dont_know_cat", "そこから3レース、"),
        s(STAND, "despair_dramatic_kitten", "2着と3着を行ったり来たり。"),
        s(STAND, "huh_huh_cat", "惜しい。全部惜しい。"),
        s(STAND, "blank_black_cat_zoning_out", "でも惜しいは、"),
        s(STAND, "sad_black_dog", "払い戻されない。"),
        # ---- メインレース ----
        s(TRACK, None, "そして、メインレース。", bgm={"file": PASTEL, "gain": -14, "fade": 0.8}),
        s(TRACK, "money_counting_orange_cat", "残りの予算は、1,500円。"),
        s(TRACK, "angry_aiming_cat", "全部いく。"),
        s(TRACK, "stare_big_eyes_tabby_kitten", "私は意志の弱い男。"),
        s(TRACK, "punch_boxing_white_cat", "そう簡単には諦めない。"),
        s(STAND, "scream_standing_marmot", "スタンドが揺れるほどの歓声。", se={"f": "cheer_applause", "gain": -10}),
        s(HORSE, "rage_talking_cat", "いけーー！！"),
        s(STAND, None, "2分ちょっとで、"),
        s(STAND, "stand_real_sheep", "全部終わった。"),
        J.black("{r}ハズレ。", dur=2.4),
        # ---- 帰り道とふり返り ----
        s(EVE, "walk_white_duck", "帰り道。", bgm={"file": JITAKU, "gain": -12, "fade": 1.0}),
        s(EVE, "sad_black_dog", "財布は軽い。"),
        s(EVE, "dance_tabby_standing_cat", "でも、なぜか足取りも軽い。"),
        s(EVE, "talk_orange_white_sitting_cat", "今日、何をしたかと言われたら、"),
        s(EVE, "read_book_orange_kitten", "新聞を読んで、"),
        s(EVE, "stare_interviewer_cat", "馬を見て、"),
        s(EVE, "eat_pop_cat", "モツ煮を食べて、"),
        s(EVE, "scream_standing_marmot", "叫んだだけ。"),
        s(NIGHT, "stare_lying_tabby_cat", "特別なことは、何もしてない。"),
        s(NIGHT, "sleepy_old_memories_cat", "でも、なんだか満たされている。"),
        s(NIGHT, "flip_emo_cat_hair", "誰かと予定を合わせなくてもいい。"),
        s(NIGHT, "dance_three_kittens", "好きな馬を選んで、"),
        s(NIGHT, "rizz_cat_rizz", "好きなだけ叫んで、"),
        s(NIGHT, "walk_approaching_orange_cat", "好きな時間に帰る。"),
        s(NIGHT, "realize_wet_cat_stare", "これがひとりのいいところだ。"),
        s(NIGHT, "sleepy_sleepy_cat", "来週もまた、府中に行こう。"),
        s(NIGHT, "calm_black_face_sheep", "こういう日曜日も、"),
        s(NIGHT, "excited_hodomoe_city_cat", "悪くないなと思う。", dur=3.6),
        J.end_card(),
    ]


def place(cs):
    J.diversify(cs)
    J.auto_tempo(cs)
    return cs


if __name__ == "__main__":
    cs = place(cuts())
    if os.environ.get("LEN"):
        print(len(cs), round(sum(c["dur"] for c in cs), 1))
    else:
        J.run(cs, os.path.join(J.HERE, "out", "jidaraku_29_fuchu.mp4"), os.path.join(J.HERE, "out", "jidaraku_29_fuchu_preview"),
              only=None)
