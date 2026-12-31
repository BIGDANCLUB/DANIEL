import sys

from PIL import Image

for name in sys.argv[1:]:
    for idx, items in enumerate(
        [["stand", "raise", "spread", "hips"], ["point", "walk", "seiza"]]
    ):
        panels = []
        for key in items:
            im = Image.open("work/" + name + key + ".png")
            b = im.getbbox()
            panels.append(
                im.crop(
                    (
                        b[0],
                        min(b[1], 280),
                        b[2],
                        b[3] if key in ["seiza", "walk", "stand"] else 560,
                    )
                )
            )
        dst = Image.new(
            "RGB",
            (sum(p.width + 20 for p in panels), max(p.height for p in panels)),
            "#ced6df",
        )
        x = 0
        for p in panels:
            dst.paste(p, (x, 0), p)
            x += p.width + 20
        dst.save("work/" + name + "check" + str(idx) + ".png")
