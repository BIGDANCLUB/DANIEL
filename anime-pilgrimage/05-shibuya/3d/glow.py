"""What street lamps and shop windows throw on the ground after dark: a colour map over the whole middle patch, from the block outlines.
  FILM=<shibuya folder> python3 glow.py   -> build/glow.jpg, build/glow.json (rectangle and the list of lively places)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../3d')
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import geo, config
B = geo.FILM + '/build/'; P = json.load(open(B + 'scene.json'))['patches']; Q = [P[n]['rect'] for n in getattr(config, 'GLOW', ['mid'])]; R = [min(q[0] for q in Q), min(q[1] for q in Q), max(q[2] for q in Q), max(q[3] for q in Q)]; C = 2.0; W, H = int((R[2] - R[0]) / C), int((R[3] - R[1]) / C)
# x, z, radius, strength: the crossing, Center-gai, Dogenzaka, the station, Miyamasuzaka, Harajuku, Omotesando, Shinjuku station east and south
BUSY = [[0, 0, 95, 1.0], [-110, -60, 130, .85], [-190, 30, 150, .6], [130, 70, 150, .55], [330, -40, 170, .4], [60, -210, 150, .45], [440, -1010, 220, .55], [820, -760, 260, .4], [90, -3420, 260, .8], [-60, -3330, 170, .6], [160, -3560, 220, .9]]
BUSY = getattr(config, 'BUSY', BUSY)
im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); hi = Image.new('L', (W, H)); dh = ImageDraw.Draw(hi)
for a in list(config.SURVEY_RECT) + ['rest']:
    f = B + f'blocks_{a}.json'
    if not os.path.exists(f): continue
    for b in json.load(open(f)):
        q = [((x - R[0]) / C, (z - R[1]) / C) for x, z in b['ring']]; d.polygon(q, fill=255)
        if b['top'] - b['ground'] > 7: dh.polygon(q, fill=255)
m = np.asarray(im) > 0; h = np.asarray(hi) > 0; Z, X = np.mgrid[0:H, 0:W].astype(np.float32); X = R[0] + (X + .5) * C; Z = R[1] + (Z + .5) * C
busy = np.zeros((H, W), np.float32)
for x, z, r, k in BUSY: busy = np.maximum(busy, k * np.exp(-((X - x) ** 2 + (Z - z) ** 2) / (2 * r * r)))
rng = np.random.default_rng(4); edge = (ndimage.binary_dilation(h) & ~h).astype(np.float32); street = ~m & (ndimage.distance_transform_edt(~m) * C < 34)
warm = rng.random((H // 6 + 1, W // 6 + 1)).repeat(6, 0).repeat(6, 1)[:H, :W]; tone = np.stack([1.0 + 0 * warm, .70 + .22 * warm, .40 + .52 * warm], -1).astype(np.float32); hue = rng.random((H // 9 + 1, W // 9 + 1, 3)).repeat(9, 0).repeat(9, 1)[:H, :W].astype(np.float32)
lamp = (rng.random((H, W)) < .010) & street & (ndimage.distance_transform_edt(~m) * C > 3)          # a lamp every 20 m or so
o = np.zeros((H, W, 3), np.float32)
for c in range(3):
    o[..., c] = ndimage.gaussian_filter(edge * tone[..., c] * (.10 + 1.0 * busy) + edge * hue[..., c] * busy * .5, 2.2) * 1.9 + ndimage.gaussian_filter(lamp * [1., .86, .66][c], 2.6) * 11 * (.7 + .8 * busy) + busy ** 2 * [.30, .30, .34][c]
v = np.clip(o / 2.0, 0, 1) ** (1 / 2.2); Image.fromarray((v * 255).astype(np.uint8)).save(B + 'glow.jpg', quality=92); json.dump(dict(rect=R, gain=2.0, busy=BUSY), open(B + 'glow.json', 'w')); print('glow', W, H, 'mean', o.mean((0, 1)).round(3), 'lamps', int(lamp.sum()))
