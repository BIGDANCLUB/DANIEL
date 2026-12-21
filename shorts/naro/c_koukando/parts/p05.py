"""第5章 マイナスの先輩。前後の間は WAV に合わせても残す。"""

from parts import APP, BOY, GIRL
from parts.p02 import D, N, T
from parts.p03 import beat
from parts.p03 import reading as previous_reading
from parts.p04 import SUN
from parts.p04 import VOICES as PREVIOUS

RENDERER = "festival"
K = "九条"
SHOW, WING, GYM, HALL = "体育館・発表", "舞台そで", "体育館・朝", "ろうか・夕日"
VOICES = {
    **PREVIOUS,
    K: (
        "Algieba",
        "18歳の日本人男子高校生。さわやかで自信のある、よく通る声。人気者らしく、少し芝居がかっている。",
    ),
}


def reading(text):
    for token, kana in (
        ("10日", "とおか"),
        ("10秒", "じゅうびょう"),
        ("20万円", "にじゅうまんえん"),
        ("20個", "にじゅっこ"),
        ("2週間", "にしゅうかん"),
        ("2年", "にねん"),
        ("3年生", "さんねんせい"),
        ("5時", "ごじ"),
        ("マイナス50", "まいなすごじゅう"),
        ("マイナス80", "まいなすはちじゅう"),
        ("−50", "まいなすごじゅう"),
        ("−80", "まいなすはちじゅう"),
        ("3", "さん"),
        ("九条", "くじょう"),
        ("昨日", "きのう"),
        ("明日", "あした"),
        ("今日", "きょう"),
    ):
        text = text.replace(token, kana)
    return previous_reading(text)


def line(fx, seconds, who, words, tone, start=0.14):
    pause = max(0.12, seconds - start - round(len(reading(words)) / 5.5, 3) - 0.001)
    return fx, who, words, tone, start, pause


A = [
    line("paint5", 3.25, N, "文化祭まで、あと10日。", "穏やかに", 0.75),
    line(
        "blue",
        5.25,
        N,
        "白雪さんのほっぺたには、今日も絵の具がついている。",
        "やさしく",
    ),
    line("quiet", 2.5, N, "もう、言わないことにした。", "苦笑して"),
    line("slide", 2.5, "女子A", "きゃー！　九条先輩！", "歓声"),
    line("idol", 2.5, "女子B", "今日もかっこいい……！", "うっとり"),
    line("greet", 4.0, K, "やあ、がんばってるね。委員長の九条だ。", "爽やかに"),
    line("senior", 2.75, N, "九条先輩。3年生。", "淡々と"),
    line("popular", 4.0, N, "文化祭の委員長で、学校一の人気者。", "感心して"),
    line("invite", 4.5, K, "白雪さん。ステージの司会、ぼくとやらない？", "華やかに"),
    line("pretty", 2, K, "きみなら、絵になる。", "自信満々"),
    line("job", 3.25, GIRL, "え……でも、わたしは看板の係で。", "戸惑って"),
    line("leaveit", 3.25, K, "そんなのは、彼にまかせればいい。", "軽く"),
    line("who", 2.75, K, "ねえ、きみ。……だれだっけ。", "無邪気に"),
    beat("minus50", 2.25),
    line("minusword", 2, N, "マイナス。", "絶句", 0.55),
    line("below", 3.75, N, "はじめて見た。ゼロより下が、あるのか。", "困惑"),
    line("ten", 4.0, N, "会って10秒で、マイナス50。", "呆然"),
    line("why", 2.5, N, "ぼくは、なにをしたんだ。", "ぼそっと"),
    line("upgrade", 2.75, APP, "レベルが上がりました。", "明るく", 0.7),
    line(
        "ability",
        5.0,
        APP,
        "ほかの人どうしの好感度が、見えるようになります。",
        "明瞭に",
    ),
    line("three", 4.0, N, "先輩から、白雪さんへ。……3。", "最後に驚いて", 0.7),
    line("only", 3.0, N, "あんなにほめているのに、3？", "疑って"),
    line("compare", 3.75, N, "通学路の、知らない人より、少しだけ上。", "冷静に"),
    line("lie", 2.75, N, "この人は、ウソをついている。", "低く"),
    beat("leaves", 2),
    line("sigh", 2, GIRL, "……ふう。", "息を吐く"),
    line("okay", 2.25, BOY, "だいじょうぶ、ですか。", "気遣って"),
    line("used", 3, GIRL, "うん。へいき。いつものことだから。", "笑ってごまかす"),
]
B = [
    line("sketch", 2.75, N, "白雪さんは毎日、", "やさしく", 0.8),
    line("pages", 3.5, N, "看板のあとにノートを書いていた。", "穏やかに"),
    line("whats", 2, BOY, "それ、なんですか。", "興味津々"),
    line("plan", 2, GIRL, "ステージの企画。", "弾んで"),
    line("stars", 3.75, GIRL, "体育館を暗くして、天井に星をうつすの。", "楽しそう"),
    line("dream", 3.25, GIRL, "「星空のステージ」。……へんかな。", "少し不安"),
    line("good", 2.5, BOY, "いいと、思います。", "心から", 0.7),
    line("hug", 4.25, GIRL, "ほんと？　じゃあ、明日、先輩に出してみる。", "嬉しそう"),
]
SHOWTIME = [
    beat("assembly", 2.75),
    line("claim", 3.5, K, "今年のステージ企画は、ぼくが考えた。", "堂々と"),
    line("stolen", 2.75, K, "「星空のステージ」だ。", "高らかに", 0.62),
    line("wow", 2, "男子A", "すげえ！", "興奮"),
    line("admire", 2, "女子A", "さすが九条先輩！", "歓声"),
    beat("stiff", 2),
    line("mine", 3.25, GIRL, "それ……わたしが書いた……。", "声が震える", 0.65),
    line("written", 4.5, N, "白雪さんが毎日、ノートに書いていた企画だ。", "信じられず"),
    line("beside", 2.5, N, "ぼくは、となりで見ていた。", "確信して"),
]
SIDE = [
    beat("curtain", 2),
    line(
        "whisper",
        5.0,
        K,
        "きみの名前より、ぼくの名前のほうが、通りやすいんだ。",
        "小声で、冷たく",
    ),
    line("understand", 2, K, "分かるよね？", "小声で、冷たく"),
    line("mask", 2.5, GIRL, "……はい。", "かすかに", 1.5),
    line("smiling", 2.75, N, "白雪さんは、笑っていた。", "静かに"),
    line("schoolface", 2.5, N, "いつもの、教室の笑顔で。", "切なく"),
    line("know", 2.75, N, "でも、ぼくはもう知っている。", "確信して"),
    line("forced", 3.5, N, "あれは、がまんしているときの顔だ。", "苦しげに"),
    beat("grip", 2.25),
]
C = [
    beat("broken", 3),
    line("accuse", 2.75, T, "だれだ、これをこわしたのは！", "厳しく"),
    line("price", 3.0, T, "20万円もするんだぞ！", "強く"),
    line("handup", 2.5, K, "先生。言いにくいんですが。", "しおらしく"),
    line(
        "blame", 5.0, K, "きのう、最後までのこっていたのは、白雪さんです。", "はっきり"
    ),
    beat("gaze", 2),
    line("pale", 3.0, GIRL, "ち、ちがいます。わたしは……。", "震えながら"),
    line("really", 2, "男子A", "え、白雪さんが？", "疑って"),
    line("no", 2, "女子B", "うそ……。", "小さく"),
    line("plunge", 3.5, N, "数字が、落ちていく。", "息をのんで", 1.3),
    line("innocent", 3.75, N, "白雪さんは、なにもしていないのに。", "悔しげに"),
    beat("bond", 2),
    line(
        "invisible", 4.25, N, "ぼくは目立たない。名前も、覚えられていない。", "自信なく"
    ),
    line("risk", 3.75, N, "前に出たら、きっと数字はもっと下がる。", "ためらって"),
    beat("clench", 2),
    line("resolve", 3.5, N, "でも──数字なんか、どうでもいい。", "決意"),
]
DIALOGUE = [
    line("shout", 2.25, BOY, "ちがいます！", "力いっぱい", 0.4),
    beat("turnall", 2.5),
    line("um", 2, T, "きみは……ええと。", "戸惑い"),
    line("name", 2, BOY, "2年の、委員です。", "緊張"),
    line(
        "alibi",
        5.25,
        BOY,
        "白雪さんはきのう、ぼくといっしょに5時に帰りました。",
        "真剣に",
    ),
    line("logbook", 4.0, BOY, "委員会室のカギの記録に、のこっています。", "毅然と"),
    beat("time", 2.5),
    line("deny", 3.25, K, "そんなもの、あとから書けるだろう。", "焦って"),
    line(
        "truth",
        5.25,
        BOY,
        "それから、「星空のステージ」は、白雪さんの企画です。",
        "堂々と",
    ),
    line("proof", 3.25, BOY, "これ、2週間前の写真です。", "はっきり"),
    beat("photo", 3.5),
    line(
        "panic5", 4.0, GIRL, "そ、その写真は、消してって言ったのに……！", "赤面して早口"
    ),
    beat("laugh", 2),
    line("call", 2, T, "九条。", "低く短く", 0.7),
    line("lastnight", 3.75, T, "きのうの夜、体育館のカギを借りたのは、", "厳かに"),
    line("alone", 2.25, T, "おまえだけだな。", "念を押す", 0.6),
    beat("crack", 2),
    line("tsk", 2, K, "……ちっ。", "小さな舌打ち", 0.8),
    beat("lost", 3.25),
    line("eighty", 2, N, "マイナス80。", "淡々と"),
    line("unafraid", 3.25, N, "ふしぎと、ぜんぜんこわくなかった。", "晴れやかに"),
]
E = [
    beat("soar", 3.5),
    line("dash", 3.75, D, "おまえ、やるじゃん！　見直した！", "駆け寄って", 0.72),
    line("bread5", 4.0, N, "パン20個ぶんくらい、一気に上がった。", "おかしそうに"),
    line("askname", 2, T, "きみ、名前は。", "やさしく", 0.75),
    line("first", 3.5, N, "先生が、はじめてぼくの名前を聞いた。", "しみじみ"),
]
DUSK = [
    beat("hall", 3),
    line("how", 2.5, GIRL, "……どうして、分かったの？", "おずおず"),
    line("somehow", 2, BOY, "なんとなく。", "照れて", 0.76),
    line("because", 4.0, BOY, "白雪さんが、がまんしてる顔だったから。", "やさしく"),
    beat("widen", 2.5),
    line(
        "noticed",
        5.25,
        GIRL,
        "……そんなの、だれにも気づかれたこと、なかったのに。",
        "胸いっぱいに",
    ),
    beat("tears", 2.5),
    line("thanks", 3, GIRL, "ありがとう。", "涙まじりの笑顔", 0.8),
    line("constant", 3, N, "数字は、100のまま。", "静かに"),
    line("mystery", 3, N, "それなのに、どうしてだろう。", "照れながら"),
    line("larger", 5, N, "昨日より、ずっと大きく見えた。", "余韻を残す", 0.54),
]
SCENES = [
    (SUN, A + B),
    (SHOW, SHOWTIME),
    (WING, SIDE),
    (GYM, C + DIALOGUE + E),
    (HALL, DUSK),
]
SOUNDS = {
    "minus50": ((0.62, "buzzer"),),
    "lost": ((1.1, "buzzer"),),
    "turnall": ((0.04, "impact"),),
    "plunge": ((0.88, "fall"),),
    "soar": ((0.88, "rise"),),
    "dash": ((1.05, "rise"),),
    "askname": ((1.05, "rise"),),
}


def lead(fx, who):
    return who or fx
