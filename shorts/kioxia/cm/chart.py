"""画面の中のチャートを、国宝（キオクシア 285A）の2026年の値動きの形に描きかえる。
1月から、直近でいちばん下がった所（11月25日 6,895円）まで。分割（10月に1対3）に合わせて調整ずみ。
点は報道にあった日付と株価。その間は直線でつなぎ、細かいゆれを少し足している（日々の正確な値ではない）。"""
import datetime, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
PTS = [("01-06", 3648), ("04-01", 7267), ("05-07", 14470), ("05-15", 14817), ("06-22", 37567), ("07-01", 29377), ("07-10", 25667),
       ("07-17", 17370), ("07-28", 14850), ("10-30", 10200), ("11-06", 8511), ("11-20", 7307), ("11-25", 6895)]
def series():
    d0 = datetime.date(2026, 1, 6)
    xs = [(datetime.date(2026, int(a[:2]), int(a[3:])) - d0).days for a, _ in PTS]; ys = [v for _, v in PTS]
    x = np.arange(0, xs[-1] + 1); y = np.interp(x, xs, ys)
    rs = np.random.RandomState(7); n = rs.randn(len(x)); n = np.convolve(n, np.ones(4) / 4, "same")
    y = y * (1 + 0.035 * n); y[xs] = ys
    return x, y
def panel(w=900, h=560):
    x, y = series(); im = Image.new("RGB", (w, h), (22, 20, 28)); d = ImageDraw.Draw(im)
    for i in range(1, 5): d.line((0, h * i / 5, w, h * i / 5), fill=(44, 42, 54), width=2)
    px = 50 + x / x[-1] * (w - 100); py = h - 50 - (y - 0) / (y.max() * 1.06) * (h - 90)
    pts = list(zip(px, py))
    glow = Image.new("RGB", (w, h), (0, 0, 0)); ImageDraw.Draw(glow).line(pts, fill=(255, 20, 50), width=26, joint="curve")
    im = Image.fromarray(np.clip(np.asarray(im).astype(int) + np.asarray(glow.filter(ImageFilter.GaussianBlur(14))).astype(int) * 0.7, 0, 255).astype(np.uint8))
    ImageDraw.Draw(im).line(pts, fill=(255, 40, 70), width=12, joint="curve")
    return im
def coeffs(dst, src):                                   # 出力の4点 dst → 元の4点 src
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    return np.linalg.solve(np.array(m, float), np.array(src, float).reshape(8))
QUAD = {"b1": [(1574, 290), (1903, 235), (1857, 586), (1510, 543)], "b2": [(1420, 674), (1846, 676), (1768, 1010), (1340, 982)], "b3": [(724, 74), (1220, 74), (1220, 343), (724, 343)]}
KEEP = {"b1": (1828, 500, 1920, 700)}                    # 手前の物（マグカップ）は元のまま残す
BLUR = {"b1": 3.0, "b2": 3.5, "b3": 3.0}
for k, q in QUAD.items():
    base = Image.open(os.path.join(HERE, "live/orig", k + ".png")).convert("RGB"); p = panel()
    c = coeffs(q, [(0, 0), (p.width, 0), (p.width, p.height), (0, p.height)])
    warped = p.transform(base.size, Image.PERSPECTIVE, tuple(c), Image.BICUBIC).filter(ImageFilter.GaussianBlur(BLUR[k]))
    mask = Image.new("L", base.size, 0); ImageDraw.Draw(mask).polygon(q, fill=255); mask = mask.filter(ImageFilter.GaussianBlur(3))
    out = Image.composite(warped, base, mask)
    if k in KEEP: out.paste(base.crop(KEEP[k]), KEEP[k][:2])
    out.save(os.path.join(HERE, "live", k + ".png"))
panel().save(os.path.join(HERE, "chart_panel.png")); print("ok")
