"""アニメ設定3D 第1話「巨人に破られない壁の作り方」（進撃の巨人）の台本（59.0秒＝参考元と同じ長さ）。
参考元（空飛ぶ冷蔵庫「巨人に破られない壁の作り方」）と同じ順番・同じ「困ったこと → だからこう作る → これが○○です」の型。
言い回しは自分で書いたもの（参考元の文章はそのまま使わない）。キャラクターは出さず、巨人はブロック体の汎用の巨人で表す。
作中の設定：巨人は3〜15m級が多い／超大型は約60m／壁の高さ50m／壁はマリア・ローゼ・シーナの3重／突出区で巨人を集める／壁上固定砲。
声は VOICEVOX 青山龍星（作り方シリーズと同じ）。"""

LINES = [
    # 1) 木の柵（最初の5秒は強く動かす）
    dict(text="木の柵で 町を囲めば", scene="s01_fence", kana="キ'ノ/サ'クデ/マ'チオ/カコ'メバ"),
    dict(text="巨人よけの壁になります", scene="s01_fence"),
    dict(text="でも 15mの巨人なら", scene="s02_jump", kana="デモ'/ジュウゴメ'エトルノ/キョジンナラ'"),
    dict(text="柵なんて 一歩です", scene="s02_jump", kana="サクナ'ンテ/イ'ッポデス"),
    # 2) 50mの石の壁
    dict(text="そこで 高さ50m", scene="s03_wall", kana="ソコデ'/タ'カサ/ゴジュウメ'エトル"),
    dict(text="厚さ10mの", scene="s04_thick", kana="アツサ'/ジュウメ'エトルノ"),
    dict(text="石の壁で 囲みます", scene="s04_thick"),
    dict(text="巨人の 3倍の高さです", scene="s05_x3", over="×3"),
    # 3) 長すぎて見張れない → 突出区
    dict(text="ただ この壁", scene="s06_ring"),
    dict(text="1周 3200kmもあります", scene="s06_ring", over="1周 3200km", kana="イッシュウ'/サンゼンニヒャクキロ'モ/アリマ'_ス"),
    dict(text="全部は 見張れません", scene="s07_watch"),
    dict(text="そこで 門を 外へ張り出し", scene="s08_district"),
    dict(text="人を住ませます", scene="s08_district"),
    dict(text="巨人は 人に寄ってくるので", scene="s09_gather"),
    dict(text="ここに 集まります", scene="s09_gather"),
    dict(text="これが突出区です", scene="s10_label", kana="コレガ'/トッシュツ'クデス", label="突出区"),
    # 4) 真下にはりつく → 壁上固定砲
    dict(text="集まった巨人は", scene="s11_cling"),
    dict(text="壁の下に はりつきます", scene="s11_cling"),
    dict(text="壁に レールをしき", scene="s12_rail"),
    dict(text="真下を向く 大砲を並べます", scene="s12_rail"),
    dict(text="これが壁上固定砲です", scene="s13_fire", kana="コレガ'/ヘキジョウ'/コテイホ'オデス", label="壁上固定砲"),
    # 5) 60mの巨人 → 3重の壁
    dict(text="ところが 壁より大きい", scene="s14_peek"),
    dict(text="60mの巨人が", scene="s14_peek", kana="ロクジュウメ'エトルノ/キョジンガ'"),
    dict(text="門を 蹴り破ります", scene="s15_kick"),
    dict(text="だから 壁を3重にして", scene="s16_triple"),
    dict(text="1枚 破られても", scene="s17_inside"),
    dict(text="次の壁で 止めます", scene="s17_inside"),
    dict(text="外から マリア ローゼ シーナです", scene="s18_names"),
    # 6) なだれこむ → 大岩
    dict(text="破られた門から", scene="s19_rush"),
    dict(text="巨人が 入ってきます", scene="s19_rush"),
    dict(text="そこで 大岩で", scene="s20_rock"),
    dict(text="門を ふさぎます", scene="s20_rock"),
    # 7) 外に巨人がいて門を開けられない → 巨人駆逐装置
    dict(text="でも 外に巨人がいると", scene="s21_trap"),
    dict(text="門を 開けられません", scene="s21_trap"),
    dict(text="そこで 外に 檻を作り", scene="s22_cage", kana="ソ'コデ/ソ'トニ/オリ'オ/ツク'リ"),
    dict(text="人を おとりにして", scene="s22_cage"),
    dict(text="巨人を 誘い込み", scene="s23_lure"),
    dict(text="真上から", scene="s24_hammer"),
    dict(text="巨大な杭を 落とします", scene="s24_hammer", kana="キョ'ダイナ/ク'イオ/オトシマ'_ス"),
    dict(text="これが巨人駆逐装置です", scene="s25_label", kana="コレガ'/キョジンクチクソ'オチデス", label="巨人駆逐装置"),
    # 8) 完成 → 壁の中には…
    dict(text="おめでとうございます", scene="s26_final"),
    dict(text="破られない壁の完成です", scene="s26_final"),
    dict(text="ただし 壁の中には", scene="s27_face"),
    dict(text="巨人が 詰まっています", scene="s27_face"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 0.6
GAP = 0.2
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
