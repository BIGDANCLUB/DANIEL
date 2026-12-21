"""film.py --part p04 --shot all --samples 後、実際の撮影素材から表情を比較する。"""

import json

from PIL import Image, ImageDraw

from committee_fx import picture
from compose import frame_path, label
from parts import FPS, OUT
from timeline import load_shots

# 演技、字幕、サンプル、顔の中心の横位置、画幅。字幕を重ねる前に切り出す。
FACES = (
    ("spot", "ほほえみ", 0.76, 0.48, 0.63),
    ("yes", "にっこり", 0.76, 0.54, 0.55),
    ("formal", "きょとん", 0.76, 0.565, 0.58),
    ("freeze", "かたまる", 0.76, 0.48, 0.56),
    ("red", "赤面", 0.76, 0.49, 0.64),
    ("pout", "むくれる", 0.76, 0.50, 0.67),
    ("tug", "力をこめる", 0.76, 0.50, 0.54),
    ("relief", "不安", 0.22, 0.49, 0.59),
    ("relief", "ほっとする", 0.76, 0.46, 0.65),
    ("sad", "しょんぼり", 0.76, 0.47, 0.54),
    ("bloom", "おどろく", 0.22, 0.49, 0.58),
    ("bloom", "ゆっくり笑う", 0.76, 0.48, 0.67),
)


def face_check():
    shots = {s.fx: s for s in load_shots("p04")}
    page = Image.new("RGB", (2112, 1516), "#252034")
    d = ImageDraw.Draw(page)
    label(d, 38, 52, "第4章   二人だけの委員", 42, "#fff3da", anchor="lm")
    label(d, 2074, 52, "まどか   ／   表情チェック", 30, "#ffd29a", anchor="rm")
    for i, (fx, title, fraction, x, span) in enumerate(FACES):
        s = shots[fx]
        n = round(s.frames * fraction)
        path = frame_path(s, n, False)
        track = json.loads(path.with_suffix(".json").read_text())
        if track["timing"] != s.timing:
            raise ValueError(f"{s.name} のサンプルを再撮影してください")
        with Image.open(path) as raw:
            im = picture(raw.copy(), s, (n - 1) / FPS, (n - 1) / (s.frames - 1), track)
        side = round(span * im.width)
        left = round(x * im.width - side / 2)
        height = round(side * 0.78)
        top = max(0, round((im.height - height) * 0.46))
        crop = im.crop((left, top, left + side, top + height))
        col = 24 + (i % 4) * 520
        row = 102 + (i // 4) * 466
        page.paste(crop.resize((504, 393), Image.Resampling.LANCZOS), (col, row))
        label(d, col + 3, row + 421, title, 27, "#ffefe0", anchor="lm")
        label(d, col + 500, row + 421, s.name[-3:], 22, "#c0b6d4", anchor="rm")
    page.save(OUT / "p04_face_check.png")


if __name__ == "__main__":
    face_check()
