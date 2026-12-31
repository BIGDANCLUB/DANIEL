"""Sharp ground for the scramble (about 5 cm a pixel): roadway, pavement, kerbs, zebras and stop lines, traced from the survey photo.
  FILM=<shibuya folder> python3 crossing_paint.py   -> build/crossing.png (rect -100..100 m)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
N, R = 4096, 100.0; k = N / (2 * R); P = lambda q: [((x + R) * k, (z + R) * k) for x, z in q]
ROAD = [[(17, -100), (13, -60), (9, -40), (6, -24), (5, -13), (-20, -13), (-42, -14), (-78, -14), (-100, -10), (-100, 3), (-80, 1), (-42, 3), (-28, 7), (-21, 11), (-20, 18), (-27, 24), (-33, 52), (-40, 75), (1, 72), (2, 40), (0, 25), (9, 21), (19, 14), (28, 12), (55, 12.5), (100, 13), (100, 1), (55, 3), (30, 3), (24, -6), (20, -15), (21, -24), (25, -40), (29, -60), (36, -100)]]
ZEBRA = [[(4.3, -18.5), (19.1, -17.6), 9], [(-3.5, -13.6), (12.8, 12.8), 9.5], [(24.3, -5.6), (22.3, 11.5), 7.6], [(-24.6, -11.2), (-26.8, 6.4), 6.8], [(-18.8, 15.2), (9.2, 20.0), 6.4]]
rd = Image.new('L', (N, N)); ImageDraw.Draw(rd).polygon(P(ROAD[0]), fill=255); rd = np.asarray(rd.filter(ImageFilter.GaussianBlur(26))) > 127
rng = np.random.default_rng(5); n1 = rng.normal(0, 1, (N, N)).astype(np.float32); big = ndimage.zoom(ndimage.gaussian_filter(rng.normal(0, 1, (256, 256)), 3), 16, order=1)[:N, :N]; mid = ndimage.gaussian_filter(n1, 3)
y, x = np.mgrid[0:N, 0:N].astype(np.float32); X = x / k - R; Z = y / k - R
road = 62 + n1 * 5 + mid * 26 + big * 45; pave = 118 + n1 * 3 + mid * 12 + big * 60; j = (np.abs(((X * .94 + Z * .34) / .6) % 1 - .5) > .47) | (np.abs(((-X * .34 + Z * .94) / .3) % 1 - .5) > .45); pave = np.where(j, pave - 17, pave)
o = np.where(rd[..., None], road[..., None] * np.array([1.0, 1.0, 1.02]), pave[..., None] * np.array([1.03, 1.0, .95]))
d = ndimage.distance_transform_edt(~rd) / k; o[(d > 0) & (d < .22)] = 165                                            # kerb
paint = Image.new('L', (N, N)); g = ImageDraw.Draw(paint)
for (ax, az), (bx, bz), w in ZEBRA:
    L = np.hypot(bx - ax, bz - az); u = ((bx - ax) / L, (bz - az) / L); s = 0
    while s < L - .4: g.polygon(P([(ax + u[0] * a - u[1] * c, az + u[1] * a + u[0] * c) for a, c in ((s, -w / 2), (s + .45, -w / 2), (s + .45, w / 2), (s, w / 2))]), fill=255); s += .9
line = lambda a, b, w=.15: g.line(P([a, b]), fill=235, width=max(2, int(w * k)))
line((8, -26), (14.5, -25.6), .45); line((-31, -12), (-31.8, -5), .45); line((31, 7.6), (31, 12), .45)                # stop lines
for a, b in (((15, -26), (24, -100)), ((-32, -5), (-78, -7)), ((31, 7.5), (100, 7.5))): line(a, b, .14)               # centre lines
for a, b in (((18.5, -26), (28.5, -100)), ((11, -28), (20.5, -100)), ((-32, -1), (-78, -3)), ((-32, -9), (-78, -10.5))):
    for t in np.arange(0, 1, .075): line((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (a[0] + (b[0] - a[0]) * (t + .035), a[1] + (b[1] - a[1]) * (t + .035)), .12)
m = np.asarray(paint).astype(np.float32) / 255 * np.clip(.93 + mid * .5 - (n1 > 2.2) * .5, 0, 1); o = o * (1 - m[..., None]) + 212 * m[..., None]
r = np.hypot(X, Z); al = np.clip((92 - r) / 14, 0, 1) * np.where(rd, 1, np.clip((54 - X) / 3, 0, 1) * np.clip((62 - Z) / 6, 0, 1))
Image.fromarray(np.dstack([np.clip(o, 0, 255), al * 255]).astype(np.uint8)).save(os.environ['FILM'] + '/build/crossing.png'); print('crossing painted')
