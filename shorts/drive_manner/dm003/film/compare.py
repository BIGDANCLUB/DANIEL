"""Extract synchronized face crops from the release and the verified recast MP4."""

from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

# Zero-based 30 fps frames, centre and side in original 1080 x 1920 pixels.
# Each pair shares the exact same rectangle, even as the head turns.
SHOTS = [
    ("金森", "怒り", (412, 1180, 760), [38, 52]),
    ("水無瀬", "ミラーを見る", (529, 1245, 730), [91, 105, 125]),
    ("水無瀬", "急ブレーキ", (531, 1000, 685), [193, 218, 241]),
    ("水無瀬", "通報", (531, 1210, 720), [514, 544, 567, 579]),
    ("金森", "振り向く", (536, 1150, 440), [653, 662, 670]),
    ("金森", "事故の報告", (527, 1190, 620), [898, 919]),
    ("水無瀬", "録画を伝える", (498, 1180, 740), [1071]),
    ("警察官", "聞き取り", (406, 1160, 735), [1187, 1207, 1236]),
    ("金森", "驚き", (650, 1100, 850), [1256, 1259, 1263, 1274]),
    ("金森", "涙", (610, 1170, 675), [1337, 1358]),
]
FRAMES = {
    i: (person, action, rect) for person, action, rect, frames in SHOTS for i in frames
}


def crops(path):
    video = cv2.VideoCapture(str(path))
    assert (
        video.get(cv2.CAP_PROP_FPS) == 30
        and video.get(cv2.CAP_PROP_FRAME_COUNT) == 1410
    )
    try:
        for i in range(max(FRAMES) + 1):
            assert video.grab(), (path, i)
            if i in FRAMES:
                ok, frame = video.retrieve()
                assert ok and frame.shape == (1920, 1080, 3)
                cx, cy, size = FRAMES[i][2]
                x, y = cx - size // 2, cy - size // 2
                crop = frame[y : y + size, x : x + size]
                assert crop.shape[:2] == (size, size)
                yield i, Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
    finally:
        video.release()


def compare():
    old = Path("../../../release/drive_manner/DM-003.mp4")
    new = Path("/home/user/out/drive_manner/dm003_v4cast.mp4")
    side, gutter, gap, bar = 420, 24, 4, 54
    pitch = side * 2 + gap + gutter
    rows = (len(FRAMES) + 2) // 3
    height = 112 + rows * (side + bar + 12) + gutter
    sheet = Image.new("RGB", (3 * pitch + gutter, height), "#101923")
    draw = ImageDraw.Draw(sheet)
    face = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    title, label, small = [ImageFont.truetype(face, s) for s in (44, 25, 22)]
    white, mint, gray = "#f1f6fa", "#78ecd6", "#b8c9d9"
    draw.text(
        (gutter, 52),
        "DM-003   /   あおり運転で 車を降りた男",
        white,
        title,
        anchor="lm",
    )
    draw.text(
        (sheet.width - gutter, 52),
        f"同じ時刻・同じ範囲で比較    /    {len(FRAMES)} コマ    /    30 fps",
        gray,
        label,
        anchor="rm",
    )
    for j, ((i, left), (k, right)) in enumerate(
        zip(crops(old), crops(new), strict=True)
    ):
        assert i == k
        person, action, _ = FRAMES[i]
        version = "v4" if person == "水無瀬" else "v2"
        x = gutter + j % 3 * pitch
        y = 112 + j // 3 * (side + bar + 12)
        draw.text(
            (x, y + 24), f"{i / 30:05.2f} 秒    #{i:04d}", gray, label, anchor="lm"
        )
        draw.text((x + side - 10, y + 24), "完成版  draft6", white, small, anchor="rm")
        draw.text(
            (x + side + 14, y + 24), f"{person}  {version}", mint, label, anchor="lm"
        )
        draw.text((x + 2 * side, y + 24), action, gray, small, anchor="rm")
        for col, im in enumerate((left, right)):
            pos = (x + col * (side + gap), y + bar)
            sheet.paste(im.resize((side, side), Image.Resampling.LANCZOS), pos)
    sheet.save("compare_v4cast.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    compare()
