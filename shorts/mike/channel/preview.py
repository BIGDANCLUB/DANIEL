"""Check dimensions and file sizes, then export the two comparison sheets."""

from PIL import Image, ImageDraw
from finish import DESKTOP, MOBILE, SAFE, RESAMPLE, font, Y

DARK = "#101724"
SOFT = "#c7d4e5"
CYAN = "#58e0fd"


def icons_sheet(icon):
    sheet = Image.new("RGB", (1256, 896), DARK)
    d = ImageDraw.Draw(sheet)
    for width, x, y in [(800, 48, 48), (176, 925, 139), (98, 964, 407), (48, 989, 613)]:
        mask = Image.new("L", (width * 4, width * 4))
        ImageDraw.Draw(mask).ellipse((0, 0, width * 4 - 1, width * 4 - 1), fill=255)
        dims = (width, width)
        sheet.paste(icon.resize(dims, RESAMPLE), (x, y), mask.resize(dims, RESAMPLE))
        d.text(
            (1146, y + width // 2) if width != 800 else (80, 49),
            str(width) + " px",
            anchor="mm",
            font=font(23),
            fill=SOFT,
        )
    return sheet


def banners_sheet(banner):
    sheet = Image.new("RGB", (2656, 1419), DARK)
    d = ImageDraw.Draw(sheet)
    d.text((48, 36), "TV    2560 × 1440", font=font(27), fill=SOFT)
    d.text((610, 36), "DESKTOP    2560 × 423", font=font(26), fill=CYAN)
    d.text((1012, 36), "SAFE    1235 × 338", font=font(26), fill=Y)
    x, y = 48, 96
    sheet.paste(banner.resize((1280, 720), RESAMPLE), (x, y))
    for bounds, color in [(DESKTOP, CYAN), (SAFE, Y)]:
        l, t, r, b = bounds
        d.rectangle(
            (x + l // 2, y + t // 2, x + (r - 1) // 2, y + (b - 1) // 2), outline=color, width=3
        )
    d.text((1373, 36), "SAFE AREA    1235 × 338", font=font(26), fill=Y)
    sheet.paste(banner.crop(SAFE), (1373, 96))
    d.text((1373, 463), "MOBILE    1546 × 423", font=font(26), fill=SOFT)
    sheet.paste(banner.crop(MOBILE).resize((1235, 338), RESAMPLE), (1373, 518))
    d.text((48, 888), "DESKTOP    2560 × 423", font=font(27), fill=CYAN)
    sheet.paste(banner.crop(DESKTOP), (48, 948))
    return sheet


def publish(icon, banner, dest):
    for name, im, limit, dims in [
        ("icon", icon, 4_000_000, (800, 800)),
        ("banner", banner, 6_000_000, (2560, 1440)),
    ]:
        assert im.size == dims and im.mode == "RGB"
        path = dest / (name + ".png")
        im.save(path)
        with Image.open(path) as check:
            check.verify()
        assert path.stat().st_size <= limit
        print(path, path.stat().st_size)
    icons_sheet(icon).save(dest / "preview_icons.png")
    banners_sheet(banner).save(dest / "preview_banners.png")
