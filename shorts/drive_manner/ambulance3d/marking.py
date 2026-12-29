"""Original two-character vehicle stencil, drawn on a 100-unit grid. No font file."""

from io import BytesIO

from PIL import Image, ImageDraw


def artwork():
    scale = 12
    mask = Image.new("L", (224 * scale, 100 * scale))
    pen = ImageDraw.Draw(mask)
    left = 4

    def stroke(*points, w=8):
        pen.line(
            [((x + left) * scale, y * scale) for x, y in points],
            fill=255,
            width=int(w * scale),
            joint="curve",
        )

    # 求
    stroke((4, 26), (51, 26))
    stroke((28, 5), (28, 87), (26, 91), (13, 91), w=9)
    stroke((37, 7), (47, 17), w=7)
    stroke((7, 38), (18, 52))
    stroke((3, 78), (21, 61), w=9)
    stroke((44, 37), (34, 47))
    stroke((34, 59), (47, 72))
    # 攵
    stroke((65, 5), (60, 25), (54, 39), (49, 49), w=9)
    stroke((61, 27), (97, 27), w=9)
    stroke((86, 28), (82, 48), (77, 63), (68, 77), (57, 87), (45, 94), w=9)
    stroke((58, 38), (63, 56), (72, 73), (84, 86), (97, 94), w=9)
    # 急
    left = 119
    stroke((36, 4), (28, 14), (18, 23), (6, 30), w=8)
    stroke((29, 12), (70, 12), (54, 30), w=8)
    stroke((17, 30), (85, 30), (85, 59), (13, 59), w=8)
    stroke((14, 44.5), (83, 44.5), w=7)
    stroke((18, 69), (14, 81), (6, 91), w=9)
    stroke((32, 68), (32, 85), (34, 90), (41, 91), (63, 91), (68, 89), (70, 79), w=9)
    stroke((47, 65), (60, 78), w=8)
    stroke((78, 68), (87, 78), (95, 91), w=9)
    rgba = Image.new("RGBA", mask.size, "white")
    rgba.putalpha(mask)
    png = BytesIO()
    rgba.resize((1024, 456), Image.Resampling.LANCZOS).save(png, format="PNG")
    return png.getvalue()
