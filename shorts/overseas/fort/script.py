"""Paws & Plans • BF-003"""

import re


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower().replace("’", "'"))


LINES = []


def line(scene, text, ja, heading="", label=""):
    LINES.append(
        dict(
            scene=scene,
            text=text,
            ja=ja,
            heading=heading,
            label=label,
            ring="",
            arrow="",
        )
    )


line("bed", "Even a plain blanket,", "足もとにはもうコーギーが眠っている。")
line("dive", "once you crawl under it,", "子どもがすそを持ち上げてもぐる。")
line("base", "is already a secret base.", "毛布がふくらんで、きらり。")
line("leak", "But switch on a game,", "ゲームをつけ、にやり。", "TOO BRIGHT")
line(
    "beacon", "and the whole bed glows like a giant nightlight.", "外から見ると光る山。"
)
line("cover", "So add a dark blanket on top.", "濃い青の毛布を広げる。")
line(
    "black",
    "Lights out! That's the blackout layer.",
    "角度を変えても光が消えたまま。",
    "",
    "BLACKOUT LAYER",
)
line("click", "But those buttons!", "ボタンを連打。", "TOO LOUD")
line("hall", "You can hear every click down the hall.", "音の波がドアまで。")
line("phones", "So, headphones for the game,", "コードなしのヘッドホンを装着。")
line("socks", "socks for the hands.", "くつ下でボタンを押す。")
line(
    "mute",
    "Hear anything? Silent mode.",
    "耳を動かす犬は眠ったまま。",
    "",
    "SILENT MODE",
)
line("feet", "But here come footsteps.", "ドアの下に足の影。", "MOM!")
line("door", "Mom opens the door.", "扉が開き、暖かい光。")
line("drop", "So, head on the pillow.", "顔を出し、枕に着地。")
line("eyes", "Eyes shut. Nice slow breaths.", "ぎゅっと閉じる。胸が静かに上下。")
line("act", "That's playing possum.", "片目を開けて様子を見る。", "", "PLAYING POSSUM")
line("fail", "But who hits jump?", "ゲーム内で空中の輪に近づく。", "NO HANDS")
line("fall", "Nobody. There goes another life.", "輪を逃して落ち、ハートが減る。")
line("dress", "So put the pajama top on a teddy bear.", "くまに星柄の上着を着せる。")
line(
    "decoy",
    "Back to the game! Meet the decoy.",
    "枕にくま、毛布の下で再開。",
    "",
    "THE DECOY",
)
line(
    "still",
    "But Mom's watching. That bear hasn't moved an inch.",
    "ドア越しにじっと見る。くまは静止。",
    "TOO STILL",
)
line("invite", "So leave a gap at the foot of the bed.", "すそを開ける。")
line("dog", "In comes the corgi.", "犬が自分で入ってくる。")
line("snore", "Real breaths. Real snores.", "あごを置き、おなかと毛布が上下。")
line("live", "A live decoy!", "くまの向こうで耳が揺れる。", "", "LIVE DECOY")
line("tuck", "Mom tucks in the bear.", "手がすそを引き上げる。")
line("mom", "Good night, you two.", "シルエットが小さくうなずく。")
line("knew", "Wait. Mom knew the whole time!", "目を丸くする。廊下が暗くなる。")
line("dark", "Now it's dark. It's quiet.", "ゲームを下に置く。")
line("warm", "Slow breaths. One warm, fluffy dog.", "コーギーを抱き、まぶたが下がる。")
line(
    "bedtime",
    "Turns out the perfect secret base makes a pretty great bed.",
    "ふたりともぐっすり。",
    "LIGHTS OUT",
)
line("sun", "Morning already?", "朝日と寝ぼけた顔。")
line("one", "Still on level one.", "画面には LEVEL 1。")
line("loop", "So tonight, for real this time...", "決意の顔から夜の毛布に戻る。")
