"""アニメ設定3D 第2話「速く滑れるスキー板の作り方」の台本（59秒）。
第1話と同じ「困ったこと → だからこう作る → これが○○です」の型。最後は「ただし 止まれません」で落とし、頭へループ。
登場人物は、黒いマントに模様のない白いお面の汎用の人物（特定のキャラクターの模様・配色はまねしない）。
内容は実際のスキー板のしくみ：ソール（ポリエチレン）、ストラクチャー（水を逃がすみぞ）、ワックス、エッジ、長く重い板、クローチング。
声は VOICEVOX 青山龍星（第1話と同じ）。行の中の空白は字幕の区切りだけで、読まない。"""

LINES = [
    # 1) 木の板 → ソール
    dict(text="木の板で 雪山を滑ると", scene="s01_wood", kana="キ'ノ/イ'タデ/ユキヤマオ'/スベ'ルト"),
    dict(text="雪がくっついて 進みません", scene="s01_wood"),
    dict(text="これでは 遊べません", scene="s01_wood"),
    dict(text="そこで 板の底を", scene="s02_sole"),
    dict(text="つるつるの プラスチックにします", scene="s02_sole"),
    dict(text="雪とのこすれが へります", scene="s02_sole"),
    dict(text="これがソールです", scene="s03_sole_label", label="ソール"),
    # 2) とけた水が吸いつく → ストラクチャー
    dict(text="でも 速く滑ると", scene="s04_melt"),
    dict(text="雪がとけて 水になり", scene="s04_melt"),
    dict(text="板に 吸いつきます", scene="s04_melt"),
    dict(text="まるで ブレーキです", scene="s04_melt"),
    dict(text="そこで 細かいみぞを彫って", scene="s05_structure"),
    dict(text="水を 逃がします", scene="s05_structure"),
    dict(text="これがストラクチャーです", scene="s06_structure_label", label="ストラクチャー"),
    # 3) ワックス
    dict(text="まだ 雪とこすれるので", scene="s07_wax"),
    dict(text="ワックスを アイロンでとかして", scene="s07_wax"),
    dict(text="底に しみこませます", scene="s07_wax"),
    dict(text="水をはじいて よく滑ります", scene="s07_wax"),
    # 4) 横すべり → エッジ
    dict(text="次は 曲がるとき", scene="s08_skid"),
    dict(text="板が 横にすべります", scene="s08_skid"),
    dict(text="スピードが 落ちてしまいます", scene="s08_skid"),
    dict(text="そこで ふちに 鉄の刃をつけます", scene="s09_edge"),
    dict(text="これがエッジです", scene="s09_edge", label="エッジ"),
    dict(text="かたい雪でも 曲がれます", scene="s09_edge"),
    # 5) ガタガタ → 長く重い板
    dict(text="でも もっと速くなると", scene="s10_chatter"),
    dict(text="板が ガタガタゆれます", scene="s10_chatter"),
    dict(text="まっすぐ 進めません", scene="s10_chatter"),
    dict(text="だから 板を長く 重くします", scene="s11_long"),
    dict(text="大会用は 2m以上です", scene="s11_long", over="2m以上", kana="タイカイヨ'オワ/ニメ'エトル/イジョ'オデス"),
    # 6) 空気 → クローチング
    dict(text="最後は 空気のじゃまです", scene="s12_air"),
    dict(text="速いほど 空気が壁になります", scene="s12_air"),
    dict(text="そこで 体を小さく丸めます", scene="s13_tuck"),
    dict(text="これがクローチングです", scene="s13_tuck", label="クローチング", kana="コレガ'/クロオ'チングデス"),
    # 7) 完成 → 止まれない
    dict(text="おめでとうございます", scene="s14_fast"),
    dict(text="時速150kmで 滑れる板の完成です", scene="s14_fast", over="時速150km",
         kana="ジソク'/ヒャクゴジュッ'キロデ/スベレ'ル/イタノ'/カンセエデ'ス"),
    dict(text="ただし", scene="s15_stop"),
    dict(text="止まれません", scene="s15_stop"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 0.6
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
