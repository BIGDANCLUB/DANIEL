"""Compare the actual delivered streams when both renders come from this edit."""

import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(2)
folder = Path("/home/user/out/drive_manner")
files = [folder / f"dm007_{name}.mp4" for name in ("preview", "draft1")]
small, full = [cv2.VideoCapture(str(p)) for p in files]
count = int(small.get(cv2.CAP_PROP_FRAME_COUNT))
assert count and int(full.get(cv2.CAP_PROP_FRAME_COUNT)) == 2 * count
delta = []


def read_frame(stream):
    ok, im = stream.read()
    assert ok
    return cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)[115:]


for _ in range(count):
    a, b = read_frame(small), read_frame(full)
    delta.append(float(cv2.absdiff(a, b).mean()))
    assert full.grab()
for video in (small, full):
    assert not video.read()[0]
    video.release()
tracks = [
    subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(p), "-vn", "-f", "s16le", "-"]
    )
    for p in files
]
report = {
    "pairedFrames": count,
    "decodedSoundIdentical": tracks[0] == tracks[1],
    "meanAbsDeltaRGB": round(float(np.mean(delta)), 3),
    "maximumMeanDeltaRGB": round(max(delta), 3),
    "largestDifferenceSec": round(int(np.argmax(delta)) / 15, 4),
}
print(report)
assert report["decodedSoundIdentical"] and max(delta) < 12
Path("comparison.json").write_text(json.dumps(report, indent=2) + "\n")
