"""ニュース解説 #1（ビットコイン誤配布）のサムネ3案（12/24 参考との比較で作り直し）。

python3 catmeme/make_thumb_news01.py → thumbs/news_01_thumb_1〜3.png
参考（ニャースインフォ）との比較で分かったこと：役名札はうちの約1.5倍／3行の掛け合い（前ふり→返し→オチ）を3色で／猫を大きく。
国旗は白い吹き出しに入れて2匹の間に置く（12/24 ユーザー指定：参考と同じ使い方。旗は絵文字フォントの旗をそのまま使う）。右下は再生時間で隠れるので文字を置かない。
"""
import os

import make_thumb_dopa01_news as M
import news_01_bitcoin as S
from make_thumb_dopa01_news import BLACK, BROWN, H, RED, W, WHITE, YELLOW, base, say
from PIL import Image, ImageDraw


def role(im, text, x, y=H - 86):
    t = M.S.text_img(text, 62, fill=BLACK, stroke=0)
    b = Image.new("RGBA", (t.width + 36, t.height + 18), WHITE + (255,))
    ImageDraw.Draw(b).rectangle((0, 0, b.width - 1, b.height - 1), outline=BLACK + (255,), width=4)
    b.alpha_composite(t, (18, 9))
    im.alpha_composite(b, (int(min(max(x - b.width / 2, 10), W - b.width - 10)), y))


def where(im, text="韓国・2026年2月"):
    t = M.S.text_img(text, 34, fill=WHITE, stroke=6, stroke_col=BLACK)
    im.alpha_composite(t, (14, 8))


def pic(im, p, w, x, y):
    im.alpha_composite(p.resize((w, int(p.height * w / p.width)), Image.LANCZOS), (x, y))


def flag(im, code="kr", x=W // 2, y=232, h=215):
    b = S.N.bubble(S.N.flag(code, 300), "r")
    b = b.resize((int(b.width * h / b.height), h), Image.LANCZOS)
    im.alpha_composite(b, (int(x - b.width / 2), y))


def save(im, k):
    im.convert("RGB").save(os.path.join(M.D.HERE, "thumbs", f"news_01_thumb_{k}.png"))


def main():
    # 顔を隠さない置き方：上に前ふりと返し（2色）、猫の顔は真ん中、オチは下（体の上）に大きく、役名札は下の両はし
    pair = [(S.PEEK, 900, 400, False), (S.PANIC, 760, 1480, False)]
    # 案1：担当とビッサムの掛け合い（前ふり→返し→オチ）
    im, _ = base(S.OFFICE, pair)
    where(im)
    say(im, "賞金62万ウォン、送っといて", 60, WHITE, BLACK, (W - 16, 50), anchor="r")
    say(im, "62万ビットコイン送りました！", 66, YELLOW, BROWN, (16, 140), anchor="l")
    say(im, "6兆円じゃねえか！！", 118, RED, WHITE, (W // 2, 462), max_w=W - 20)
    role(im, "担当", 130); role(im, "取引所", 1110)
    flag(im)
    save(im, 1)
    # 案2：当選者の画面
    im, _ = base(S.HOME, [(S.SUR, 700, 420, False)])
    where(im)
    pic(im, S.P2, 380, 860, 250)
    say(im, "200円のくじが当たったら…", 66, WHITE, BLACK, (W // 2, 46))
    say(im, "210億円入ってる！？", 112, RED, WHITE, (W // 2, 122), max_w=W - 20)
    role(im, "当選者", 110)
    save(im, 2)
    # 案3：持ってないのに配った
    im, _ = base(S.OFFICE, pair)
    where(im)
    say(im, "62万枚も配ったのか！？", 62, WHITE, BLACK, (W - 16, 50), anchor="r")
    say(im, "うち、そんなに持ってないぞ！？", 66, YELLOW, BROWN, (W - 16, 140), anchor="r")
    say(im, "はい、持ってません", 118, RED, WHITE, (W // 2, 462), max_w=W - 20)
    role(im, "担当", 130); role(im, "取引所", 1110)
    flag(im)
    save(im, 3)


if __name__ == "__main__":
    main()
