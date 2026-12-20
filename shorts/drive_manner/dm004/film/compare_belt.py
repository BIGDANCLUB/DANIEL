"""Match Minase's three close shots by time within the cut, using the two masters."""

import json
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(2)
out = Path("/home/user/out/drive_manner")
shots = {s["name"]: s for s in json.loads(Path("shots.json").read_text())}
# Draft 4 in-points and sample frames. Keep the entire area below the fixed title.
samples = [
    ("check", 2.90, [93, 108, 130]),
    ("surprise", 8.87, [270, 284, 294]),
    ("recheck", 39.33, [1182, 1188, 1193]),
]
width, height = 450, 609
pitch, row = width * 2 + 34, height + 65
sheet = Image.new("RGB", (pitch * 3 + 6, row * len(samples) + 8), "#111723")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 23)
for side, label in enumerate(("draft4", "draft5")):
    video = cv2.VideoCapture(str(out / f"dm004_{label}.mp4"))
    assert video.get(cv2.CAP_PROP_FPS) == 30
    positions = {}
    for r, (name, start, frames) in enumerate(samples):
        cut = shots[name]
        shift = round(30 * (cut["start"] - start))
        for c, frame in enumerate(frames):
            assert cut["start"] <= (frame + shift) / 30 < cut["end"]
            positions[frame + shift * side] = (r, c, cut["n"])
    for i in range(max(positions) + 1):
        assert video.grab(), (label, i)
        if i not in positions:
            continue
        ok, bgr = video.retrieve()
        assert ok and bgr.shape == (1920, 1080, 3)
        r, c, scene = positions[i]
        x = 18 + c * pitch + side * (width + 4)
        y = 10 + r * row
        color = "#ffda16" if side else "#c2cada"
        draw.text((x + 7, y), label, font=font, fill=color)
        draw.text(
            (x + width - 10, y),
            f"#{scene}    {i / 30:.2f} 秒",
            font=font,
            fill=color,
            anchor="ra",
        )
        draw.rectangle((x, y + 42, x + width - 1, y + 45), fill=color)
        thumb = cv2.resize(bgr[458:], (width, height), interpolation=cv2.INTER_AREA)
        sheet.paste(Image.fromarray(thumb[:, :, ::-1]), (x, y + 46))
    video.release()
sheet.save("compare_belt.jpg", quality=94, subsampling=0)
