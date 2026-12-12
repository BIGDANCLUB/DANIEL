"""MI-002「朝、起きられない時の便利グッズ5選」。型は MI-001 第2版と同じ（items/SERIES.md）。
- 1文ごとに声を作り、次の文へすぐ移る。ため口・標準語、語尾の「よ」なし。発売時期は声で、値段は画面だけ。
- 紹介は「（発売時期）（メーカー名）の（商品名）」。上の帯は正式品名と品番。
- 商品の事実は 2026-12-12 に、メーカー発表と報道で確かめた物だけ（items/SERIES.md の MI-002 候補）。"""

TITLE_CALL = "朝、起きられない時の便利グッズ5選"
HOOK = "あと5分…"

G = 0.2   # グッズの変わり目の間
LINES = [
    # 1 ニトリ 目覚ましシーリングライト
    dict(scene="s01", n=1, text="1つ目、/先月出た、/ニトリの/目覚ましシーリングライト"),
    dict(scene="s01", n=1, text="起きる時間に向けて、/部屋の明かりが/ゆっくり明るくなる"),
    dict(scene="s01", n=1, text="明るくなり始めるのは、/30分前・20分前・10分前から/選べる"),
    dict(scene="s01", n=1, text="夜は、/ゆっくり暗くなる"),
    dict(scene="s01", n=1, text="スマホでも/操作できる", gap=G),
    # 2 SwitchBot カーテン4
    dict(scene="s02", n=2, text="2つ目、/12月15日に出る、/SwitchBotの/カーテン4"),
    dict(scene="s02", n=2, text="今のカーテンレールに/取りつけるだけ"),
    dict(scene="s02", n=2, text="決めた時間に、/カーテンが勝手に開く"),
    dict(scene="s02", n=2, text="朝日が入って、/部屋が明るくなる"),
    dict(scene="s02", n=2, text="電池だけ外して/充電できる", gap=G),
    # 3 MaGdget WakeUp Clock
    dict(scene="s03", n=3, text="3つ目、/今年5月に出た、/MaGdgetの/WakeUp Clock"),
    dict(scene="s03", n=3, text="アラームの10分前から、/ライトがだんだん明るくなる"),
    dict(scene="s03", n=3, text="音は、/20種類の環境音から/選べる"),
    dict(scene="s03", n=3, text="対応するスマホを/置くだけで、/充電もできる", gap=G),
    # 4 エレコム 白湯が作れるポータブルケトル
    dict(scene="s04", n=4, text="4つ目、/9月に出た、/エレコムの/白湯が作れるポータブルケトル"),
    dict(scene="s04", n=4, text="寝る前に/予約しておけば、"),
    dict(scene="s04", n=4, text="起きた時には、/お湯ができている"),
    dict(scene="s04", n=4, text="温度は/45度から100度まで、/6段階", gap=G),
    # 5 サンコー ニドネン（2022年の商品。「前からある」と言う）
    dict(scene="s05", n=5, text="5つ目、/前からある、/サンコーの/ニドネン"),
    dict(scene="s05", n=5, text="マットの上に/10秒立たないと、"),
    dict(scene="s05", n=5, text="アラームが/止まらない"),
    dict(scene="s05", n=5, text="好きな音楽も/アラームにできる"),
    dict(scene="s05", n=5, text="布団から出る、/最後のひと押し", gap=G),
    # まとめ
    dict(scene="s06", text="全部、/寝る前に/セットするだけ"),
    dict(scene="s06", text="どれがほしい？"),
]
READ = {"MaGdget": "マジェット", "WakeUp Clock": "ウェイクアップクロック", "SwitchBot": "スイッチボット",
        "カーテン4": "カーテンフォー", "白湯": "さゆ", "5月": "ごがつ"}

ITEMS = [
    dict(n=1, maker="ニトリ", name="目覚ましシーリングライト 8畳", model="MT302WF 8J", price="9,990円", price_tag="参考価格", when="2026年11月中旬発売"),
    dict(n=2, maker="SwitchBot", name="SwitchBot カーテン4", model="", price="11,980円〜", price_tag="参考価格", when="2026年12月15日発売"),
    dict(n=3, maker="シンシア（MaGdget）", name="MaGdget WakeUp Clock", model="", price="6,930円", price_tag="参考価格", when="2026年5月22日発売"),
    dict(n=4, maker="エレコム", name="ECLEAR 白湯が作れるポータブルケトル", model="HCL-KE01WH", price="6,980円", price_tag="参考価格", when="2026年9月中旬発売"),
    dict(n=5, maker="サンコー", name="強制目覚ましマットで二度寝知らず「ニドネン」", model="ALMCARSNA", price="5,280円", price_tag="参考価格", when="2022年4月発売"),
]
NOTE = "値段は2026年12月12日時点の発表・報道より"

SPEAKER = 0          # 四国めたん あまあま（固定）
SPEED = 1.5
PITCH = 0.0
INTONATION = 1.15
LEAD = 0.0
GAP = 0.06
TAIL = 0.4
