"""Export the upload files and compare the real crop rectangles."""

from PIL import Image, ImageDraw
from finish import OUT, DESKTOP, MOBILE, SAFE, circle, font, size, Y

DARK = "#0e151f"
SOFT = "#b9c8dc"
CYAN = "#58e0fd"


def icons_sheet(icons):
    canvas = Image.new("RGB", (2760, 1460), DARK)
    d = ImageDraw.Draw(canvas)
    for c, (im, label) in enumerate(zip(icons, ["PORTRAIT", "THE EMBRACE", "THE RED BAND"])):
        x = 516 + c * 896
        d.text((x, 60), chr(c + 65) + "    /    " + label, anchor="mm", font=font(31), fill=Y)
        for w, y in [(800, 518), (176, 1058), (98, 1238), (48, 1370)]:
            if c == 0:
                d.text((64, y), str(w), anchor="mm", font=font(26), fill=SOFT)
            p = circle(im, w)
            canvas.paste(p, (x - w // 2, y - w // 2), p)
    return canvas


def banners_sheet(banners):
    canvas = Image.new("RGB", (2704, 3 * 890 + 32), DARK)
    d = ImageDraw.Draw(canvas)
    for j, (im, label) in enumerate(
        zip(banners, ["THE WAY HOME", "THE EMBRACE", "NO LOOKING BACK"])
    ):
        top = 32 + j * 890
        d.text((48, top), chr(j + 65) + "   /   " + label, font=font(36), fill="white")
        d.text((48, top + 64), "TV    2560 × 1440", font=font(25), fill=SOFT)
        d.text((624, top + 64), "DESKTOP    2560 × 423", font=font(25), fill=CYAN)
        d.text((1005, top + 64), "SAFE    1235 × 338", font=font(25), fill=Y)
        x, y = 48, top + 114
        canvas.paste(size(im, 1280, 720), (x, y))
        for bounds, color in [(DESKTOP, CYAN), (SAFE, Y)]:
            l, t, r, b = bounds
            d.rectangle(
                (x + l // 2, y + t // 2, x + (r - 1) // 2, y + (b - 1) // 2), outline=color, width=3
            )
        for info, rect, w, h, off in [
            ("DESKTOP    2560 × 423", DESKTOP, 1280, 212, 114),
            ("MOBILE    1546 × 423", MOBILE, 1280, 350, 484),
        ]:
            d.text((1376, top + off - 50), info, font=font(25), fill=SOFT)
            canvas.paste(size(im.crop(rect), w, h), (1376, top + off))
        if j != 2:
            d.line((48, top + 867, 2656, top + 867), fill="#374353", width=2)
    return canvas


def publish(icons, banners):
    for prefix, group, limit, dims in [
        ("icon", icons, 4_000_000, (800, 800)),
        ("banner", banners, 6_000_000, (2560, 1440)),
    ]:
        assert len(group) == 3
        for k, frame in zip("ABC", group):
            target = OUT / f"{prefix}_{k}.png"
            assert frame.size == dims and frame.mode == "RGB"
            frame.save(target)
            if prefix == "banner" and target.stat().st_size > limit:
                jpg = target.with_suffix(".jpg")
                frame.save(jpg, quality=96, subsampling=0)
                assert jpg.stat().st_size <= limit
                target.unlink()
                target = jpg
            with Image.open(target) as im:
                im.verify()
            assert target.stat().st_size <= limit
            print(target.name, target.stat().st_size)
    icons_sheet(icons).save(OUT / "preview_icons.png")
    banners_sheet(banners).save(OUT / "preview_banners.png")
