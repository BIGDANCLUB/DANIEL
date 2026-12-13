"""Review contiguous 30 fps close-ups, cropped from native frames."""

from finish_hm import *

REGIONS = {
    "lower": (0, 75, (300, 460, 775, 1190), 138),
    "foot": (1242, 1331, (505, 870, 912, 1236), 166),
    "titles": (2040, 2076, (90, 119, 990, 475), 260),
    "sand": (2996, 3087, (172, 456, 910, 1220), 158),
    "second": (3671, 3769, (0, 362, 1080, 1190), 184),
}


def montage(key):
    start, end, crop, w = REGIONS[key]
    h = round(w * (crop[3] - crop[1]) / (crop[2] - crop[0]))
    columns = 6 if key == "titles" else 9
    per = columns * 6
    for page, i in enumerate(range(start, end, per), 1):
        stop = min(end, i + per)
        result = Image.new(
            "RGB",
            (columns * w, ((stop - i + columns - 1) // columns) * (h + 22)),
            "#1e2836",
        )
        d = ImageDraw.Draw(result)
        for j, k in enumerate(range(i, stop)):
            x, y = j % columns * w, j // columns * (h + 22)
            with Image.open(FRAMES / f"{k:05}.png") as im:
                result.paste(
                    im.crop(crop).resize((w, h), Image.Resampling.LANCZOS), (x, y)
                )
            d.text((x + 7, y + h + 2), f"{k//30}.{k%30:02}", font_size=14, fill="white")
        result.save(FINAL / f"{key}_{page:02}.jpg", quality=94)


if __name__ == "__main__":
    for name in sys.argv[1:] or REGIONS:
        montage(name)
