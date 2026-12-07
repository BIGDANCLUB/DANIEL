"""三面図から、水無瀬の正面・横・うしろを切り抜く（背景の白を外側から塗りつぶして透明に）。
usage: python3 cutout.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "ref", "anime", "turnaround.webp")
VIEWS = {"front": (90, 500), "side": (600, 930), "back": (1060, 1460)}

im = Image.open(SRC).convert("RGB")
a = np.array(im).astype(int)
white = (a.min(-1) > 225)
# 外側からつながった白だけを背景にする（服の白いハイライトは残す）
mask = Image.fromarray((white * 255).astype(np.uint8))
fill = mask.copy()
W, H = fill.size
for x in range(0, W, 7):
    for y in (0, H - 1):
        if fill.getpixel((x, y)) == 255:
            ImageDraw.floodfill(fill, (x, y), 128)
for y in range(0, H, 7):
    for x in (0, W - 1):
        if fill.getpixel((x, y)) == 255:
            ImageDraw.floodfill(fill, (x, y), 128)
bg = np.array(fill) == 128
alpha = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
rgba = im.convert("RGBA")
rgba.putalpha(alpha)
for k, (x0, x1) in VIEWS.items():
    c = rgba.crop((x0, 0, x1, H))
    bb = c.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    c = c.crop((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3]))
    c.save(os.path.join(HERE, "cut", f"minase_{k}.png"))
    print(k, c.size)
