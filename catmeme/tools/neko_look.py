"""面白猫動画の素材を調べる（neko_clip.py の設定を書く前に）：長さ・場面の切れ目・下の白い帯・コマの一覧（0.25秒おき）。
python3 tools/neko_look.py 動画 出力.jpg"""
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

V, OUT = sys.argv[1:3]
cap = cv2.VideoCapture(V)
fps = cap.get(5)
n = int(cap.get(7))
dur = n / fps
print("fps", round(fps, 2), "frames", n, "sec", round(dur, 2), "size", int(cap.get(3)), int(cap.get(4)))
prev, i, acc = None, 0, None
while True:
    ok, f = cap.read()
    if not ok:
        break
    g = cv2.cvtColor(cv2.resize(f, (72, 128)), cv2.COLOR_BGR2GRAY).astype(float)
    if prev is not None and np.abs(g - prev).mean() > 30:
        print("cut", round(i / fps, 2), "明るさ", round(g.mean()))
    if i % 30 == 0:
        w = (f.min(axis=2).mean(axis=1) > 235)
        acc = w if acc is None else acc & w
    prev = g
    i += 1
ys = np.where(acc)[0]
print("いつも白い行", (int(ys.min()), int(ys.max()), len(ys)) if len(ys) else None)
step = max(0.25, dur / 72)
ims = []
for t in np.arange(0, dur - 0.02, step):
    cap.set(1, int(round(t * fps)))
    ok, f = cap.read()
    if not ok:
        continue
    h, w = f.shape[:2]
    im = Image.fromarray(cv2.cvtColor(cv2.resize(f, (144, int(144 * h / w))), cv2.COLOR_BGR2RGB))
    ImageDraw.Draw(im).text((4, 4), f"{t:.2f}", fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    ims.append(im)
cols = 12
hh = ims[0].height
o = Image.new("RGB", (144 * cols, hh * ((len(ims) + cols - 1) // cols)))
for j, im in enumerate(ims):
    o.paste(im, ((j % cols) * 144, (j // cols) * hh))
o.save(OUT)
