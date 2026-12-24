"""ニュース解説 #1（ビットコイン誤配布）のサムネ3案（12/24）。作りは make_thumb_dopa01_news と同じ（参考＝ニャースインフォ）。

python3 catmeme/make_thumb_news01.py → thumbs/news_01_thumb_1〜3.png
右下は再生時間で隠れるので、役名札は右下をさけて少し上に置く。
"""
import os

import make_thumb_dopa01_news as M
import news_01_bitcoin as S
from make_thumb_dopa01_news import BLACK, BROWN, H, RED, W, WHITE, YELLOW, base, place, say
from PIL import Image, ImageDraw


def role(im, text, x, y=H - 62):
    t = M.S.text_img(text, 42, fill=BLACK, stroke=0)
    b = Image.new("RGBA", (t.width + 28, t.height + 14), WHITE + (255,))
    ImageDraw.Draw(b).rectangle((0, 0, b.width - 1, b.height - 1), outline=BLACK + (255,), width=3)
    b.alpha_composite(t, (14, 7))
    im.alpha_composite(b, (int(min(max(x - b.width / 2, 10), W - b.width - 10)), y))


def pic(im, p, w, x, y):
    p = p.resize((w, int(p.height * w / p.width)), Image.LANCZOS)
    im.alpha_composite(p, (x, y))


def save(im, k):
    im.convert("RGB").save(os.path.join(M.D.HERE, "thumbs", f"news_01_thumb_{k}.png"))


def main():
    im, _ = base(S.OFFICE, [("confused_i_dont_know_cat", 760, 400, False), ("money_counting_cream_cat", 720, 1420, False)])
    place(im, "韓国・2026年2月")
    say(im, "200円あげるつもりが…", 82, WHITE, BLACK, (W // 2, 44))
    say(im, "210億円あげちゃった！", 108, RED, WHITE, (W // 2, 132), max_w=W - 30)
    role(im, "取引所", 265); role(im, "当選者", 880)
    save(im, 1)
    im, _ = base(S.HOME, [("surprise_big_pupils_cat", 800, 480, False)])
    place(im, "韓国・2026年2月")
    pic(im, S.P2, 440, 800, 190)
    say(im, "くじが当たったら", 84, WHITE, BLACK, (W // 2, 40))
    say(im, "210億円！？", 130, YELLOW, BROWN, (400, 130))
    role(im, "当選者", 320)
    save(im, 2)
    im, _ = base(S.SERVER, [("rage_talking_cat", 800, 400, False), ("stand_real_sheep", 720, 1400, False)])
    say(im, "62万枚も持ってるの！？", 88, YELLOW, BROWN, (W // 2, 30))
    say(im, "持ってません", 104, RED, WHITE, (860, 150))
    role(im, "常識", 230); role(im, "システム", 900)
    save(im, 3)


if __name__ == "__main__":
    main()
