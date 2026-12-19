"""Compare the same actions in the release and the re-timed film."""

import json
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

# The release is fixed at 30 fps. Each entry gives the continuous time range of
# its shot, the crop in master pixels (centre x, centre y, side) and frame IDs.
# Match the same fraction of each shot so longer lines don't shift later pairs.
SCENES = [
    (
        "水無瀬",
        "glance",
        "ミラーを見る",
        3.03,
        4.50,
        (529, 1245, 730),
        [92, 102, 114, 116, 130],
    ),
    (
        "水無瀬",
        "brake",
        "急ブレーキ",
        6.34,
        8.17,
        (531, 1000, 685),
        [195, 205, 214, 221, 226, 233, 243],
    ),
    (
        "水無瀬",
        "help",
        "110番",
        17.08,
        19.42,
        (531, 1210, 720),
        [524, 540, 544, 551, 579],
    ),
    ("水無瀬", "calm", "録画の説明後", 35.42, 36.69, (498, 1180, 740), [1096]),
    ("金森", "anger", "いらだつ", 1.05, 2.03, (412, 1180, 760), [38, 52]),
    ("金森", "turn", "振り向く", 21.48, 22.60, (536, 1150, 440), [657, 661, 665]),
    ("金森", "call", "事故の報告", 29.85, 31.22, (527, 1190, 620), [898, 919]),
    ("金森", "startle", "聞き返す", 41.86, 43.09, (650, 1100, 850), [1263, 1269, 1283]),
    ("金森", "tears", "涙", 44.44, 46.16, (610, 1170, 675), [1337, 1358]),
]


def pairs():
    shots = {s["name"]: s for s in json.loads(Path("shots.json").read_text())}
    for person, name, action, start, end, rect, frames in SCENES:
        shot = shots[name]
        for i in frames:
            progress = (i / 30 - start) / (end - start)
            k = round(30 * (shot["start"] + progress * (shot["end"] - shot["start"])))
            assert 0 <= progress < 1 and shot["start"] <= k / 30 < shot["end"]
            yield person, action, rect, i, k


def crops(path, frames):
    video = cv2.VideoCapture(str(path))
    assert video.get(cv2.CAP_PROP_FPS) == 30
    result = {}
    try:
        for i in range(max(frames) + 1):
            assert video.grab(), (path, i)
            if i in frames:
                ok, frame = video.retrieve()
                assert ok and frame.shape == (1920, 1080, 3)
                cx, cy, size = frames[i]
                x, y = cx - size // 2, cy - size // 2
                crop = frame[y : y + size, x : x + size]
                assert crop.shape[:2] == (size, size)
                result[i] = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
    finally:
        video.release()
    return result


def compare():
    samples = list(pairs())
    old = crops(
        Path("../../../release/drive_manner/DM-003.mp4"),
        {i: rect for _, _, rect, i, _ in samples},
    )
    new = crops(
        Path("/home/user/out/drive_manner/dm003_v4cast2.mp4"),
        {k: rect for _, _, rect, _, k in samples},
    )
    assert len(old) == len(new) == len(samples)
    side, gutter, gap, bar = 420, 24, 4, 54
    pitch = side * 2 + gap + gutter
    rows = (len(samples) + 2) // 3
    height = 112 + rows * (side + bar + 12) + gutter
    sheet = Image.new("RGB", (3 * pitch + gutter, height), "#101923")
    draw = ImageDraw.Draw(sheet)
    face = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    title, label, small = [ImageFont.truetype(face, s) for s in (44, 25, 22)]
    white, mint, gray = "#f1f6fa", "#78ecd6", "#b8c9d9"
    draw.text(
        (gutter, 52), "DM-003   /   水無瀬と金森の表情", white, title, anchor="lm"
    )
    draw.text(
        (sheet.width - gutter, 52),
        f"左  完成版    /    右  修正版      ・      同じ場面の {len(samples)} 組      ・      30 fps",
        gray,
        label,
        anchor="rm",
    )
    for j, (person, action, _, i, k) in enumerate(samples):
        x = gutter + j % 3 * pitch
        y = 112 + j // 3 * (side + bar + 12)
        draw.text((x, y + 24), f"{person}   {action}", white, label, anchor="lm")
        draw.text(
            (x + side - 12, y + 24),
            f"完成版  {i / 30:05.2f} 秒",
            gray,
            small,
            anchor="rm",
        )
        draw.text(
            (x + side + 16, y + 24),
            f"修正版  {k / 30:05.2f} 秒",
            mint,
            label,
            anchor="lm",
        )
        draw.text(
            (x + 2 * side, y + 24), f"#{i:04d}  →  #{k:04d}", gray, small, anchor="rm"
        )
        for col, im in enumerate((old[i], new[k])):
            pos = (x + col * (side + gap), y + bar)
            sheet.paste(im.resize((side, side), Image.Resampling.LANCZOS), pos)
    sheet.save("compare_emote.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    compare()
