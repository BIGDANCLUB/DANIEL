"""表（3×3）や1枚の絵を切り抜いて paper/cut/ に置く。白い背景を外側から塗りつぶして消す。
使い方：
  python3 cutout_grid.py grid <原画.png> <名前の頭>        例：grid ../ref/anime/poses/MI001_I.png I → I1〜I9
  python3 cutout_grid.py gridbed <原画.png> <名前の頭>     ふとんがコマの下までつづく表（表K）
  python3 cutout_grid.py one  <原画.png> <名前> [bed]      bed：ふとんが下と横の端までつづく絵（下の端からは塗らない）
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
CUT = os.path.join(HERE, "cut")


def cut(im, thr=238, seeds_from=("top", "bottom", "left", "right"), side_until=1.0):
    a = np.array(im).astype(int)
    white = a.min(-1) > thr
    fill = Image.fromarray((white * 255).astype(np.uint8)).copy()
    W, H = fill.size
    pts = []
    if "top" in seeds_from:
        pts += [(x, 0) for x in range(0, W, 3)]
    if "bottom" in seeds_from:
        pts += [(x, H - 1) for x in range(0, W, 3)]
    for y in range(0, int(H * side_until), 3):
        if "left" in seeds_from:
            pts.append((0, y))
        if "right" in seeds_from:
            pts.append((W - 1, y))
    for p in pts:
        if fill.getpixel(p) == 255:
            ImageDraw.floodfill(fill, p, 128)
    bg = np.array(fill) == 128
    alpha = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    # 小さなごみ（はなれた点）は消す：いちばん大きい塊だけ残す
    bb = rgba.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    return rgba.crop((max(0, bb[0] - 4), max(0, bb[1] - 4), min(W, bb[2] + 4), min(H, bb[3] + 4)))


def save(c, k):
    c.save(os.path.join(CUT, f"{k}.png"))
    fp = os.path.join(CUT, "feet.json")
    feet = json.load(open(fp))
    al = np.array(c.getchannel("A")) > 128
    h, w = al.shape
    xs = np.where(al[int(h * 0.94):].any(0))[0]
    feet[k] = dict(foot=round(float(xs.mean() / w), 3) if len(xs) else 0.5, aspect=round(w / h, 4))
    json.dump(feet, open(fp, "w"), indent=1)
    print(k, c.size)


if __name__ == "__main__":
    mode, src, name = sys.argv[1:4]
    im = Image.open(src).convert("RGB")
    if mode in ("grid", "gridbed"):
        W, H = im.size
        a = np.array(im).min(-1)
        # 列と行の白いすき間をさがして3つに分ける（見つからなければ3等分）
        def splits(prof, n):
            out = []
            for k in (1, 2):
                c = int(n * k / 3)
                win = range(c - n // 12, c + n // 12)
                best = max(win, key=lambda i: prof[i])
                out.append(best)
            return [0] + out + [n]
        xs = splits((a > 240).mean(0), W)
        ys = splits((a > 240).mean(1), H)
        for r in range(3):
            for c in range(3):
                if mode == "gridbed":       # ふとんがコマの下と横の端までつづく表：枠線の内がわで切り、下からは塗らない
                    cell = im.crop((xs[c] + 10, ys[r] + 10, xs[c + 1] - 10, ys[r + 1] - 10))
                    save(cut(cell, thr=246, seeds_from=("top", "left", "right"), side_until=0.5), f"{name}{r * 3 + c + 1}")
                else:
                    cell = im.crop((xs[c], ys[r], xs[c + 1], ys[r + 1]))
                    save(cut(cell), f"{name}{r * 3 + c + 1}")
    else:
        bed = len(sys.argv) > 4 and sys.argv[4] == "bed"
        c = cut(im, thr=246, seeds_from=("top", "left", "right"), side_until=0.45) if bed else cut(im)
        save(c, name)
