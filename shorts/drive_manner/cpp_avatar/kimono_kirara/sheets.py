"""Arrange the sequential three-vrm stills and save the model portrait."""

from PIL import Image, ImageDraw, ImageFont


def font(size):
    return ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", size, index=0
    )


def contact(name, subtitle, rows, side):
    count = len(rows[0][1])
    w = side * count + 12 * (count - 1) + 64
    h = 132 + sum(height + 80 for height, _, _ in rows) + 24
    page = Image.new("RGB", (w, h), "#fffaf6")
    dr = ImageDraw.Draw(page)
    dr.rectangle((0, 0, w, 108), "#29172a")
    dr.rectangle((0, 108, w, 113), "#e5b451")
    dr.text(
        (36, 51), "姫野キララ　／　初詣", fill="#fffaf6", font=font(42), anchor="lm"
    )
    dr.text(
        (w - 36, 51),
        "DM-024     " + subtitle,
        fill="#ffda8e",
        font=font(30),
        anchor="rm",
    )
    y = 132
    for height, indices, names in rows:
        for i, (j, label) in enumerate(zip(indices, names)):
            x = 32 + (side + 12) * i
            with Image.open("work/" + str(j) + ".jpg") as im:
                page.paste(im.resize((side, height), Image.Resampling.LANCZOS), (x, y))
            dr.text(
                (x + side // 2, y + height + 33),
                label,
                font=font(29),
                anchor="mm",
                fill="#641d40",
            )
        y += height + 80
    page.save("out/" + name + ".jpg", quality=95, subsampling=0)


contact(
    "sheet",
    "振袖と表情",
    [
        (1100, range(4), ["正面", "斜め", "横", "後ろ"]),
        (560, range(4, 8), ["得意顔", "怒って話す", "びっくり", "ふてくされ"]),
    ],
    560,
)
contact(
    "poses",
    "ポーズと運転席",
    [
        (910, [8, 9, 10, 11], ["腰に手", "腕組み", "自撮り", "指さし"]),
        (
            910,
            [12, 13, 14, 15],
            ["両手を上げて叫ぶ", "小またで歩く", "着座", "前かがみ"],
        ),
        (
            910,
            [16, 17, 20, 24],
            ["ワゴンの運転席", "帯が当たって前へ", "膝に沿う裾", "足袋と厚底の草履"],
        ),
    ],
    720,
)
with Image.open("work/4.jpg") as im:
    portrait = im.resize((512, 512), Image.Resampling.LANCZOS)
    portrait.info.clear()
    portrait.save("work/kirara_kimono.png")
