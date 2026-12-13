"""アニメ設定3D 第5話「鬼を運べる箱の作り方」（鬼滅の刃）の台本（59秒）。
言い切り（だ・である）。出だしは「◯◯でも ◯◯すれば それはもう ◯◯だ。だが〜」。つなぎ言葉は だが・でも・しかし・ところが・とはいえ を混ぜる。
  木箱＋背負いひも → 中は鬼、日の光で消える → すき間なく囲む → 重い → 鬼に小さくなってもらう → 木が重い → 霧雲杉
  → 割れやすい → 岩漆 → 出られない → 前に扉 → 勝手に開く → 留め金 → 息苦しい → 空気穴 → 日がもれる → 布を張る → 中でぶつかる → 布団 → 肩が痛む → 太いひもと背当て → 雨 → 小さな屋根 → 完成
  → ただし 夜になると 中から勝手に出てくる
作中の設定（単行本2巻：霧雲杉という とても軽い木で作り、岩漆を塗って丈夫にした）をもとにする。箱のデザインそのものはまねない。
人物は出さない（出しても手や後ろ姿だけ）。言い回しは自分で書いたもの。声は VOICEVOX 青山龍星。"""

LINES = [
    dict(text="ただの木箱でも 背負いひもをつければ", scene="s01_box"),
    dict(text="それはもう 歩く部屋だ", scene="s01_box"),
    dict(text="だが 中にいるのは 鬼だ", scene="s02_sun"),
    dict(text="鬼は 日の光を浴びると 消えてしまう", scene="s02_sun"),
    dict(text="そこで すき間のない 板で囲み", scene="s03_seal"),
    dict(text="日の光を 一筋も 入れない", scene="s03_seal"),
    dict(text="しかし 人がひとり入る箱は", scene="s04_heavy"),
    dict(text="大きすぎて 背負えない", scene="s04_heavy"),
    dict(text="そこで 中の鬼に 体を小さくしてもらう", scene="s05_small"),
    dict(text="ところが 小さな箱でも 木が重い", scene="s06_wood"),
    dict(text="そこで とても軽い 杉の木を使う", scene="s07_sugi"),
    dict(text="これが 霧雲杉だ", scene="s07_sugi", label="霧雲杉", kana="コレガ'/キリクモ'スギダ"),
    dict(text="だが 軽い木は 割れやすい", scene="s08_crack"),
    dict(text="そこで 外側に 硬い漆を塗る", scene="s09_urushi"),
    dict(text="これが 岩漆だ", scene="s09_urushi", label="岩漆"),
    dict(text="でも 閉じこめたままでは 外に出られない", scene="s10_door"),
    dict(text="そこで 前に 開け閉めできる 扉をつける", scene="s10_door"),
    dict(text="しかし 扉が 勝手に開くと 日が入る", scene="s11_latch"),
    dict(text="そこで 留め金で しっかり閉じる", scene="s11_latch"),
    dict(text="とはいえ 中は 真っ暗で 息苦しい", scene="s12_air", kana="ト'ワイエ/ナ'カワ/マックラデ'/イキグルシ'イ"),
    dict(text="そこで 小さな 空気穴をあける", scene="s12_air"),
    dict(text="だが 穴から 日がもれる", scene="s13_mesh"),
    dict(text="そこで 穴に 布を張って 光だけ止める", scene="s13_mesh"),
    dict(text="ところが 走ると 中で 鬼がぶつかる", scene="s14_cushion"),
    dict(text="そこで 内側に 布団を敷く", scene="s14_cushion"),
    dict(text="でも 長い旅では 肩が痛む", scene="s15_strap"),
    dict(text="そこで 太いひもと 背当てをつける", scene="s15_strap"),
    dict(text="しかし 雨が降ると 中がぬれる", scene="s16_rain"),
    dict(text="そこで 上に 小さな屋根をつける", scene="s16_rain"),
    dict(text="これで 日の光も 雨も通さない", scene="s17_done"),
    dict(text="鬼を運べる箱の 完成だ", scene="s17_done"),
    dict(text="ただし", scene="s18_out"),
    dict(text="夜になると 中から 勝手に出てくる", scene="s18_out"),
]

TOTAL = 59.0
LEAD = 0.2
TAIL = 0.6
GAP = 0.22
SPEAKER = 13         # 青山龍星 ノーマル
PITCH = 0.0
INTONATION = 1.2
