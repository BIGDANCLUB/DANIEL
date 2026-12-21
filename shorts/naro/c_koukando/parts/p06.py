"""第6章　星のキーホルダー。無言の芝居は beat、長いモノローグは句点で切る。"""

from parts import APP, BOY, GIRL, NIGHT
from parts.p02 import N
from parts.p03 import beat
from parts.p04 import SUN
from parts.p05 import VOICES as PREVIOUS
from parts.p05 import reading as previous_reading

RENDERER = "keepsake"
LAD, LASS = "小さいあなた", "小さいまどか"
FAIR, ROOM = "夏祭りの夜", "まどかの部屋"
VOICES = {
    **PREVIOUS,
    LAD: ("Laomedeia", "7歳の日本人の男の子。元気でやさしい、高めの声。"),
    LASS: ("Leda", "7歳の日本人の女の子。小さくて、たどたどしい声。"),
}


def reading(text):
    for word, kana in (
        ("10年前", "じゅうねんまえ"),
        ("7さい", "ななさい"),
        ("1年以上", "いちねんいじょう"),
        ("1年", "いちねん"),
        ("1日", "いちにち"),
        ("星", "ほし"),
        ("昨日", "きのう"),
        ("心ぞう", "しんぞう"),
    ):
        text = text.replace(word, kana)
    return previous_reading(text.lstrip("…"))


def line(fx, seconds, who, words, tone, start=0.38):
    pause = max(0.25, seconds - start - round(len(reading(words)) / 5.5, 3) - 0.001)
    return fx, who, words, tone, start, pause


A = [
    line(
        "tidy", 5.5, N, "その日の夕方。二人で、委員会室を片づけていた。", "静かに", 0.6
    ),
    line("grateful", 3.5, GIRL, "今日は、ありがとう。", "やさしく"),
    beat("listen", 2.0),
    line("cool", 4, GIRL, "……かっこよかった。", "照れて", 1.1),
    beat("slip", 2.0),
    line("fluster", 3.75, BOY, "い、いや。ぼくは、ただ……。", "口ごもる"),
    beat("lift", 3.25),
    beat("floor", 2.75),
    line("fallen", 2.75, BOY, "落としたよ。", "気づいて"),
    beat("pickup", 2.5),
    line("palm", 3.5, BOY, "……あれ。これ。", "ふしぎそうに", 0.87),
    line("old", 3.25, N, "星のキーホルダー。", "しみじみ"),
    line(
        "familiar",
        5.75,
        N,
        "見おぼえがある。むかし、ぼくが持っていたものと、同じだ。",
        "思い出す",
        0.16,
    ),
    beat("pin", 3),
    line("lonely", 5, GIRL, "……やっぱり、覚えてないよね。", "さびしく笑う", 0.93),
    beat("sunstar", 4.25),
]
B = [
    line("lanterns", 5, N, "10年前。7さいの夏。", "なつかしく", 1),
    beat("crowd6", 2.25),
    line("lostgirl", 4.75, N, "お祭りで、泣いている女の子を見つけた。", "しずかに"),
    line("crouch", 3.75, LAD, "どうしたの？　迷子？", "心配そうに", 1.1),
    line("crying", 4.25, LASS, "……おかあさんが、いないの。", "涙声で", 0.87),
    line("promise", 4.5, LAD, "だいじょうぶ。いっしょに、さがそう。", "励ます"),
    beat("search", 3),
    line("gift", 3, LAD, "これ、あげる。", "にっこり", 0.77),
    beat("new", 2.75),
    line("guide", 5.0, LAD, "星を持ってたら、もう、迷わないんだって。", "得意げに"),
    beat("accept", 3),
    line("reflection", 3.25, LASS, "……ほんと？", "そっと尋ねる", 1.2),
    line("yes", 2.5, LAD, "ほんと。", "はっきり"),
    beat("walk6", 4.0),
    beat("trip", 2.25),
    beat("catch", 2.75),
    line("often", 2.75, LAD, "きみ、よくころぶね。", "やさしく笑う"),
    line("firstsmile", 4, LASS, "……うん。", "はっきり、照れて", 1.1),
    beat("launch", 2.5),
    beat("river", 5.5),
    beat("wonderboy", 3.0),
    line("pretty6", 4, LASS, "……きれい。", "うっとり", 1.32),
    beat("mother", 3),
    beat("run6", 2.5),
    line("name", 4.25, LASS, "ねえ！　なまえ、おしえて！", "元気に呼ぶ", 1.22),
    beat("inaudible", 3.5),
    line("drowned", 4.25, N, "ぼくの名前は、花火の音で消えた。", "しみじみ"),
    beat("goodbye", 4.5),
]
C = [
    beat("return6", 3.75),
    line("remember", 3.75, BOY, "あのときの……迷子の子。", "息をのむ", 0.69),
    line("nod", 2.75, GIRL, "うん。", "穏やかにはっきり", 0.78),
    line("silent", 3.5, GIRL, "名前は、聞こえなかったの。", "なつかしそうに"),
    line("always", 3.75, GIRL, "でも、顔は、ずっと覚えてた。", "ほほえむ"),
    line("entrance6", 3.75, GIRL, "高校の入学式で見つけたとき、", "うれしそうに"),
    line("heart6", 3.75, GIRL, "心ぞうが、止まるかと思った。", "息をひそめる"),
    line("year", 4.5, BOY, "入学式って……1年以上、前？", "おどろく"),
    beat("nodagain", 2.5),
    line("wish", 4.25, GIRL, "ずっと、話しかけたかった。", "せつなく"),
    line("clumsy", 3.5, GIRL, "でも、わたし、ドジだから。", "照れ笑い"),
    line(
        "fear", 5.25, GIRL, "へんなところを見せたら、きらわれると思って。", "ためらって"
    ),
]
TRAINING = [
    line("mirror", 4, GIRL, "だから、練習したの。", "まじめに"),
    beat("practice", 2.5),
    line("study", 3.75, GIRL, "勉強も。笑顔も。ぜんぶ。", "ひとつずつ"),
    beat("doze", 3.0),
    line(
        "balance",
        5.75,
        GIRL,
        "あなたの前に立っても、はずかしくない人に、なりたくて。",
        "心をこめて",
        0.25,
    ),
]
REALIZE = [
    beat("blushing", 3.25),
    line(
        "perfect",
        5.75,
        N,
        "学校一の美少女は、最初から完璧だったわけじゃない。",
        "気づいて",
        0.16,
    ),
    line("forme", 3.0, N, "ぼくに話しかけるために、", "胸がつまる"),
    line("wholeyear", 4.75, N, "1年かけて、完璧になったんだ。", "かみしめる"),
]
D = [
    beat("ticks", 2.75),
    line("asforme", 2.5, BOY, "……ぼくは。", "意を決して", 0.95),
    line("easier", 5, BOY, "ドジな白雪さんのほうが、話しやすいけど。", "やさしく"),
    line("dots6", 2.5, GIRL, "えっ。", "はっきり驚く", 0.88),
    line("poster", 3.75, BOY, "ポスターを、さかさまに貼るほうが。", "いたずらっぽく"),
    line("red", 4.25, GIRL, "も、もう！　それは忘れて！", "照れて慌てる", 1.07),
    line("blue6", 3.5, BOY, "ほっぺが、両方青いほうが。", "笑いながら"),
    line("forget", 2.75, GIRL, "わすれて！", "はっきり叫ぶ", 0.6),
    beat("chuckle", 2.25),
    beat("giggle", 2.75),
    beat("together", 4.0),
    line("giveback", 3.75, BOY, "これ、まだ持っててよ。", "そっと"),
    line("neverlost", 3.5, BOY, "もう、迷わないように。", "やさしく"),
    beat("wide6", 2.5),
    line("treasure", 5.5, GIRL, "……うん。", "はっきり、微笑んで", 2.12),
    line("reason", 3.5, N, "100の理由は、分かった。", "穏やかに"),
    line("feelings", 3.5, N, "でもぼくは、自分の気持ちを、", "静かに"),
    line("numbers", 4, N, "まだ、数字でしか考えていなかった。", "余韻を残す"),
]
END = [
    line("trial", 5.5, APP, "おためし期間、のこり1日です。", "明瞭に", 1.23),
    beat("asleep", 3.5),
]
SCENES = [
    (SUN, A),
    (FAIR, B),
    (SUN, C),
    (ROOM, TRAINING),
    (SUN, REALIZE + D),
    (NIGHT, END),
]
SOUNDS = {
    "floor": ((0.22, "bell"),),
    "new": ((0.31, "bell"),),
    "river": ((0.28, "boom"), (2.42, "boom")),
    "inaudible": ((0.57, "boom"), (1.52, "boom")),
    "goodbye": ((0.34, "boom"),),
    "treasure": ((1.55, "bell"),),
    "trial": ((0.68, "ping6"),),
}


def lead(fx, who):
    return who if who and who != N else BOY
