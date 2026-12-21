"""二人だけの委員。仮の尺に含まれるセリフだけを WAV の長さで置換する。"""

from parts import BOY, GIRL, NIGHT
from parts.p02 import D, N, T
from parts.p03 import MORNING, beat
from parts.p03 import VOICES as PREVIOUS_VOICES
from parts.p03 import reading as previous_reading

VOICES = PREVIOUS_VOICES
RENDERER = "committee"
SUN, CLOUD, LATE = "委員会室・夕日", "委員会室・曇り", "委員会室・薄暮"


def reading(text):
    return previous_reading(text.replace("1人", "ひとり").replace("3倍", "さんばい"))


def line(fx, seconds, who, words, tone, start=0.35):
    pause = max(0.18, seconds - start - round(len(reading(words)) / 5.5, 3) - 0.001)
    return fx, who, words, tone, start, pause


A = [
    line(
        "lottery",
        4.75,
        T,
        "文化祭の実行委員を、くじで決めるぞ。",
        "教室の奥まで通る声で",
        0.8,
    ),
    line("box", 2.5, T, "男女1人ずつだ。", "簡潔に"),
    line(
        "change",
        3.75,
        N,
        "大きな変化。アプリはそう言っていた。",
        "昨夜の通知を思い出す",
    ),
    line(
        "sure",
        4.5,
        N,
        "でも、ぼくにかぎって、くじが当たるわけが——",
        "のんきに、最後はぶつ切り",
    ),
    beat("draw", 2.5),
    line("read", 4, T, "男子は……ええと。これ、なんて読むんだ。", "紙を見て本気で困る"),
    line("point", 2.25, T, "きみだ。きみ。", "ごまかすように"),
    line(
        "chosen",
        4,
        N,
        "当たった。名前は、まだ覚えられていない。",
        "呆然、後半はぼそりと",
    ),
    line("second", 3.5, T, "女子は、白雪。", "今度は即答", 1.35),
    beat("silence", 2),
    line("uproar", 2, "男子A", "うそだろ！？", "思わず大声"),
    beat("cascade", 3.5),
    line("minus", 2.25, N, "男子全員の好感度が、", "冷静に実況"),
    line("zeroes", 2.25, N, "いっせいに落ちた。", "落ちを短く"),
    line("betrayed", 2.75, D, "うらぎり者……。", "恨めしく、消え入るように", 0.95),
    line("protest", 2, BOY, "くじだぞ！？", "即座にツッコむ", 0.12),
    line(
        "wave",
        5.5,
        N,
        "白雪さんだけが、100のまま、笑っていた。",
        "一人だけまぶしくて、少し照れる",
    ),
]
B = [
    line("room", 4.25, N, "放課後。委員会室。二人きり。", "ひとつずつ、緊張が増す"),
    beat("clock", 2.25),
    line("beats", 4, N, "心ぞうの音が、時計より大きい。", "息をひそめる"),
    line("hello4", 4, GIRL, "よろしくね。いっしょにがんばろう。", "親しみを込めて"),
    line("polite", 3.5, BOY, "よ、よろしくお願いします。", "緊張して早口に"),
    line("formal", 3, GIRL, "同じクラスなのに、敬語？", "首をかしげてからかう"),
    line("retry", 3, BOY, "あ、えっと……よろしく。", "たどたどしく言い直す"),
    line("yes", 2.75, GIRL, "うん。よろしく。", "うれしそうに笑って"),
    beat("close", 2.5),
    line("dazzled", 4.5, N, "近くで見ても100。金色がまぶしい。", "どきどきしている"),
    beat("stretch", 3),
    line("posted", 2.75, GIRL, "よし、できた。", "満足して", 0.9),
    line("wrong", 3.5, BOY, "あの……それ、さかさまです。", "言いにくそうに"),
    line("what", 2, GIRL, "えっ！？", "短く跳ねる"),
    beat("inverted", 2.25),
    beat("freeze", 2.25),
    line("indeed", 3.25, GIRL, "……ほんとだ……。", "か細い声で", 0.7),
    beat("red", 2.25),
    line(
        "mistake", 4.75, N, "あれ？　完璧な白雪さんが、まちがえた。", "意外で気が抜ける"
    ),
]
C = [
    beat("stir", 2.5),
    beat("splash", 2),
    beat("spot", 2),
    line("cheek", 2.75, BOY, "ほっぺに、ついてます。", "そっと教える"),
    line("where", 2.25, GIRL, "うそ！　どこ！？", "慌てて"),
    line("rubR", 3, GIRL, "……こっち？", "自信なさげに", 1),
    line("other", 2.25, BOY, "反対です。", "小さく"),
    beat("rubL", 2.75),
    line("laugh", 2.25, BOY, "……ふっ。", "吹き出す息だけ", 0.8),
    line("dont", 2.75, GIRL, "わ、笑わないで！", "照れ隠し、かわいく"),
    beat("pout", 3.5),
    line("offer4", 2.75, BOY, "これ、使って。", "やさしく"),
    line("accept", 2.75, GIRL, "……ありがとう。", "恥ずかしそうに"),
    beat("wipe", 3),
    line(
        "proper", 4, GIRL, "……教室では、ちゃんとしてるの。", "少し自信をなくして小声で"
    ),
    line(
        "secret", 4.25, GIRL, "だから、みんなには、ないしょにして。", "そっと打ち明ける"
    ),
    line("promise", 3, BOY, "言いません。だれにも。", "誠実に、はっきり"),
    beat("relief", 3),
    line("different", 3, N, "教室の笑顔とは、ちがう。", "見とれている"),
    line("better", 4, N, "こっちのほうが、ずっといいと思った。", "やわらかく"),
]
DAYS = [
    (
        SUN,
        [
            line("days", 2.5, N, "それから毎日、", "リズムよく"),
            line("together", 3, N, "放課後は二人で作業をした。", "楽しそうに", 0.15),
            beat("sticky", 2.5),
            beat("peel", 2.25),
        ],
    ),
    (CLOUD, [beat("can", 2.25), beat("tug", 2.5), beat("poplid", 2.25)]),
    (
        SUN,
        [
            beat("ladder", 2.75),
            beat("overflow", 2.25),
            line("droop", 2.25, N, "白雪さんは、", "ためを作る"),
            line("mess", 3, N, "びっくりするほど不器用だった。", "しみじみと", 0.07),
        ],
    ),
    (
        LATE,
        [
            line(
                "again4", 3, N, "でも、ぜったいにあきらめない。", "尊敬をこめて", 0.07
            ),
            beat("practice", 2.5),
            line(
                "stack4",
                3,
                N,
                "できるまで、何回でもやり直す。",
                "ひたむきさに感動",
                0.07,
            ),
            line(
                "admit", 3, GIRL, "わたしね、ほんとは不器用なの。", "照れ笑いで", 0.07
            ),
            line("triple", 2.5, GIRL, "だから人の3倍、", "明るく"),
            line("just", 2.5, GIRL, "練習するだけ。", "なんでもないことのように"),
        ],
    ),
    (
        SUN,
        [
            beat("finish", 2.75),
            beat("sign", 2.5),
            line("fist", 3, N, "完璧な人なんかじゃなかった。", "微笑んで", 0.18),
            line("effort", 3, N, "がんばっている人だった。", "実感を込めて"),
        ],
    ),
]
HOME = [
    line(
        "night",
        4.5,
        N,
        "それでも、数字のことが頭からはなれなかった。",
        "迷いが戻ってくる",
    ),
    line("screen4", 3, N, "この100は、本物なのか。", "心細く"),
    line("doubt4", 3.25, N, "こわれているだけじゃないのか。", "疑いを強めて"),
    line("try", 3.5, N, "ぼくは、ためしてみたくなった。", "低く、後悔をにじませる"),
]
E = [
    beat("approach4", 2.5),
    line(
        "tubes",
        4.25,
        GIRL,
        "ねえ、ここの色、どっちがいいと思う？",
        "いつもどおり、楽しげに",
    ),
    line(
        "cold",
        4.5,
        BOY,
        "……どっちでも、いいんじゃないですか。",
        "顔を上げず、わざとそっけなく",
        0.7,
    ),
    beat("stop4", 2.25),
    line("lower", 3.25, GIRL, "……そっか。", "一拍おいて、力なく", 1.2),
    line(
        "sorry4",
        3.25,
        GIRL,
        "ごめんね、じゃましちゃった。",
        "声が少しずつ小さくなっていく",
    ),
    beat("return4", 2.75),
    line("still", 4, N, "数字は、下がらなかった。", "淡々と、戸惑いを残す"),
    line(
        "sad",
        4.5,
        N,
        "でも白雪さんは、かなしそうな顔をした。",
        "初めて傷つけたことに気づく",
    ),
    line("hands", 3.5, N, "ぼくは、なにをやっているんだ。", "自分を責める"),
    line("stand", 2.5, BOY, "あの！", "思い切って大声で", 0.8),
    beat("turn", 2.5),
    line(
        "blue", 4.5, BOY, "……さっきは、ごめん。青がいいと思う。", "まっすぐに謝ってから"
    ),
    line("suits", 3.25, BOY, "白雪さんの絵に、合うから。", "恥ずかしそうに本音で"),
    beat("bloom", 4.5),
    line(
        "choose",
        4.25,
        GIRL,
        "……うん。じゃあ、青にするね。",
        "安堵して、笑顔がこぼれる",
        0.65,
    ),
    line(
        "look", 5, N, "数字を見るのをやめて、顔を見ればよかったんだ。", "静かに振り返る"
    ),
    line(
        "end",
        5.75,
        N,
        "このときのぼくは、まだ、それに気づいていなかった。",
        "余韻を残す",
    ),
]
SCENES = [(MORNING, A), (SUN, B + C), *DAYS, (NIGHT, HOME), (SUN, E)]
PAGES = {group[0][0]: i for i, (_, group) in enumerate(DAYS, 1)}
SOUNDS = {
    "draw": ((0.5, "paper"),),
    "second": ((0.36, "paper"),),
    "silence": ((1.26, "crowd"),),
    "cascade": ((0.76, "fall"), (1.13, "fall"), (1.50, "fall"), (1.87, "fall")),
    "betrayed": ((0.36, "fall"),),
    "beats": (
        (0.35, "pulse"),
        (1.21, "pulse"),
        (2, "pulse"),
        (2.74, "pulse"),
        (3.44, "pulse"),
    ),
    "posted": ((0.2, "tap"),),
    "freeze": ((0.2, "deny"),),
    "splash": ((1.05, "pop"),),
    "pout": ((0.38, "puff"),),
    "peel": ((1.1, "paper"),),
    "poplid": ((1.1, "pop"),),
    "overflow": ((1.2, "puff"),),
    "fist": ((0.3, "gleam"),),
    "stand": ((0.24, "chair"),),
    **{fx: ((0.04, "page"),) for fx in PAGES},
}


def lead(fx, who):
    if fx == "screen4":
        return None
    return (
        who
        if who and who != N
        else BOY
        if fx
        in {
            "sure",
            "chosen",
            "change",
            "beats",
            "dazzled",
            "laugh",
            "night",
            "doubt4",
            "try",
            "hands",
        }
        else GIRL
    )
