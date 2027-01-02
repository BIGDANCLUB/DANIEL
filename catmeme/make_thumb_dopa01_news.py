"""ドパドパ寸劇 #1 のサムネ 3案（12/21 ユーザー指定：猫ミームのニュース解説チャンネルのサムネを参考に）。

python3 catmeme/make_thumb_dopa01_news.py → thumbs/dopa_01_shichou_thumb_n1〜n3.png
参考の作り：場面の絵を全面・猫2匹を左右に大きく・それぞれ足もとに白い役名の札（黒い太字）・
上に大きなセリフ（黄色＋こい茶のふち、または赤＋白ふち）・もう1匹のそばに返しのセリフ（白＋黒ふち／赤＋白ふち）・
左上に小さく場所と日付
"""
import os

import numpy as np
from PIL import Image, ImageDraw

import dopa as D
import story_style as S

W, H = 1280, 720
B = os.path.join(D.HERE, "backgrounds")
OFFICE = os.path.join(B, "31_escon", "bg31_city_meeting.png")
PRESS = os.path.join(B, "30_ohtani", "bg30_press_room.png")
ROOM = os.path.join(B, "jidaraku", "home2", "h03_room_evening.png")
YELLOW, BROWN, RED, WHITE, BLACK = (255, 230, 40), (70, 35, 10), (230, 30, 40), (255, 255, 255), (0, 0, 0)


def base(bg, cats):
    """動画と同じ描き方で場面を作る（dopa の絵は BGR・0〜1・1920x1080）。cats＝[(素材, 高さ, 中心x, 左右反転)]"""
    out = D.bg_img(bg).copy()
    feet = []
    for name, h, cx, flip in cats:
        img, a = D.cat_frame(name, 1.0, h, flip)
        ys = np.where((a > 0.4).any(1))[0]
        x0, y0 = int(cx - a.shape[1] / 2), D.H - int(ys.max()) + 10
        D.I.over(out, img, a, x0, y0)
        feet.append((x0, x0 + a.shape[1]))
    rgb = (np.clip(out, 0, 1) * 255).astype(np.uint8)[..., ::-1]
    im = Image.fromarray(np.ascontiguousarray(rgb)).resize((W, H), Image.LANCZOS).convert("RGBA")
    return im, [(int(a * W / D.W), int(b * W / D.W)) for a, b in feet]


def say(im, text, size, fill, edge, xy, anchor="c", max_w=W - 40):
    t = S.text_img(text, size, fill=fill, stroke=max(6, size // 8), stroke_col=edge, max_w=max_w)
    x, y = xy
    if anchor == "c":
        x -= t.width // 2
    elif anchor == "r":
        x -= t.width
    im.alpha_composite(t, (int(x), int(y)))


def role(im, text, x, right=False):
    t = S.text_img(text, 40, fill=BLACK, stroke=0)
    box = Image.new("RGBA", (t.width + 28, t.height + 14), WHITE + (255,))
    ImageDraw.Draw(box).rectangle((0, 0, box.width - 1, box.height - 1), outline=BLACK + (255,), width=3)
    box.alpha_composite(t, (14, 7))
    im.alpha_composite(box, (int(x - box.width if right else x), H - box.height - 8))


def place(im, text):
    t = S.text_img(text, 24, fill=WHITE, stroke=4, stroke_col=BLACK)
    im.alpha_composite(t, (14, 10))


def main():
    # 案1：市長室。市長が里親募集 → ネット民「市長が飼えば！？」
    im, f = base(OFFICE, [("stare_interviewer_cat", 900, 470, False), ("rage_talking_cat", 880, 1500, True)])
    place(im, "岡山県総社市・12月16日")
    say(im, "子猫の里親、\n募集します！", 82, YELLOW, BROWN, (360, 40))
    say(im, "市長が飼えば\nいいじゃん！？", 72, WHITE, BLACK, (W - 20, 330), anchor="r")
    role(im, "総社市長", f[0][0] + 20)
    role(im, "ネット民", W - 16, right=True)
    im.convert("RGB").save(os.path.join(D.HERE, "thumbs", "dopa_01_shichou_thumb_n1.png"))
    # 案2：記者会見。記者「4万いいねですよ！？」→ 市長「もう家族会議です」
    im, f = base(PRESS, [("stare_tabby_wide_eyes_cat", 900, 430, False), ("confused_i_dont_know_cat", 920, 1470, False)])
    place(im, "岡山県総社市・12月18日")
    say(im, "もう家族会議です", 96, RED, WHITE, (W // 2, 24))
    say(im, "4万いいね\nですよ！？", 76, WHITE, BLACK, (30, 300), anchor="l")
    role(im, "記者", 16)
    role(im, "総社市長", W - 16, right=True)
    im.convert("RGB").save(os.path.join(D.HERE, "thumbs", "dopa_01_shichou_thumb_n2.png"))
    # 案3：家。市長「うちの子にする！」→ 子猫
    im, f = base(ROOM, [("happy_hamster_open_arms", 900, 470, False), ("meow_gray_white_kitten", 1350, 1470, False)])
    place(im, "岡山県総社市・12月20日")
    say(im, "うちの子にする！", 96, RED, WHITE, (W // 2, 24))
    say(im, "名前は\nニャアちゃん", 62, YELLOW, BROWN, (W - 24, 190), anchor="r")
    role(im, "総社市長", 16)
    role(im, "子猫", W - 16, right=True)
    im.convert("RGB").save(os.path.join(D.HERE, "thumbs", "dopa_01_shichou_thumb_n3.png"))


if __name__ == "__main__":
    main()
