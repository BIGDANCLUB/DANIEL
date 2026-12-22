"""第7章　数字が消えた日。各行の秒数は仮尺。無言の芝居は収録後も固定。"""

from parts import APP, BOY, GIRL, ROOF
from parts.p01 import SHOTS
from parts.p02 import D as FRIEND
from parts.p02 import N
from parts.p03 import beat
from parts.p05 import HALL, SHOW, WING, K
from parts.p06 import VOICES as PREVIOUS_VOICES
from parts.p06 import reading as previous

VOICES = PREVIOUS_VOICES
RENDERER = "finale"
YARD, BENCH, BACK = "文化祭の校庭", "校庭のベンチ", "体育館裏"
REPRISE = {s.fx: s for s in SHOTS[2:6]}
REUSE = {"doubt": "s04_01", "smile": "s06_01"}


def reading(text):
    return previous(text.replace("23", "にじゅうさん"))


def line(fx, seconds, who, text, tone, start=0.45):
    pause = max(0.28, seconds - 0.001 - start - round(len(reading(text)) / 5.5, 3))
    return fx, who, text, tone, start, pause


A = [
    line("morning7", 4.5, N, "次の日。文化祭の、当日。", "明るく", 1),
    line("crowd7", 4.0, N, "校庭は、数字だらけだった。", "軽く"),
    line("apron", 5.25, GIRL, "おはよう！　夕方のステージ、がんばろうね。", "元気に"),
    line("reply", 3.0, BOY, "うん。がんばろう。", "うれしそうに"),
    line("hundred", 4.0, N, "100。今日も、100。", "安心して"),
    line("relieved", 4.5, N, "その数字を見ると、ぼくは、ほっとした。", "穏やかに"),
    beat("cutoff", 2.5),
    line("expired", 4.25, APP, "おためし期間が、終わりました。", "平坦に"),
    line("closed", 4.0, APP, "ご利用、ありがとうございました。", "平坦に"),
    line("wait7", 3.0, BOY, "え？　ちょっと待って！", "焦って"),
    beat("sand", 3.5),
    beat("erase", 5),
    beat("flicker", 4.5),
    line("gone", 3.5, N, "数字が、消えた。", "ぼうぜん", 0.88),
    line("blind", 4.25, N, "だれの気持ちも、もう、見えない。", "不安げに"),
    beat("friends7", 3),
]
B = [
    line("alone", 4.0, N, "きゅうに、こわくなった。", "心細く"),
    line("afraid", 5.0, N, "きのうまでの100は、今日も、100なのか。", "おびえて"),
    line("real", 3.5, N, "あの笑顔は、本物なのか。", "迷って"),
    beat("noodles", 2.5),
    line("daichi", 3.5, FRIEND, "なに、暗い顔してんだ。", "気楽に"),
    line("listen7", 2.5, BOY, "なあ、大地。", "ためらう"),
    line("like", 4.0, BOY, "ぼくのこと、どれくらい好き？", "まじめに"),
    line("spit", 4.5, FRIEND, "ぶっ！　気持ち悪いこと、聞くなよ！", "むせる"),
    line("value", 2.5, BOY, "数字で言うと。", "真顔で"),
    line("absurd", 4.5, FRIEND, "数字？　そんなもん、あるわけないだろ。", "あきれて"),
    line("face7", 4.0, FRIEND, "顔見りゃ、分かるだろ。ふつう。", "さりげなく"),
    beat("struck", 2.5),
    line("share", 3.5, FRIEND, "ほら、食え。パンの礼だ。", "にっと笑う"),
    beat("bite", 3),
    line(
        "half7",
        5.5,
        N,
        "はじめは23だったやつが、やきそばを、半分くれた。",
        "しみじみ",
        0.18,
    ),
]
B2 = [
    beat("notice7", 2.5),
    line("bow", 5.0, K, "……悪かった。あれは、きみの企画だ。", "気まずく", 0.86),
    line("accept7", 2.25, GIRL, "……はい。", "静かに", 0.85),
    line("light7", 4.0, GIRL, "照明、手伝ってもらえますか。", "やさしく"),
    line("flush7", 3.0, K, "……ああ。", "照れて", 1.41),
    line("senior7", 3.5, N, "先輩の数字も、もう、見えない。", "静かに"),
    line("ear", 3.5, N, "でも、先輩の耳は、赤かった。", "微笑んで"),
    line("realise", 3.5, N, "そうか。みんな、最初から、", "気づいて"),
    line("without", 4.5, N, "数字なんてなしで、人と話していたんだ。", "晴れやかに"),
]
C = [
    beat("blackout", 3.5),
    beat("galaxy", 6),
    beat("dome", 4),
    line("wow", 3.0, "女子A", "きれい……。", "息をのむ"),
    line("best", 3.5, "男子A", "白雪さんの企画、最高！", "弾んで"),
]
C2 = [
    beat("applause", 3),
    beat("seeking", 4),
    beat("here", 2.5),
    line("found", 4.5, N, "白雪さんが、ぼくを見つけて、笑った。", "温かく"),
    line("empty", 3.0, N, "数字は、なかった。", "静かに"),
    line("message7", 3.5, GIRL, "屋上に、来てくれる？", "そっと", 0.83),
]
D = [
    beat("door7", 2.75),
    line("turn7", 4.0, GIRL, "来てくれた。", "ほっとして", 2.28),
    line("name7", 2.5, BOY, "白雪さん。", "息を切らす"),
    line("talk", 4.75, BOY, "ぼく、言わなきゃいけないことが、ある。", "真剣に"),
    line("answer", 4.5, N, "数字は、もうない。答えは、見えない。", "静かに"),
    line("still7", 2.5, N, "それでも。", "決意して"),
    line(
        "cheat",
        5.5,
        BOY,
        "ぼくは、きみの気持ちを、ずっと、ズルして見てた。",
        "苦しげに",
    ),
    beat("tilt", 2.75),
    line("today7", 4.5, BOY, "でも今日、見えなくなって、分かった。", "まっすぐに"),
    line("either", 3.25, BOY, "数字があっても、なくても。", "やさしく"),
    line("happy", 4.5, BOY, "ぼくは、白雪さんといると、楽しい。", "微笑んで"),
    beat("inverted", 2),
    beat("pout", 2),
    beat("forced", 2),
    beat("treasure", 2),
    line("clumsy7", 4.0, BOY, "ドジなところも。がんばるところも。", "温かく"),
    line("patience", 3.5, BOY, "がまんして、笑うところも。", "いたわって"),
    line("more7", 3.0, BOY, "もっと、知りたい。", "真剣に"),
    beat("tremble", 3),
    ("confess", BOY, "ぼくは、白雪さんが、好きです。", "声を震わせて", 1.35, 0.42),
    beat("teardrop", 2.25),
    beat("pico", 2),
    beat("return7", 3.5),
    beat("crack", 4),
    ("doubt", BOY, "え……こわれた？", "戸惑って", 0.43, 0.5),
    beat("infinity", 5),
    ("smile", GIRL, "やっと気づいた？", "やさしく", 1.37, 2.02),
    line("closer", 4.0, GIRL, "わたしは、10年前から、", "歩み寄る", 0.82),
    line("forever", 5.0, GIRL, "ずっと、そうだよ。", "涙声で微笑む", 1.1),
    beat("rise7", 4),
    beat("bloom7", 3.5),
    beat("hands7", 3),
    line("last7", 5.25, N, "それが、ぼくが見た、最後の数字だった。", "しみじみ"),
    beat("end7", 4),
]
SCENES = [
    (YARD, A),
    (BENCH, B),
    (BACK, B2),
    (SHOW, C),
    (WING, C2),
    (HALL, [beat("run7", 2.5), beat("stairs", 2.25)]),
    (ROOF, D),
]
SOUNDS = {k: s.sounds for k, s in REPRISE.items() if k != "smile"}
SOUNDS.update(
    {
        "message7": ((0.23, "ping"),),
        "pico": ((0.21, "ping"),),
        "return7": ((0.36, "gleam"),),
    }
)


def lead(fx, who):
    if fx in ("cutoff", "expired", "sand", "message7", "crack", "door7", "end7"):
        return None
    if fx in REPRISE:
        return REPRISE[fx].actor
    return who or BOY
