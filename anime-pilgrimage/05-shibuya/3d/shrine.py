"""Meiji Shrine in the survey tile 'mori': crowns that were taken for towers go, the halls stay low, and the forest around them gets its trees back.
  python3 shrine.py   (after city_build.py and rest_blocks.py; safe to run twice)   -> build/blocks_mori.json, build/survey_mori.json"""
import json, os
import numpy as np
from PIL import Image
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree
B = os.path.dirname(os.path.abspath(__file__)) + '/shibuya/build/'; p = B + 'blocks_mori.json'; L = json.load(open(p)); n0 = len(L)
L = [b for b in L if not (b['area'] < 420 and b['top'] - b['ground'] > 11.6)]
for b in L: b['top'] = min(b['top'], b['ground'] + 11); b['kind'] = 'shrine'
json.dump(L, open(p, 'w'))
s = json.load(open(B + 'survey_mori.json')); x0, z0, x1, z1 = s['rect']; H = np.fromfile(B + s['heights'], np.float32).reshape(s['gh'], s['gw']); im = np.asarray(Image.open(B + s['chunks'][0]['tex']).convert('RGB')).astype(float); ih, iw = im.shape[:2]
P = [Polygon(b['ring']).buffer(5) for b in L]; T = STRtree(P); rng = np.random.default_rng(11); hall = Polygon([(-150, -1815), (30, -1815), (30, -1872), (-150, -1872)]).buffer(14); out = []
lum = im.mean(2); bright = np.percentile(lum, 88)
for z in np.arange(z0 + 3, z1 - 2, 6.4):
    for x in np.arange(x0 + 3, x1 - 2, 6.4):
        a, c = x + rng.uniform(-2.4, 2.4), z + rng.uniform(-2.4, 2.4); q = Point(a, c)
        if hall.contains(q) or any(P[i].contains(q) for i in T.query(q)): continue
        i, j = int((c - z0) / (z1 - z0) * (ih - 1)), int((a - x0) / (x1 - x0) * (iw - 1)); i, j = min(max(i, 0), ih - 1), min(max(j, 0), iw - 1)
        if im[max(i - 6, 0):i + 7, max(j - 6, 0):j + 7].mean() > bright: continue                       # paths and gravel stay open
        y = float(H[min(int(c - z0), s['gh'] - 1), min(int(a - x0), s['gw'] - 1)]); h = rng.uniform(13, 22); g = rng.uniform(.85, 1.15)
        out.append([round(a, 1), round(c, 1), round(y, 2), round(h, 1), round(h * rng.uniform(.24, .32), 1), *[int(v * g) for v in ((66, 78, 58) if rng.random() < .8 else (92, 80, 54))]])
s['trees'] = out; json.dump(s, open(B + 'survey_mori.json', 'w')); print('blocks', n0, '->', len(L), 'trees', len(out))
