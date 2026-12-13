"""Check the encoded preview itself and sample every cut, including both result cards."""

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MOVIE = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path("/home/user/out/drive_manner/draft1_preview.mp4")
)
info = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            MOVIE,
        ]
    )
)
v = next(x for x in info["streams"] if x["codec_type"] == "video")
a = next(x for x in info["streams"] if x["codec_type"] == "audio")
print(
    v["width"],
    v["height"],
    v["avg_frame_rate"],
    v["nb_frames"],
    v["duration"],
    a["codec_name"],
    a["duration"],
)
assert (v["width"], v["height"], v["avg_frame_rate"], int(v["nb_frames"])) == (
    540,
    960,
    "15/1",
    750,
)
assert max(abs(float(t["duration"]) - 50) for t in [v, a]) < 0.04
decoded = np.frombuffer(
    subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            MOVIE,
            "-map",
            "0:a",
            "-ac",
            "1",
            "-ar",
            "24000",
            "-f",
            "s16le",
            "pipe:1",
        ]
    ),
    "<i2",
)
with wave.open(str(ROOT / "audio/mix.wav")) as w:
    mix = np.frombuffer(w.readframes(w.getnframes()), "<i2")
corr = np.corrcoef(mix, decoded[: len(mix)])[0, 1]
assert corr > 0.98
print("audio correlation", round(float(corr), 5))
times = [
    0,
    0.78,
    1.44,
    2.75,
    3.96,
    5.73,
    7.34,
    9.67,
    11.11,
    12.56,
    13.21,
    14.67,
    15.43,
    16.43,
    17.68,
    19.92,
    22.03,
    23.15,
    24.45,
    25.55,
    26.83,
    27.87,
    29.02,
    31.25,
    33.1,
    33.76,
    34.92,
    35.76,
    36.43,
    37.34,
    38.15,
    39.87,
    40.8,
    41.44,
    42.77,
    43.36,
    44.64,
    45.41,
    46.55,
    47.08,
    47.92,
    49.86,
]
frames = [round(t * 15) for t in times]
w, h = 216, 384
sheet = Image.new("RGB", ((w + 10) * 7 + 10, (h + 38) * 6 + 10), "#19212b")
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
d = ImageDraw.Draw(sheet)
with subprocess.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        MOVIE,
        "-map",
        "0:v",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ],
    stdout=subprocess.PIPE,
) as proc:
    for i in range(750):
        data = proc.stdout.read(540 * 960 * 3)
        assert len(data) == 540 * 960 * 3
        if i not in frames:
            continue
        n = frames.index(i)
        x, y = 10 + (n % 7) * (w + 10), 10 + (n // 7) * (h + 38)
        im = Image.frombytes("RGB", (540, 960), data)
        sheet.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        d.text((x + 5, y + h + 4), f"{i / 15:05.2f} s", font=font, fill="#ffd938")
    assert not proc.stdout.read(1)
    assert proc.wait() == 0
sheet.save(ROOT / "scenes/draft1_contact.jpg", quality=93, subsampling=0)
