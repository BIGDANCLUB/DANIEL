import json
import sys
from itertools import pairwise
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

mode = sys.argv[1]
fps = 30 if mode == "final" else 15
p = Path(".work", mode)
via = "--mp4" in sys.argv
film = Path("/home/user/out/drive_manner") / (
    "draft2.mp4" if fps == 30 else "draft2_preview.mp4"
)
cuts = json.loads(Path("cuts.json").read_text())
sel = []
for k, (a, b) in enumerate(pairwise(cuts), 1):
    first = int(np.ceil(a * fps))
    last = int(np.ceil(b * fps)) - 1
    if "--ends" in sys.argv:
        sel.extend([first, last])
    else:
        sel.extend(
            [
                first + round((last - first) * u)
                for u in (
                    [0.09, 0.51, 0.92]
                    if k
                    in [
                        2,
                        3,
                        8,
                        9,
                        10,
                        13,
                        14,
                        15,
                        19,
                        21,
                        22,
                        23,
                        24,
                        25,
                        26,
                        27,
                        28,
                        29,
                        31,
                    ]
                    else [0.5]
                )
            ]
        )
sel = sorted(set(sel))
frames = {}
if via:
    cap = cv2.VideoCapture(str(film))
    for i in range(50 * fps):
        assert cap.grab(), i
        if i in sel:
            ok, a = cap.retrieve()
            assert ok
            frames[i] = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))
    cap.release()
else:
    for i in sel:
        f = p / f"{i:04}.jpg"
        if f.exists():
            frames[i] = Image.open(f)
w = 184
h = 327
cols = 6
for idx in range(0, len(sel), 36):
    items = sel[idx : idx + 36]
    out = Image.new("RGB", (w * cols, h * ((len(items) + cols - 1) // cols)))
    for j, i in enumerate(items):
        if i not in frames:
            continue
        a = frames[i].resize((w, h), Image.Resampling.LANCZOS)
        pen = ImageDraw.Draw(a)
        pen.text((1, 1), f"{i:04}", fill="#53d8ff", stroke_width=1, stroke_fill="black")
        out.paste(a, (w * (j % cols), h * (j // cols)))
    out.save(
        ("" if via else ".work/")
        + mode
        + ("_ends" if "--ends" in sys.argv else "_contact")
        + str(1 + idx // 36)
        + ".jpg",
        quality=93,
    )
print(len(frames), "of", len(sel))
