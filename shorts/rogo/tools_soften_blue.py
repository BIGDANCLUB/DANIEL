"""サムネ用の絵で、顔の「青ざめ」を弱める。
usage: python3 tools_soften_blue.py in.png out.png x0 y0 x1 y1 forehead_y [keep=0.3]
  (x0,y0)-(x1,y1)：顔のまわりの範囲。forehead_y より上（額）だけ、うすい青を keep の割合で残す。
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
x0, y0, x1, y1, fy = map(int, sys.argv[3:8])
keep = float(sys.argv[8]) if len(sys.argv) > 8 else 0.3
im = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
H, W = r.shape
yy, xx = np.mgrid[0:H, 0:W]
box = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
blue = box & (((b > r + 25) & (b > g + 5)) | ((b > g + 20) & (b > r - 25)))
# 肌の色：範囲の下半分で、肌らしい色の中央値
skinm = box & (yy > (y0 + y1) / 2) & (r > b + 40) & (r > 120)
skin = np.median(im[skinm], axis=0)
L = 0.299 * r + 0.587 * g + 0.114 * b
Lb = np.median(L[blue])
ratio = np.clip(L / Lb, 0.25, 1.25)[..., None]
newskin = np.clip(skin[None, None, :] * ratio, 0, 255)
# 額だけ、うすい青を残す（上ほど濃く、forehead_y で0）
a = np.clip((fy - yy) / 40.0, 0, 1) * keep
tint = np.clip(np.array([125, 165, 245], np.float32)[None, None, :] * ratio, 0, 255)
out = newskin * (1 - a[..., None]) + tint * a[..., None]
mask = Image.fromarray((blue * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2))
m = (np.asarray(mask).astype(np.float32) / 255)[..., None]
res = im * (1 - m) + out * m
Image.fromarray(res.astype(np.uint8)).save(dst)
print("青の画素", int(blue.sum()), "肌の色", skin.astype(int))
