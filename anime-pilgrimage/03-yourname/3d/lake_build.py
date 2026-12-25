"""Koumi only: the water of Lake Matsubara and the small lakes beside it, and forest on the slopes around the camera.
  cd ../../3d; FILM=../03-yourname/3d/koumi python3 ../03-yourname/3d/lake_build.py  -> build/lake.json, lake_shore.png; lowers the terrain under the water"""
import sys, os, json
sys.path.insert(0, os.getcwd())
import numpy as np, mapbox_earcut
from PIL import Image
from scipy import ndimage
from shapely.geometry import box
from shapely.ops import unary_union
import geo, config, build_scene as bs, survey_build as sv
OUT = bs.OUT; sc = json.load(open(f'{OUT}/scene.json')); P = {p['name']: p for p in config.PATCHES}
b = (138.446, 36.042, 138.469, 36.061); xs, ys = bs.tiles_for(geo.px_bounds(b, 16)); geo.prefetch('bvmap', 16, xs, ys)
u = unary_union([g.buffer(.4) for x in xs for y in ys for k in ('lake', 'waterarea') for g, _ in bs.mvt_features(16, x, y, k) if 'Polygon' in g.geom_type]); dem = bs.Dem(P['near']['bbox'], P['near']['dem'])
L = []
for g in getattr(u, 'geoms', [u]):
    if g.area < 4000 or g.length ** 2 / g.area > 60: continue            # rivers are long and thin
    e = np.asarray(g.exterior.coords); c = g.representative_point(); inner = g.buffer(-8); m = np.asarray((inner if inner.geom_type == 'Polygon' and not inner.is_empty else g).exterior.coords); lv = float(np.median(dem.sample(m[:, 0], m[:, 1])))
    L.append((g.simplify(.6), lv)); print('water', round(g.area), 'm2 at', round(c.x), round(c.y), 'level', round(lv, 1), 'bounds', [round(v) for v in g.bounds])
x0, z0 = [int(min(g.bounds[i] for g, _ in L)) - 40 for i in (0, 1)]; x1, z1 = [int(max(g.bounds[i] for g, _ in L)) + 40 for i in (2, 3)]; s = 1.5; W, H = int((x1 - x0) / s), int((z1 - z0) / s); m = np.zeros((H, W), bool); lev = np.zeros((H, W), np.float32); pos, idx = [], []
for g, lv in L:
    r = np.asarray(g.exterior.coords); i, j = sv.fillpoly((r[:, 1] - z0) / s, (r[:, 0] - x0) / s, (H, W)); m[i, j] = True; lev[i, j] = lv
    for h in g.interiors: r = np.asarray(h.coords); i, j = sv.fillpoly((r[:, 1] - z0) / s, (r[:, 0] - x0) / s, (H, W)); m[i, j] = False
    rings = [np.asarray(q.coords)[:-1] for q in (g.exterior, *g.interiors)]; f = np.vstack(rings); t = mapbox_earcut.triangulate_float64(f, np.cumsum([len(q) for q in rings]).astype(np.uint32)); idx += [int(k) + len(pos) for k in t]; pos += [[round(float(a), 2), round(lv, 2), round(float(c), 2)] for a, c in f]
d = ndimage.distance_transform_edt(m) * s; Image.fromarray(np.clip(d / 120 * 255, 0, 255).astype(np.uint8)).save(f'{OUT}/lake_shore.png')
json.dump(dict(rect=[x0, z0, x0 + W * s, z0 + H * s], max=120, pos=pos, idx=idx), open(f'{OUT}/lake.json', 'w'))
near = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True); lev = lev[tuple(near)]; out = ndimage.distance_transform_edt(~m) * s
for nm in ('near', 'mid'):
    p = sc['patches'][nm]; r = p['rect']; h = np.fromfile(f"{OUT}/{p['heights']}", np.float32).reshape(p['gh'], p['gw']); X, Z = np.meshgrid(np.linspace(r[0], r[2], p['gw']), np.linspace(r[1], r[3], p['gh'])); i, j = ((Z - z0) / s).astype(int), ((X - x0) / s).astype(int); k = (i >= 0) & (j >= 0) & (i < H) & (j < W); i, j = np.clip(i, 0, H - 1), np.clip(j, 0, W - 1)
    w = k & (d[i, j] > 0); bank = k & ~w & (out[i, j] < 10); h = np.where(w, lev[i, j] - np.clip(d[i, j] / 4, .6, 5), np.where(bank, np.maximum(h, lev[i, j] + .25), h)); h.astype(np.float32).tofile(f"{OUT}/{p['heights']}"); print(nm, 'lowered', int(w.sum()))
