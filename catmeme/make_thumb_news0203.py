"""ニュース解説 #2（フーバーの無料航空券）・#3（ペプシの戦闘機）のサムネ 各2案（12/25）。形は #1（make_thumb_news01.py）と同じ。

python3 catmeme/make_thumb_news0203.py → thumbs/news_02_thumb_1〜2.png、thumbs/news_03_thumb_1〜2.png
"""
import os

import make_thumb_dopa01_news as M
import make_thumb_news01 as T1
import news_02_hoover as H
import news_03_pepsi as P
from make_thumb_dopa01_news import BLACK, BROWN, RED, W, WHITE, YELLOW, base, say


def one(name, bg, pair, where, lines, roles, flag=None):
    im, _ = base(bg, pair)
    T1.where(im, where)
    (a, aw), (b, bw), c = lines
    say(im, a, 60, WHITE, BLACK, (W - 16, 50) if aw == "r" else (16, 50), anchor=aw)
    say(im, b, 66, YELLOW, BROWN, (16, 140) if bw == "l" else (W - 16, 140), anchor=bw)
    say(im, c, 118, RED, WHITE, (W // 2, 462), max_w=W - 20)
    T1.role(im, roles[0], 130); T1.role(im, roles[1], 1110)
    if flag:
        T1.flag(im, flag)
    im.convert("RGB").save(os.path.join(M.D.HERE, "thumbs", name + ".png"))


def main():
    co = [(H.PEEK, 900, 400, False), (H.PANIC, 760, 1480, False)]
    cu = [(H.M.RICH, 720, 420, False), (H.YELL, 760, 1480, False)]
    one("news_02_thumb_1", H.MEET, co, "イギリス・1992年", (("掃除機を買うと航空券2枚！", "r"), ("30万件の申し込みが来ました", "l"), "売るほど赤字じゃねえか！！"), ("担当", "家電メーカー"), "gb")
    one("news_02_thumb_2", H.HOME, cu, "イギリス・1992年", (("掃除機はいらない", "l"), ("2万円でアメリカに行ける", "l"), "おまけが掃除機じゃねえか！！"), ("お客さん", "友だち"), "gb")
    one("news_03_thumb_1", P.MEET, co, "アメリカ・1996年", (("CMの戦闘機、注文が来ました", "r"), ("小切手つきです", "l"), "本気じゃねえか！！"), ("担当", "コーラ会社"), "us")
    one("news_03_thumb_2", P.HOME, cu, "アメリカ・1996年", (("700万ポイントで戦闘機！？", "l"), ("7600万円で買えるらしい", "l"), "97%引きじゃねえか！！"), ("視聴者", "友だち"), "us")


if __name__ == "__main__":
    main()
