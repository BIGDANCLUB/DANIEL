"""MI-001 第2版「布団から出れない時の便利グッズ5選」。
参考動画8本（items/ref/REPORT.md）に合わせた形：
- 1文ごとに声を作り、次の文へすぐ移る（GAP 0.06、グッズの変わり目だけ 0.2）。話す速さは早め。
- ため口・標準語。語尾の「よ」は使わない。発売時期は声でも言う。値段は字幕だけ。
- 1つのグッズは「番号・発売・名前 → 特長を4つ（使う動き）」。不満の文は入れない。1文に1カット以上、映像は使っている所がほとんど。
- 0秒は悩みの一言（hook）、約1秒でタイトル。
shot：その文で見せる画（film / compose 側で使う）。"""

TITLE_CALL = "布団から出れない時の便利グッズ5選"
HOOK = "さむっ…布団から出られない"

G = 0.2   # グッズの変わり目の間
# 各グッズの前の「不満」の文はなし（ユーザー指定）。その分、1つずつしっかり説明する。動画全体は50秒台。
LINES = [
    # 1 抱き枕
    dict(scene="s01", n=1, shot="page", text="1つ目、/今年9月に出た、/サンコーの/推しの温もり抱き枕"),
    dict(scene="s01", n=1, shot="K2", text="160センチで、/全身ぎゅっとできる"),
    dict(scene="s01", n=1, shot="L1", text="温度は3段階で、/いちばん高いと42度"),
    dict(scene="s01", n=1, shot="L2", text="バッテリーで動くから、/コンセントいらず"),
    dict(scene="s01", n=1, shot="prop", text="4時間で勝手に切れるから、/寝落ちしても安心", gap=G),
    # 2 ポッケ
    dict(scene="s02", n=2, shot="page", text="2つ目、/10月に出た、/サンコーの/おなかぽかぽかポッケ"),
    dict(scene="s02", n=2, shot="K3", text="おなかと手の甲を、/同時にあっためる"),
    dict(scene="s02", n=2, shot="L3", text="ボタンを留めると/ポケットになって、"),
    dict(scene="s02", n=2, shot="L4", text="手を入れたまま、/スマホが使える"),
    dict(scene="s02", n=2, shot="I3", text="ひざかけや/枕にもなる", gap=G),
    # 3 アームスタンド
    dict(scene="s03", n=3, shot="page", text="3つ目、/7月に出た、/エレコムの/Zアーム型スタンド"),
    dict(scene="s03", n=3, shot="L5", text="金属のクランプで、/ベッドのふちに/はさむだけ"),
    dict(scene="s03", n=3, shot="L6", text="曲げるだけで、/画面がちょうどいい所に"),
    dict(scene="s03", n=3, shot="prop", text="13インチの/タブレットにも使える"),
    dict(scene="s03", n=3, shot="K6", text="もう/手で持たなくていい", gap=G),
    # 4 XRグラス
    dict(scene="s04", n=4, shot="page", text="4つ目、/8月に出た、/VITUREの/XRグラス、/VITURE Pro 2"),
    dict(scene="s04", n=4, shot="L7", text="対応するスマホなどに/つなぐだけで、"),
    dict(scene="s04", n=4, shot="L8", text="寝たまま、/目の前が大画面"),
    dict(scene="s04", n=4, shot="prop", text="重さは/たった63グラム"),
    dict(scene="s04", n=4, shot="K7", text="ピントも/調整できる", gap=G),
    # 5 スマートリモコン
    dict(scene="s05", n=5, shot="page", text="5つ目、/先月出た、/SwitchBotの/スマートリモコン、/SwitchBot ハブ4"),
    dict(scene="s05", n=5, shot="L9", text="話しかけるだけで、/エアコンや電気が動く"),
    dict(scene="s05", n=5, shot="K8", text="スマートスピーカーは/いらない"),
    dict(scene="s05", n=5, shot="prop", text="ダイヤルでも、/温度を変えられる"),
    dict(scene="s05", n=5, shot="K9", text="起きる前に、/部屋をあっためておける", gap=G),
    # まとめ
    dict(scene="s06", shot="sum", text="全部、/布団から出ずに使える"),
    dict(scene="s06", shot="sum", text="どれがほしい？"),
]
READ = {"抱き枕": "だきまくら", "XR": "エックスアール", "VITURE Pro 2": "ヴィチュアー・プロツー", "VITURE": "ヴィチュアー", "SwitchBot ハブ4": "スイッチボット・ハブフォー", "SwitchBot": "スイッチボット", "Zアーム型": "ゼットアームがた"}

SPEAKER = 0          # 四国めたん あまあま（固定）
SPEED = 1.5
PITCH = 0.0
INTONATION = 1.15
LEAD = 0.0
GAP = 0.06
TAIL = 0.4
ITEMS = [
    dict(n=1, maker="サンコー", name="推しの温もり抱き枕", model="DKMH26AWH", price="7,980円", price_tag="参考価格", when="2026年9月発売",
         points=["長さ160cm", "約32・36・42℃の3段階", "4時間で自動オフ"],
         look="白い長い抱き枕（160×32cm、厚さ20cm）。端からUSB-Cのコードがモバイルバッテリーへ。市販の抱き枕カバーをかけられる"),
    dict(n=2, maker="サンコー", name="おなかぽかぽかポッケ", model="PKPC26AGY", price="6,980円", price_tag="参考価格", when="2026年10月発売",
         points=["おなかと手の甲の2か所", "ボタンでポケットに", "ひざかけ・枕にも"],
         look="ふわもこの小さいブランケットにベルト。腰に巻き、ボタンを留めると手を入れるポケットになる。色は灰色（型番のGYより。要確認）"),
    dict(n=3, maker="エレコム", name="Zアーム型スタンド/ベッドサイド", model="TB-WDSZARMTBK", price=None, price_tag=None, when="2026年7月発売",
         points=["ベッドにクランプでとめる", "たて・よこ どちらも", "4.6〜13インチ"],
         look="Z字に折れる細いアーム。根元は金属のクランプ、先はボールジョイントのホルダー。黒と白"),
    dict(n=4, maker="VITURE", name="VITURE Pro 2", model="", price="49,880円", price_tag="参考価格", when="2026年8月発売",
         points=["63gと軽い", "対応スマホなどにつなぐ", "視度調整つき"],
         look="サングラスのような黒い細いフレームのメガネ。つるの先からUSB-Cのコード"),
    dict(n=5, maker="SwitchBot", name="SwitchBot ハブ4", model="", price="19,980円", price_tag="定価", when="2026年11月発売",
         points=["話しかけて家電を操作", "2.8インチの画面", "ダイヤルで温度調整"],
         look="黒い本体（12.6×9.4×3.8cm）を机に斜めに置く。前に2.8インチの画面と回すダイヤル、ボタン"),
]
NOTE = "値段は2026年12月10日時点の発表・報道より"
