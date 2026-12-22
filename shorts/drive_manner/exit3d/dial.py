"""A miniature working dial in metres, viewed along -Z. Local +Y is twelve."""

import assets

# isort: split
# assets makes the shared highway3d generator available to this process.
from common import (
    Image,
    ImageDraw,
    ImageFont,
    box,
    cos,
    cyl,
    mat,
    node,
    np,
    pi,
    pic,
    pose,
    rx,
    rz,
    sin,
    surface,
    tau,
    torus,
    tube,
)

scale = 1.8 / 1224


def dial():
    n = 1024
    yy, xx = np.mgrid[-1 : 1 : complex(n), -1 : 1 : complex(n)]
    angle = np.arctan2(yy, xx)
    rad = np.hypot(yy, xx)
    val = np.clip(
        1
        - 0.4 * rad
        + 0.32 * np.cos(2 * angle + 0.2)
        + 0.032 * np.cos(angle * 517)
        + 0.037 * np.sin(rad * 197),
        0.45,
        1.4,
    )
    im = Image.fromarray((val[:, :, None] * np.array([28, 46, 62])).astype("uint8"))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 122)
    for j in range(4):
        x = 512 + 326 * sin(j * pi / 2)
        y = 501 - 326 * cos(j * pi / 2)
        d.text((x, y), str(j * 3 or 12), font=f, anchor="mm", fill="#fff4d1")
    mat(
        "Midnight",
        diff=pic("Sunburst", im, quality=99),
        rough=0.29,
        metal=0.18,
        em="ffffff",
        glow=0.21,
    )
    mat("Gold", "efb04a", 0.21, 0.79, coat=0.38)
    mat("Shade", "84511f", 0.33, 0.55)
    mat("Satin", "fff0bd", 0.28, 0.46, em="ffde96", glow=0.34)
    mat("Lume", "fffcea", 0.36, 0.07, em="fff2da", glow=0.41)
    mat("Scarlet", "fb4f2c", 0.21, 0.26, em="ff2910", glow=0.4)
    with node("Dial", scale=scale):
        with pose(r=rx(pi * 0.5)):
            cyl("Shade", 0, -0.39, 0, 15.66, 0.72, 80)
            torus("Gold", 0, 0.04, 0, 15.12, 0.66, 90, 11)
            torus("Satin", 0, 0.42, 0, 14.62, 0.137, 90, 7)
        a = np.linspace(0, tau, 100)
        surf = np.array([[[r * cos(t), r * sin(t), 0] for t in a] for r in [14.99, 0]])
        surface(
            "Midnight",
            surf,
            uv=0.5 + surf[:, :, [0, 1]] * [1 / 30, -1 / 30],
            norm=[0, 0, 1],
        )
        for i in range(60):
            with pose(r=rz(tau * i / 60)):
                if i % 5:
                    box("Satin", 0, 13.42, 0.168, 0.108, 0.94, 0.12)
                else:
                    length = 1.57 if not i % 15 else 2.96
                    box("Gold", 0, 14.14 - length / 2, 0.182, 0.91, length, 0.27, 0.104)
                    box(
                        "Lume",
                        0,
                        14.14 - length / 2,
                        0.332,
                        0.427,
                        length - 0.42,
                        0.09,
                        0.033,
                    )
        with node("Hour"):
            box("Gold", 0, 3.78, 0.68, 1.91, 10.1, 0.33, 0.141)
            box("Lume", 0, 4.67, 0.88, 1.073, 7.52, 0.114, 0.05)
        with node("Minute"):
            box("Gold", 0, 5.67, 1.23, 1.123, 13.46, 0.349, 0.138)
            box("Lume", 0, 6.518, 1.431, 0.633, 11.174, 0.105, 0.04)
        with node("Second"):
            box("Scarlet", 0, 4.62, 1.745, 0.325, 18.317, 0.211, 0.081)
            tube("Scarlet", [(0, -3.26, 1.605), (0, -3.26, 1.9)], 0.675, 17)
        tube("Gold", [(0, 0, 0.11), (0, 0, 2.05)], 1.185, 28)
        tube("Lume", [(0, 0, 2.035), (0, 0, 2.179)], 0.571, 19)
    assets.save(
        "gold_watch",
        {
            "front": "+Z",
            "twelve": "+Y",
            "radius": 0.0232,
            "unit": "metre",
            "hands": ["Hour", "Minute", "Second"],
        },
    )


if __name__ == "__main__":
    dial()
