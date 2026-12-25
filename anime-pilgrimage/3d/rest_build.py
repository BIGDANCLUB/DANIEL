"""Buildings and trees outside the surveyed rectangles: map footprints with estimated heights, canopy read from the national photo.

Usage: python3 rest_build.py      Output: build/survey_rest.json (same layout as survey_<area>.json, without terrain)
"""
import json, math
import numpy as np
from PIL import Image
from scipy import ndimage
from shapely.geometry import box
from shapely.geometry.polygon import orient
import geo, config, build_scene as bs, survey_build as sv
B, T = [], []
rng = np.random.default_rng(5)
for p in [q for q in config.PATCHES if q['name'] in config.BUILDING_AREAS]:
    b = geo.px_bounds(p['bbox'], 18); M = getattr(config, 'tone', lambda m: m)(bs.photo_mosaic(b, 18)); dem = bs.Dem(p['bbox'], p['dem']); mpp = geo.K / (256 * 2 ** 18)
    x0, z0 = geo.px_to_local(b[0], b[1], 18); x1, z1 = geo.px_to_local(b[2], b[3], 18)
    inside = [box(*r) for r in sv.RECT.values()]; H, W = M.shape[:2]; mask = np.zeros((H, W), bool)
    for ft, g in sv.footprints((x0, z0, x1, z1)):
        g = orient(g.simplify(0.35), 1.0)
        if g.geom_type != 'Polygon': continue
        r = np.asarray(g.exterior.coords)[:-1]; zz, xx = sv.fillpoly((r[:, 1] - z0) / mpp, (r[:, 0] - x0) / mpp, (H, W)); mask[zz, xx] = True
        c = g.representative_point()
        if any(q.contains(c) for q in inside) or len(zz) < 12: continue
        gnd = float(np.percentile(dem.sample(r[:, 0], r[:, 1]), 10)); h = bs.est_height(ft, g.area, c.x, c.y); a, a2 = bs.hash01(c.x, c.y)
        if gnd < -0.5: continue
        mr = np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:3]; e0, e1 = mr[1] - mr[0], mr[2] - mr[1]; u = e0 if np.hypot(*e0) >= np.hypot(*e1) else e1; w = min(np.hypot(*e0), np.hypot(*e1))
        flat = ft in (3102, 3103) or g.area > 320 or a2 < .16; rise = 0 if flat else float(np.clip(w * .5 * .48, .7, 3.2)); ev = gnd + max(h - rise * .5, 2.6)
        B.append(dict(ring=[[round(float(i), 2), round(float(j), 2)] for i, j in r], ground=round(gnd, 2), ft=int(ft), area=round(g.area, 1), roof=[int(v) for v in np.median(M[zz, xx], 0)],
                      type='flat' if flat else 'hip' if a < .52 else 'gable', axis=round(math.degrees(math.atan2(u[0], -u[1])) % 180, 1), eave=round(ev, 2), ridge=round(ev + rise, 2), err=9))
    # canopy: dark, greenish, rough patches in the photo
    s = ndimage.uniform_filter(M.astype(np.float32), (5, 5, 1)); lum = s.mean(2); exg = s[..., 1] - .5 * (s[..., 0] + s[..., 2])
    can = (exg > 2.5) & (lum < 112) & (lum > 18) & (s[..., 1] > s[..., 2] - 1) & ~ndimage.binary_dilation(mask, iterations=2); can = ndimage.binary_opening(can, iterations=2)
    # no trees on rivers and ponds
    lat = lambda z: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (z / geo.K + geo.NY0))))); xs, ys = bs.tiles_for(geo.px_bounds(p['bbox'], 16)); wet = np.zeros((H, W), bool)
    for tx in xs:
        for ty in ys:
            for g, _ in bs.mvt_features(16, tx, ty, 'waterarea'):
                for q in getattr(g, 'geoms', [g]):
                    if q.geom_type == 'Polygon': r = np.asarray(q.exterior.coords); a, c = sv.fillpoly((r[:, 1] - z0) / mpp, (r[:, 0] - x0) / mpp, (H, W)); wet[a, c] = True
    can &= ~ndimage.binary_dilation(wet, iterations=4); print('  water', f'{wet.mean():.1%}')
    st = 4.6; n = 0
    for z in np.arange(z0 + 3, z1 - 3, st):
        for x in np.arange(x0 + 3, x1 - 3, st):
            qx, qz = x + rng.uniform(-1.9, 1.9), z + rng.uniform(-1.9, 1.9); i, j = int((qz - z0) / mpp), int((qx - x0) / mpp)
            if not (0 <= i < H and 0 <= j < W) or not can[i, j] or any(q.minx <= qx <= q.maxx and q.miny <= qz <= q.maxy for q in [type('R', (), dict(zip(('minx', 'miny', 'maxx', 'maxy'), k))) for k in sv.RECT.values()]): continue
            g = float(dem.sample([qx], [qz])[0]); h = float(rng.uniform(4.5, 9.5))
            if g > .8: T.append([round(qx, 1), round(qz, 1), round(g, 2), round(h, 1), round(1.2 + h * .32, 1), *[int(v) for v in s[i, j]]]); n += 1
    print(p['name'], 'buildings so far', len(B), 'trees', n, f'canopy {can.mean():.0%}', flush=True)
json.dump(dict(area='rest', buildings=B, trees=T), open(f'{bs.OUT}/survey_rest.json', 'w'))
