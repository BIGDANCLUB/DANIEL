"""Rasterise Tokyo's 2024 airborne survey (LAS with ground class and colour, CC BY) into local metres, one group of neighbouring tiles at a time.
  FILM=<shibuya folder> python3 tokyo_survey.py <folder with the LAS tiles> <group>   groups are in config.GROUPS
  -> cache/lidar/<area>.npz (0.5 m) and <area>_ortho.jpg (0.25 m)"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../3d')
import numpy as np, laspy
from PIL import Image
from pyproj import Transformer
from scipy import ndimage
import geo, config
GROUP = config.GROUPS[sys.argv[2]]
CELL, PX = 0.5, 0.25
T = Transformer.from_crs('EPSG:6677', 'EPSG:6668', always_xy=True)
P = [laspy.read(f) for f in [f'{sys.argv[1]}/{m}/{m}.las' for m in GROUP['tiles']]]
lo = np.min([p.header.mins for p in P], 0); hi = np.max([p.header.maxs for p in P], 0)
g = np.array([(a, b) for a in np.linspace(lo[0], hi[0], 9) for b in np.linspace(lo[1], hi[1], 9)])
lon, lat = T.transform(g[:, 0], g[:, 1]); q = np.array([geo.to_local(a, b) for a, b in zip(lat, lon)]); G = np.column_stack([g, np.ones(len(g))])
A = np.linalg.lstsq(G, q, rcond=None)[0].T; print('fit error', np.abs(G @ A.T - q).max().round(3))
x0, z0 = np.floor(q.min(0)); x1, z1 = np.ceil(q.max(0)); W, H = int((x1 - x0) / CELL), int((z1 - z0) / CELL); w2, h2 = W * 2, H * 2; print('local', x0, z0, x1, z1)
dsm = np.full(W * H, -np.inf, np.float32); gs, gn = np.zeros(W * H), np.zeros(W * H); nall, nm = np.zeros(W * H), np.zeros(W * H); col = np.zeros((w2 * h2, 3), np.float32); cn = np.zeros(w2 * h2, np.float32)
for p in P:
    e, n, h = np.asarray(p.x), np.asarray(p.y), np.asarray(p.z, np.float32); X = A[0, 0] * e + A[0, 1] * n + A[0, 2]; Z = A[1, 0] * e + A[1, 1] * n + A[1, 2]
    i = np.clip(((Z - z0) / CELL).astype(np.int64), 0, H - 1) * W + np.clip(((X - x0) / CELL).astype(np.int64), 0, W - 1); c = np.asarray(p.classification); nr, rn = np.asarray(p.number_of_returns), np.asarray(p.return_number)
    ok = c != 3; np.maximum.at(dsm, i[ok], h[ok]); k = c == 2; gs += np.bincount(i[k], h[k], W * H); gn += np.bincount(i[k], minlength=W * H)
    nall += np.bincount(i, minlength=W * H); nm += np.bincount(i[(nr > 1) & (rn < nr)], minlength=W * H)
    j = np.clip(((Z - z0) / PX).astype(np.int64), 0, h2 - 1) * w2 + np.clip(((X - x0) / PX).astype(np.int64), 0, w2 - 1); f = (rn == 1) & ok
    for m, d in enumerate(('red', 'green', 'blue')): col[:, m] += np.bincount(j[f], np.asarray(p[d])[f] / 257., w2 * h2)
    cn += np.bincount(j[f], minlength=w2 * h2)
def fill(v, bad): return v[tuple(ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True))]
dsm = dsm.reshape(H, W); hole = ~np.isfinite(dsm); dsm = fill(dsm, hole); gm = gn.reshape(H, W) > 0; dtm = np.where(gm, gs.reshape(H, W) / np.maximum(gn.reshape(H, W), 1), 0).astype(np.float32)
w, v, out, done = gm.astype(np.float32), dtm * gm, np.zeros((H, W), np.float32), np.zeros((H, W), bool)
for s in (.5, 1.2, 3, 8, 20, 60):              # nearest scale with enough ground points
    ww = ndimage.gaussian_filter(w, s); u = ~done & (ww > .10); out[u] = (ndimage.gaussian_filter(v, s) / np.maximum(ww, 1e-6))[u]; done |= u
veg = ndimage.uniform_filter((nm / np.maximum(nall, 1)).reshape(H, W).astype(np.float32), 3); cb = cn.reshape(h2, w2) == 0; im = (col / np.maximum(cn, 1)[:, None]).reshape(h2, w2, 3).astype(np.uint8); im = fill(im, cb)
print('no points', f'{hole.mean():.1%}', 'ground cells', f'{gm.mean():.1%}', 'colour gaps', f'{cb.mean():.1%}')
# elevated roads (the expressway beside Shinanomachi Station) stand as a surface of their own: raised, smooth, treeless, no building there
import survey_build as sv
mask = np.zeros((H, W), bool)
for _, g_ in sv.footprints((x0, z0, x1, z1)):
    r = np.asarray(g_.buffer(1.5).exterior.coords); a, b = sv.fillpoly((r[:, 1] - z0) / CELL, (r[:, 0] - x0) / CELL, (H, W)); mask[a, b] = True
md = ndimage.median_filter(dsm, 9); up = md - out; sl = ndimage.generic_gradient_magnitude(md, ndimage.sobel) / 4
deck = ndimage.binary_opening((up > 1.6) & (up < 16) & (ndimage.uniform_filter(veg, 5) < .16) & (sl < .45) & ~mask, iterations=3); lab, n = ndimage.label(deck); size = ndimage.sum(deck, lab, np.arange(n + 1)) * CELL ** 2
deck = ndimage.binary_dilation((size > 450)[lab] & deck, iterations=3) & ~mask; out2 = np.where(deck, np.minimum(ndimage.minimum_filter(ndimage.median_filter(dsm, 7), 3), dsm), out).astype(np.float32); print('deck', int(deck.sum() * .25), 'm2 in', int((size > 450).sum()), 'pieces')
Image.fromarray((deck * 255).astype(np.uint8)).save(geo.FILM + '/cache/lidar/deck_' + sys.argv[2] + '.png')
for k, (a0, b0, a1, b1) in ((k, config.SURVEY_RECT[k]) for k in GROUP['areas']):        # one file per rectangle, as survey_build expects them
    s_ = (slice(int((b0 - z0) / CELL), int((b1 - z0) / CELL)), slice(int((a0 - x0) / CELL), int((a1 - x0) / CELL))); O = geo.FILM + '/cache/lidar/' + k
    np.savez_compressed(O + '.npz', dsm=dsm[s_], dtm=out2[s_], veg=veg[s_], void=hole[s_], rect=[a0, b0, a1, b1]); Image.fromarray(im[2 * s_[0].start:2 * s_[0].stop, 2 * s_[1].start:2 * s_[1].stop]).save(O + '_ortho.jpg', quality=96, subsampling=0); print(k, 'empty', f'{hole[s_].mean():.2%}')
