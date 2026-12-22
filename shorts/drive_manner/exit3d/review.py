"""Compose the Japanese overview and the silent motion proof, then decode the proof."""

import json
import subprocess
import sys
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "out"
TMP = OUT.parent / ".tmp"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc"
GREEN = "#073f37"
INK = "#122f2d"
ACCENT = "#ffda66"


@lru_cache
def font(size, style="Bold"):
    return ImageFont.truetype(FONT.format(style), size, index=0)


def text(draw, xy, word, size, color=INK, style="Bold", align="lm"):
    draw.text(xy, word, font=font(size, style), fill=color, anchor=align)


groups = [
    (
        "列の横を抜ける黒いミニバン",
        [
            ("opening", "1", "左は出口の列 28台"),
            ("mint", "2", "列の中のミントの軽"),
            ("grip", "3", "左手の金時計"),
            ("watch", "3", "予約の約5分前"),
            ("window", "5", "右窓を通る黒"),
            ("amber", "6", "左合図とブレーキ"),
        ],
    ),
    (
        "右窓から見た3人  ｜  運転手は仮の人",
        [
            ("sedan", "8", "銀のセダン"),
            ("mob1", "8", "モブ1  会社員"),
            ("compact", "9", "コンパクトカー"),
            ("mob2", "9", "モブ2  女性"),
            ("truckBack", "10", "軽トラの平荷台"),
            ("mob3", "10", "モブ3  男性"),
        ],
    ),
    (
        "前が空いたまま本線に停車",
        [
            ("clear", "13", "黒の前は空き"),
            ("approach", "14", "後続Aの前方"),
            ("mirror", "14", "室内鏡の光"),
            ("hazards", "16", "最後尾のハザード"),
            ("flashB", "17", "大型Bの前照灯"),
            ("lineStop", "17", "車間を残して停止"),
        ],
    ),
    (
        "分岐を通過  ｜  次の出口まで12km",
        [
            ("fork", "19", "左へ分かれる列"),
            ("distance", "21", "合流後の距離標識"),
            ("mintRamp", "22", "水無瀬は出口へ"),
            ("shop", "23", "柵の外にある店"),
            ("later", "24", "予約の時刻"),
            ("alone", "25", "本線を走る黒"),
        ],
    ),
]


def overview():
    width, margin, gutter = 2268, 66, 18
    w = (width - 2 * margin - 5 * gutter) // 6
    h = round(16 * w / 9)
    line = h + 161
    height = 244 + len(groups) * line + 94
    sheet = Image.new("RGB", (width, height), "#f0f3ef")
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, width, 218), fill=GREEN)
    d.rectangle((0, 0, width, 9), fill=ACCENT)
    # The corner marker is the same up-left turn shown on the physical sign.
    d.rounded_rectangle(
        (margin, 51, margin + 122, 173), radius=18, outline="white", width=5
    )
    x, y = margin + 26, 78
    d.polygon(
        [
            (x, y),
            (x + 59, y),
            (x + 59, y + 11),
            (x + 21, y + 11),
            (x + 75, y + 65),
            (x + 64, y + 76),
            (x + 11, y + 22),
            (x + 11, y + 61),
            (x, y + 61),
        ],
        fill=ACCENT,
    )
    text(d, (222, 78), "DM-007    /    舞台・車両・カメラ", 30, "#bedfce", "Medium")
    text(d, (219, 139), "出口の列に 並ばない男", 61, "#ffffff", "Black")
    text(d, (width - margin, 81), "雪葉台出口　 8", 43, "white", "Bold", "rm")
    text(
        d,
        (width - margin, 145),
        "俯瞰の進行方向は上　↑　　 動画は縦 9：16",
        29,
        "#bedfce",
        "Medium",
        "rm",
    )
    for row, (section, views) in enumerate(groups):
        y = 244 + line * row
        text(d, (margin, y + 37), f"0{row + 1}", 38, "#0f7558", "Black")
        d.line((margin + 72, y + 21, margin + 72, y + 59), fill="#90b6a7", width=3)
        text(d, (margin + 93, y + 35), section, 34)
        for col, (key, number, caption) in enumerate(views):
            x = margin + col * (w + gutter)
            with Image.open(OUT / "views" / (key + ".jpg")) as image:
                sheet.paste(image.resize((w, h), Image.Resampling.LANCZOS), (x, y + 86))
            yy = y + 86 + h
            d.rectangle((x, yy, x + w - 1, yy + 57), fill="white")
            text(d, (x + 12, yy + 26), "#" + number, 20, "#17775f")
            text(d, (x + 63, yy + 26), caption, 22, INK, "Medium")
    y = height - 67
    d.line((margin, y, width - margin, y), fill="#afc9be", width=2)
    text(
        d,
        (margin, y + 30),
        "金森 v2　／　水無瀬 v6　　　停車位置  Z＝−16m　　　斜線の始まりまで  13.46m",
        24,
        GREEN,
        "Medium",
    )
    text(d, (width - margin, y + 30), "DM-007   •   EXIT 3D", 23, GREEN, "Bold", "rm")
    sheet.save(OUT / "overview.jpg", quality=94, subsampling=0)


def render_card(w, h, number):
    # Editorial captions are separate from the green roadside artwork.
    rows = {
        "13": [("本線で停車", 44)],
        "19": [("出口を通過", 44)],
        "21": [("次の出口まで12km", 43)],
        "25": [("並ばず出口を通過", 33), ("→ 次の出口まで12km", 40)],
    }[number]
    sc = w / 576
    rows = [(s, round(sz * sc)) for s, sz in rows]
    ww = round(max(font(size).getlength(s) for s, size in rows) + 54 * sc)
    hh = round(sum(size + 12 * sc for s, size in rows) + 23 * sc)
    # Leave the space ahead of the van and the two departing lanes unobscured.
    top = {"13": 0.716, "19": 0.858}.get(number, 0.094)
    x, y = (w - ww) // 2, round(h * top)
    layer = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        (x, y, x + ww, y + hh),
        radius=round(12 * sc),
        fill=(6, 30, 34, 237),
        outline=(233, 255, 241, 200),
        width=round(2 * sc),
    )
    yc = y + round(10 * sc)
    for j, (word, size) in enumerate(rows):
        yc += round(size * 0.5 + 5 * sc)
        text(
            d,
            (w // 2, yc),
            word,
            size,
            ACCENT if number == "21" or j else "white",
            "Bold",
            "mm",
        )
        yc += round(size * 0.5 + 6 * sc)
    return layer


def encode(clean=False):
    data = json.loads((OUT / "edit.json").read_text())
    fps, frames = data["fps"], data["frames"]
    source = TMP / "frames"
    target = TMP / "motion.mp4"
    cards = {}
    with Image.open(source / "0000.jpg") as first:
        w, h = first.size
    command = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-threads",
        "1",
        "-f",
        "image2pipe",
        "-framerate",
        str(fps),
        "-vcodec",
        "mjpeg",
        "-i",
        "pipe:0",
        "-an",
        "-filter_threads",
        "1",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-crf",
        "16",
        "-preset",
        "fast",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-movflags",
        "+faststart",
        str(target),
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        written = 0
        for item in data["edit"]:
            num = item["id"]
            if num in ("13", "19", "21", "25") and not clean and num not in cards:
                cards[num] = render_card(w, h, num)
            for i in range(item["frame"], item["frame"] + item["frames"]):
                assert i == written
                path = source / f"{i:04}.jpg"
                if num in cards:
                    with Image.open(path) as image:
                        layer = cards[num]
                        image.paste(layer, mask=layer.getchannel("A"))
                        buf = BytesIO()
                        image.save(buf, "JPEG", quality=98, subsampling=0)
                        proc.stdin.write(buf.getvalue())
                else:
                    proc.stdin.write(path.read_bytes())
                written += 1
        assert written == frames
    finally:
        proc.stdin.close()
        code = proc.wait()
    if code:
        raise RuntimeError(f"ffmpeg returned {code}")
    target.replace(OUT / "motion.mp4")
    verify()


def verify():
    path = OUT / "motion.mp4"
    doc = json.loads((OUT / "edit.json").read_text())
    meta = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-threads",
                "2",
                "-count_frames",
                "-show_entries",
                "stream=codec_name,codec_type,width,height,nb_read_frames,duration,avg_frame_rate",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    (stream,) = meta["streams"]
    assert (
        stream["codec_name"] == "h264" and stream["width"] * 16 == stream["height"] * 9
    )
    assert int(stream["nb_read_frames"]) == doc["frames"]
    assert abs(float(stream["duration"]) - doc["frames"] / doc["fps"]) < 0.001
    assert 50 < float(stream["duration"]) < 59
    assert {e["id"] for e in doc["edit"]} == {str(j) for j in range(1, 27)} | {"12b"}
    result = dict(**stream, cuts=len(doc["edit"]), bytes=path.stat().st_size)
    print(result)
    (OUT / "movie.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    {
        "overview": overview,
        "motion": encode,
        "clean": lambda: encode(True),
        "verify": verify,
    }[sys.argv[1]]()
