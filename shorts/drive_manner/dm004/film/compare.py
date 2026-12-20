"""Compare corresponding decoded frames, retaining the subtitles and whole viewport."""

from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(2)
out = Path("/home/user/out/drive_manner")
# The first four rows show the driver. The last row shows the two phases
# of the hazards and the view through the passenger window.
frames = [
    (2, 92),
    (2, 109),
    (2, 119),
    (5, 270),
    (5, 279),
    (5, 293),
    (16, 942),
    (16, 948),
    (16, 954),
    (17, 992),
    (17, 1004),
    (17, 1025),
    (16, 957),
    (16, 967),
    (17, 1031),
]
width, height = 378, 512
pitch, row = width * 2 + 32, height + 64
sheet = Image.new("RGB", (pitch * 3 + 8, row * 5 + 12), "#111723")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 23)
positions = {f: (i, n) for i, (n, f) in enumerate(frames)}
for side, label in enumerate(("draft2", "draft3")):
    video = cv2.VideoCapture(str(out / f"dm004_{label}.mp4"))
    assert (
        video.get(cv2.CAP_PROP_FPS) == 30
        and video.get(cv2.CAP_PROP_FRAME_COUNT) == 1410
    )
    for i in range(max(positions) + 1):
        assert video.grab(), (label, i)
        if i not in positions:
            continue
        ok, bgr = video.retrieve()
        assert ok and bgr.shape == (1920, 1080, 3)
        j, scene = positions[i]
        x = 18 + j % 3 * pitch + side * (width + 4)
        y = 10 + j // 3 * row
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
sheet.save("compare_minase.jpg", quality=94, subsampling=0)
