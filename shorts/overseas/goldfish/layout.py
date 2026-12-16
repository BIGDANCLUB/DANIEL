"""Approval sheet from source art and matched pairs from both encodes."""

from film import draw, W, SCENES, START, beat, json
from PIL import Image, ImageDraw
from birds import title, CREAM, TEAL
from studio import OUT

TIMES = [3.8, 5.9, 17.3, 21.6, 52.5, 71.7, 118.0, 146.8]
FRAMES = [round(t * 30) for t in TIMES]


def grid(images, other=None):
    pair = other is not None
    w, h = 360, 640
    stride = w * 2 + 14 if pair else w + 6
    cols = 2 if pair else 4
    board = Image.new(
        "RGB", (stride * cols + 8, (h + 47) * (4 if pair else 2) + 9), CREAM
    )
    d = ImageDraw.Draw(board)
    for j, i in enumerate(FRAMES):
        x = 7 + (j % cols) * stride
        y = 5 + (j // cols) * (h + 47)
        for k, pics in enumerate([other, images] if pair else [images]):
            sub = x + (w + 4) * k
            stamp = f"{i/30:.2f}s   {SCENES[beat(i)[0]].upper()}"
            title(
                d,
                sub + 5,
                y + 21,
                22,
                ("v1     " if pair and k == 0 else "v2     ") + stamp,
                TEAL,
                "lm",
            )
            board.paste(
                (
                    pics["pairs", i]
                    if pair
                    else pics[i].resize((w, h), Image.Resampling.LANCZOS)
                ),
                (sub, y + 41),
            )
    return board


def preview():
    pics = {}
    checks = []
    for i in FRAMES:
        im, r = draw(i)
        pics[i] = im
        checks.append(r)
        print(r["scene"], r["checks"], r["audit"], flush=True)
    grid(pics).save(W / "layout_check.png")
    (W / "layout_check.json").write_text(json.dumps(checks, indent=2))


def compare(pics):
    from review import decode

    old = decode({"pairs": FRAMES}, "GF-008_v1.mp4")
    grid(pics, old).save(OUT / "gf_compare_v1.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    preview()
