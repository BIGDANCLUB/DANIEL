"""第8章 後日談。台詞の後の余白と無言のカットは収録後も残す。"""

from parts import APP, BOY, GIRL, MOM
from parts.p02 import CLASS, N, T
from parts.p02 import D as FRIEND
from parts.p03 import beat
from parts.p07 import VOICES as CAST
from parts.p07 import reading as previous

VOICES = CAST
RENDERER = "epilogue"
HOME, SKY = "台所・数日後", "屋上・昼"
REUSE = {"download": "s08_01", "display": "s11_01"}
SOUNDS = {"download": ((0.25, "ping"),), "chime": ((0.32, "bell"),)}


def reading(text):
    return previous(
        {
            "え！？": "えーっ！？",
            "……え。": "えっ。",
            "……えええ！？　そ、そんなに！？": "ええーっ！？　そ、そんなに！？",
            "……ないしょ。": "ないしょ。",
            "ねえ。": "ねえ。",
            "「スキメーター」を、インストールしました。": "「スキメーター」をインストールしました。",
            "好感度を、表示します。": "好感度を表示します。",
        }.get(text, text)
    )


def line(fx, seconds, who, text, tone, start=0.48):
    pause = max(0.27, seconds - 0.001 - start - round(len(reading(text)) / 5.5, 3))
    return fx, who, text, tone, start, pause


A = [
    line("again", 3.5, N, "数日後の朝。", "軽やかに", 1.2),
    line("empty", 4.5, N, "母さんの頭の上には、もう、なにもない。", "穏やかに"),
    line("good", 3, BOY, "おはよう。", "明るく"),
    beat("glance", 2),
    beat("extra", 2),
    line("mother", 3.5, MOM, "いいこと、あったでしょ。", "うれしそうに"),
    line("how", 3.5, BOY, "え。なんで、分かるの。", "照れて"),
    line("written", 3, MOM, "顔に書いてある。", "ふふっと"),
    line("always", 5, N, "母さんは、最初から、数字なんていらなかった。", "温かく"),
]
B = [
    beat("approach", 3),
    beat("quiet", 2.25),
    line(
        "invite",
        4.5,
        GIRL,
        "おはよう。今日、お昼、いっしょに食べよう？",
        "弾んで",
        0.25,
    ),
    beat("ice", 2.5),
    line("eh", 2, "女子A", "え！？", "大声ではっきり", 0.14),
    line("snow", 2, "男子A", "白雪さんが！？", "声が裏返る", 0.15),
    beat("tumble", 2.25),
    line("when", 2.75, FRIEND, "おまえ、いつの間に！", "早口で"),
    line("betray", 2.75, FRIEND, "うらぎり者ー！", "大げさに泣く"),
    line("blind", 3, N, "数字は、見えないけど。", "とぼけて"),
    line("minus", 3.5, N, "今の大地は、たぶん、マイナスだ。", "まじめに"),
    line("thumb", 3.5, FRIEND, "……よかったな。", "にっと笑う", 1.05),
    beat("enter", 2.75),
    line("praise", 4.25, T, "ああ、きみ。文化祭では、よくやったな。", "まじめに"),
    line("recall", 4.25, T, "名前、ちゃんと覚えたぞ。ええと……。", "得意げに"),
    beat("chime", 3.5),
    line("lost", 4.5, N, "ぼくの名前は、今度は、チャイムで消えた。", "苦笑い"),
    beat("giggle", 2.5),
]
C = [
    beat("lunch", 4),
    beat("charm", 2.5),
    line("burnt", 3.5, GIRL, "……こげちゃった。", "恥ずかしそうに", 0.85),
    line("practice", 3.5, GIRL, "練習中、だから。", "照れて"),
    beat("taste", 3),
    line("yummy", 3, BOY, "おいしいよ。", "素直に"),
    line("really", 3.5, GIRL, "ほんと？　うそ、ついてない？", "おどけて"),
    line("cannot", 3.75, BOY, "数字は、もう見えないから。", "穏やかに"),
    line("decide", 3, BOY, "顔を見て、決めて。", "やさしく"),
    beat("stare", 3.25),
    beat("rosy", 3),
    line("true", 3.5, GIRL, "……ふふ。ほんとみたい。", "くすっと", 0.87),
    line(
        "know",
        5.75,
        N,
        "数字なんて見なくても、分かることは、たくさんある。",
        "しみじみ",
        0.35,
    ),
    line("ask", 3.5, N, "分からないことは、聞けばいい。", "軽く"),
    line("simple", 3.5, N, "それだけの、ことだった。", "晴れやかに"),
    beat("wind", 4.75),
    line("hey", 2.25, GIRL, "ねえ。", "はっきり"),
    line(
        "cheating",
        5.5,
        GIRL,
        "あのとき言ってた、「ズルして見てた」って、なんのこと？",
        "無邪気に",
        0.28,
    ),
    beat("cough", 2.25),
    line("someday", 4, BOY, "そ、それは……そのうち、話すよ。", "あせって"),
]
D = [
    line(
        "download",
        4.75,
        APP,
        "「スキメーター」を、インストールしました。",
        "平坦に",
        0.64,
    ),
    line("odd", 3.5, GIRL, "あれ？　へんなアプリが……。", "首をかしげる"),
    beat("pale", 2.25),
    line("display", 3.5, APP, "好感度を、表示します。", "平坦に"),
    line("huh", 2.75, GIRL, "……え。", "小さくはっきり", 1.12),
    line("above", 4, GIRL, "きみの頭の上、数字が……。", "息をのむ"),
    line("scarlet", 4, GIRL, "……えええ！？　そ、そんなに！？", "大声で", 0.61),
    line(
        "panic", 4.25, BOY, "ちょ、ちょっと待って！　何て、出てるの！？", "必死に", 0.22
    ),
    beat("hide", 2.5),
    beat("peek", 3),
    line("secret", 4, GIRL, "……ないしょ。", "いたずらっぽく", 1.24),
    line("howmany", 3.5, N, "ぼくの数字は、いくつだったのか。", "微笑んで"),
    line("another", 3.5, N, "それは、また、別の話。", "楽しげに"),
    beat("continue", 4),
    beat("ring", 3.5),
]
SCENES = [(HOME, A), (CLASS, B), (SKY, C), (SKY, D)]


def lead(fx, who):
    if fx == "continue":
        return None
    if fx in ("again", "empty", "glance", "extra", "mother", "written"):
        return MOM
    return who or GIRL
