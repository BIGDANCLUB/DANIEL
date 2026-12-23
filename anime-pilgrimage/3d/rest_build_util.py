"""Helpers shared by the per-film builders."""
import math
import numpy as np
from PIL import Image
import geo, build_scene as bs
lat = lambda z: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (z / geo.K + geo.NY0)))))
lon = lambda x: (x / geo.K + geo.NX0) * 360 - 180


def photo_rect(x0, z0, x1, z1, w, h, zoom=18):
    """National aerial photo resampled to exactly this local rectangle."""
    b = geo.px_bounds((lon(x0), lat(z1), lon(x1), lat(z0)), zoom); M = Image.fromarray(bs.photo_mosaic(b, zoom)); n = 256 * 2 ** zoom
    f = lambda x, z: ((x / geo.K + geo.NX0) * n - b[0], (z / geo.K + geo.NY0) * n - b[1])
    return np.asarray(M.resize((w, h), Image.BICUBIC, box=(*f(x0, z0), *f(x1, z1))))


def scene_rect(x0, z0, x1, z1, w, h):
    """The same rectangle cut from the finished map texture (after evening out), so that survey tiles can take its tone."""
    import json
    sc = json.load(open(f'{bs.OUT}/scene.json')); n = 'yuval' if x0 > 5000 else 'mid'; p = sc['patches'][n]; r = p['rect']; xs = sorted({c['rect'][0] for c in p['chunks']}); zs = sorted({c['rect'][1] for c in p['chunks']})
    big = np.vstack([np.hstack([np.asarray(Image.open(f"{bs.OUT}/{next(c['tex'] for c in p['chunks'] if c['rect'][0] == x and c['rect'][1] == z)}")) for x in xs]) for z in zs]); H, W = big.shape[:2]
    return np.asarray(Image.fromarray(big).resize((w, h), Image.BICUBIC, box=((x0 - r[0]) / (r[2] - r[0]) * W, (z0 - r[1]) / (r[3] - r[1]) * H, (x1 - r[0]) / (r[2] - r[0]) * W, (z1 - r[1]) / (r[3] - r[1]) * H)))
