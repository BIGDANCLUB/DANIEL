"""Hakone-only scene data: Lake Ashi, PLATEAU buildings outside the survey tiles, forest around the camera, ropeway.

Usage (from anime-pilgrimage/3d, FILM=../02-evangelion/3d): python3 ../02-evangelion/3d/hakone_build.py <PLATEAU bldg folder>
Output: build/lake.json + lake_shore.png, build/survey_rest.json; lowers the terrain grids under the lake.
"""
import sys, os, json, math, re, glob
sys.path.insert(0, os.getcwd())
import numpy as np
from PIL import Image
from scipy import ndimage
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import mapbox_earcut
import geo, config, build_scene as bs, survey_build as sv
from rest_build_util import lat, lon, photo_rect
OUT = bs.OUT; rng = np.random.default_rng(7); LEVEL = 724.0
PM, PY = (next(p for p in config.PATCHES if p["name"] == n) for n in ("mid", "yuval"))
sc = json.load(open(f'{OUT}/scene.json'))


def lake():
    box_ = (138.965, 35.180, 139.04, 35.245); xs, ys = bs.tiles_for(geo.px_bounds(box_, 14)); geo.prefetch('bvmap', 14, xs, ys)
    G = [g.buffer(.6) for tx in xs for ty in ys for k in ('lake', 'waterarea') for g, _ in bs.mvt_features(14, tx, ty, k) if 'Polygon' in g.geom_type]
    u = unary_union(G); o = max(getattr(u, 'geoms', [u]), key=lambda q: q.area).buffer(-18).buffer(17.4)    # opening: cuts the rivers off
    P = max(getattr(o, 'geoms', [o]), key=lambda q: q.area).simplify(1.5); print('lake', round(P.area / 1e6, 2), 'km2', [round(v) for v in P.bounds])
    x0, z0, x1, z1 = [int(v) for v in P.buffer(60).bounds]; s = 6; W, H = (x1 - x0) // s, (z1 - z0) // s; m = np.zeros((H, W), bool)
    def fill(r, v): a, b = sv.fillpoly((np.asarray(r.coords)[:, 1] - z0) / s, (np.asarray(r.coords)[:, 0] - x0) / s, (H, W)); m[a, b] = v
    fill(P.exterior, True); [fill(r, False) for r in P.interiors]
    d = ndimage.distance_transform_edt(m) * s; Image.fromarray(np.clip(d / 400 * 255, 0, 255).astype(np.uint8)).save(f'{OUT}/lake_shore.png')
    # water surface: a grid of squares cut by the shoreline, so that the curvature drop is followed
    pos, idx = [], []
    for gx in np.arange(x0, x1, 400):
        for gz in np.arange(z0, z1, 400):
            c = P.intersection(box(gx, gz, gx + 400, gz + 400))
            for q in getattr(c, 'geoms', [c]):
                if q.geom_type != 'Polygon' or q.area < 1: continue
                rings = [np.asarray(r.coords)[:-1] for r in (q.exterior, *q.interiors)]; f = np.vstack(rings); t = mapbox_earcut.triangulate_float64(f, np.cumsum([len(r) for r in rings]).astype(np.uint32))
                idx += [int(i) + len(pos) for i in t]; pos += [[round(float(a), 1), round(float(b), 1)] for a, b in f]
    json.dump(dict(level=LEVEL, rect=[x0, z0, x0 + W * s, z0 + H * s], max=400, pos=pos, idx=idx), open(f'{OUT}/lake.json', 'w'))
    # the ground under the water goes down, so that it never shows through
    for nm, r, gw, gh, f in [(k, p['rect'], p['gw'], p['gh'], p['heights']) for k, p in sc['patches'].items() if k != 'far'] + [(a, q['rect'], q['gw'], q['gh'], q['heights']) for a in ('togen',) for q in [json.load(open(f'{OUT}/survey_{a}.json'))]]:
        h = np.fromfile(f'{OUT}/{f}', np.float32).reshape(gh, gw); X, Z = np.meshgrid(np.linspace(r[0], r[2], gw), np.linspace(r[1], r[3], gh))
        i, j = ((Z - z0) / s).astype(int), ((X - x0) / s).astype(int); k = (i >= 0) & (j >= 0) & (i < H) & (j < W); dd = np.zeros(h.shape); dd[k] = d[i[k], j[k]]
        w = np.clip(dd / 12, 0, 1); h2 = np.where(dd > 0, np.minimum(h, LEVEL + .2) * (1 - w) + (LEVEL - 9) * w, np.where((h < LEVEL + .25) & k & (np.abs(h - LEVEL) < 3), LEVEL + .25, h)); h2.astype(np.float32).tofile(f'{OUT}/{f}'); print('  lowered', nm, int((dd > 0).sum()))
    return P


def plateau(root, L):
    """Footprints with measured heights (LOD0 + bldg:measuredHeight) -> the same record as survey_build writes."""
    keep = [box(*r) for r in sv.RECT.values()]; B = []; n = 0; deg = re.compile(r'<bldg:lod0(?:FootPrint|RoofEdge)>.*?<gml:posList>(.*?)</gml:posList>', re.S); hm = re.compile(r'measuredHeight[^>]*>([\d.]+)<')
    dem = {p['name']: (p, bs.Dem(p['bbox'], p['dem'])) for p in config.PATCHES if p['name'] in ('mid', 'yuval')}
    rough = {k: (d['rect'], np.asarray(Image.open(f'{OUT}/{d["chunks"][0]["tex"]}').convert('RGB')) if len(d['chunks']) == 1 else None) for k, d in sc['patches'].items() if k == 'yuval'}
    r = sc['patches']['mid']['rect']; b = geo.px_bounds(PM['bbox'], 16); M = bs.photo_mosaic(b, 16); rough['mid'] = (r, M)
    for f in sorted(glob.glob(root + '/*.gml')):
        for bl in open(f, encoding='utf8').read().split('<bldg:Building ')[1:]:
            m, h = deg.search(bl), hm.search(bl); n += 1
            if not m: continue
            q = np.array(m[1].split(), float).reshape(-1, 3); g = Polygon([geo.to_local(a, o) for a, o in q[:, :2]])
            if not g.is_valid: g = g.buffer(0)
            if g.geom_type != 'Polygon' or g.area < 10: continue
            g = orient(g.simplify(.3), 1.0); c = g.representative_point()
            if any(k.contains(c) for k in keep) or L.contains(c): continue
            k = 'mid' if rough['mid'][0][0] < c.x < rough['mid'][0][2] else 'yuval'; R, T = rough[k]
            if not (R[0] < c.x < R[2] and R[1] < c.y < R[3]): continue
            e = np.asarray(g.exterior.coords)[:-1]; gnd = float(np.percentile(dem[k][1].sample(e[:, 0], e[:, 1]), 15)); a, a2 = bs.hash01(c.x, c.y); hh = float(np.clip(float(h[1]) if h else 5.5, 2.6, 60))
            hh = min(hh, 8.2 if g.area < 160 else 11.0 if g.area < 420 else 60)      # measured heights of small houses often are the trees above them
            v, u = int((c.y - R[1]) / (R[3] - R[1]) * T.shape[0]), int((c.x - R[0]) / (R[2] - R[0]) * T.shape[1]); col = np.median(T[max(v - 1, 0):v + 2, max(u - 1, 0):u + 2].reshape(-1, 3), 0)
            mr = np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:3]; e0, e1 = mr[1] - mr[0], mr[2] - mr[1]; ax = e0 if np.hypot(*e0) >= np.hypot(*e1) else e1; w = min(np.hypot(*e0), np.hypot(*e1))
            flat = g.area > 420 or hh > 11 or a2 < .14; rise = 0 if flat else float(np.clip(w * .24, .7, min(3.4, hh * .45)))
            B.append(dict(ring=[[round(float(i), 2), round(float(j), 2)] for i, j in e], ground=round(gnd, 2), ft=3102 if hh > 9 else 3101, area=round(g.area, 1), roof=[int(v) for v in col], type='flat' if flat else 'hip' if a < .45 else 'gable',
                          axis=round(math.degrees(math.atan2(ax[0], -ax[1])) % 180, 1), eave=round(gnd + hh - rise, 2), ridge=round(gnd + hh, 2), err=9))
    print('PLATEAU buildings', n, 'used', len(B), 'median height', np.median([q['ridge'] - q['ground'] for q in B])); return B


def forest(B, L):
    """Trees where the camera comes close but the survey has no tile: crowns read from the national photo (heights are guesses)."""
    T = []; dem = bs.Dem(PM['bbox'], PM['dem']); dy = bs.Dem(PY['bbox'], PY['dem'])
    for nm, (x0, z0, x1, z1), st in config.FOREST:
        mpp = 1.0; W, H = int(x1 - x0), int(z1 - z0); M = photo_rect(x0, z0, x1, z1, W, H, 17).astype(np.float32); s = ndimage.uniform_filter(M, (3, 3, 1)); lum = s.mean(2); exg = s[..., 1] - .5 * (s[..., 0] + s[..., 2])
        rough = np.sqrt(np.maximum(ndimage.uniform_filter(lum ** 2, 7) - ndimage.uniform_filter(lum, 7) ** 2, 0)); can = (exg > 1) & (lum < 118) & (rough > 2.2) | (lum < 62) & (exg > -10); mask = np.zeros((H, W), bool)
        for q in B:
            r = np.array(q['ring']); c = r.mean(0)
            if x0 - 40 < c[0] < x1 + 40 and z0 - 40 < c[1] < z1 + 40: a, b = sv.fillpoly(r[:, 1] - z0, r[:, 0] - x0, (H, W)); mask[a, b] = True
        can = ndimage.binary_opening(can & ~ndimage.binary_dilation(mask, iterations=3), iterations=1); D = dy if x0 > 5000 else dem; n = 0
        gx, gz = np.meshgrid(np.arange(x0 + 2, x1 - 2, st), np.arange(z0 + 2, z1 - 2, st)); qx = gx.ravel() + rng.uniform(-.42, .42, gx.size) * st; qz = gz.ravel() + rng.uniform(-.42, .42, gx.size) * st
        i, j = np.clip((qz - z0).astype(int), 0, H - 1), np.clip((qx - x0).astype(int), 0, W - 1); ok = can[i, j]
        for r in sv.RECT.values(): ok &= ~((qx > r[0]) & (qx < r[2]) & (qz > r[1]) & (qz < r[3]))
        g = D.sample(qx, qz); slope = np.abs(D.sample(qx + 3, qz) - g) + np.abs(D.sample(qx, qz + 3) - g); top = nm == 'kintoki'
        for k in np.flatnonzero(ok & (g > LEVEL + 1 if nm == 'shore' else ok)):
            h = float(rng.uniform(2.2, 4.8) if top and g[k] > 1130 else rng.uniform(6, 14)); T.append([round(float(qx[k]), 1), round(float(qz[k]), 1), round(float(g[k]), 2), round(h, 1), round(min(1.3 + h * .32, st * .85), 1), *[int(v) for v in s[i[k], j[k]]]]); n += 1
        print('forest', nm, n, f'canopy {can.mean():.0%}')
    return T


L = lake()                                 # run again whenever survey_build has rewritten the togen grid
if len(sys.argv) < 2: sys.exit()
B = plateau(sys.argv[1], L); T = forest(B, L)
json.dump(dict(area='rest', buildings=B, trees=T), open(f'{OUT}/survey_rest.json', 'w'))
