"""ポーズの絵（ref/anime/poses/001〜112.png）を切り抜いて cut/M01〜M112.png に。足の位置も feet.json に足す。"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "ref", "anime", "poses")
feet = json.load(open(os.path.join(HERE, "cut", "feet.json")))
for i in range(1, 113):
    im = Image.open(os.path.join(SRC, f"{i:03d}.png")).convert("RGB")
    a = np.array(im).astype(int)
    white = (a.min(-1) > 228)
    fill = Image.fromarray((white * 255).astype(np.uint8)).copy()   # copy：numpy と共有のままだと塗れない
    W, H = fill.size
    for x in range(0, W, 5):
        for y in (0, H - 1):
            if fill.getpixel((x, y)) == 255:
                ImageDraw.floodfill(fill, (x, y), 128)
    for y in range(0, H, 5):
        for x in (0, W - 1):
            if fill.getpixel((x, y)) == 255:
                ImageDraw.floodfill(fill, (x, y), 128)
    bg = np.array(fill) == 128
    alpha = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    bb = rgba.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    c = rgba.crop((max(0, bb[0] - 4), max(0, bb[1] - 4), min(W, bb[2] + 4), bb[3]))
    k = f"M{i:02d}"
    c.save(os.path.join(HERE, "cut", f"{k}.png"))
    al = np.array(c.getchannel("A")) > 128
    h, w = al.shape
    xs = np.where(al[int(h * 0.94):].any(0))[0]
    feet[k] = dict(foot=round(float(xs.mean() / w), 3), aspect=round(w / h, 4))
    print(k, c.size, feet[k])
json.dump(feet, open(os.path.join(HERE, "cut", "feet.json"), "w"), indent=1)
