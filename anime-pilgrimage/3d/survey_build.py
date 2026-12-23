"""Turn the rasterised survey (survey.py) into scene data: terrain, shadow-free photo, buildings with fitted roofs, trees.

Usage: python3 survey_build.py [cross] [gym]
Output: build/sv_<area>_*.jpg / .f32 and build/survey_<area>.json
"""
import sys, os, json, math
import numpy as np
from PIL import Image
from scipy import ndimage
from shapely.geometry import Point, MultiPoint, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from skimage.draw import polygon as fillpoly
import geo, config, build_scene as bs
Image.MAX_IMAGE_PIXELS = None
OUT = bs.OUT
SUN_AZ, SUN_EL = getattr(config, 'PHOTO_SUN', (222.0, 21.0))                    # fitted to the shadows in the orthophoto (sun from the south-west)
RECT = getattr(config, 'SURVEY_RECT', None) or {'cross': (232, -742, 2208, 742), 'gym': (-4800, -9760, -3832, -8272)}      # inside the survey tiles, local metres
CELL = 0.5
TREE_MAX, LEAF_MIN, FLOOR = getattr(config, 'TREE_MAX', 28), getattr(config, 'LEAF_MIN', -4), getattr(config, 'WATER_LEVEL', {})
rad = np.radians


def cast_shadow(h, az, el, reach=70):
    s = np.zeros(h.shape, bool); H, W = h.shape
    ax, az_ = math.sin(rad(az)), -math.cos(rad(az)); t = math.tan(rad(el))
    for k in range(1, int(reach / CELL)):
        L = k * CELL; dx, dz = int(round(ax * L / CELL)), int(round(az_ * L / CELL))
        q = np.full(h.shape, -99., np.float32)
        q[max(0, -dz):H - max(0, dz), max(0, -dx):W - max(0, dx)] = h[max(0, dz):H - max(0, -dz), max(0, dx):W - max(0, -dx)]
        s |= q > h + L * t + 0.35
    return s


def footprints(rect, modelled=False):
    """GSI footprints (merged across tile seams) inside rect, as (ftCode, polygon)"""
    lat = lambda z: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (z / geo.K + geo.NY0)))))
    lon = lambda x: (x / geo.K + geo.NX0) * 360 - 180
    xs, ys = bs.tiles_for(geo.px_bounds((lon(rect[0]), lat(rect[3]), lon(rect[2]), lat(rect[1])), 16))
    geo.prefetch('bvmap', 16, xs, ys); by = {}
    for tx in xs:
        for ty in ys:
            for g, pr in bs.mvt_features(16, tx, ty, 'building'):
                if 'Polygon' in g.geom_type: by.setdefault(pr.get('ftCode', 3101), []).append(g)
    out = []; R = box(*rect); skip = [Point(*geo.to_local(m['lat'], m['lon'])) for m in config.MODELLED]
    for ft, gs in by.items():
        u = unary_union([g.buffer(0.15, join_style=2) for g in gs]).buffer(-0.15, join_style=2)
        for g in getattr(u, 'geoms', [u]):
            if g.geom_type == 'Polygon' and g.area > 8 and R.contains(g.representative_point()) and any(g.distance(q) < .5 for q in skip) == modelled:
                out.append((ft, g))
    return out


def fit_roof(P, H, g):
    """P: (n,2) local xz of roof cells, H: heights. Returns the best simple roof: type, axis (deg), eave, ridge, error."""
    med = np.median(H); keep = np.abs(H - med) < max(4.0, 3 * np.median(np.abs(H - med)) + 1.0); P, H = P[keep], H[keep]
    if len(H) < 12: return dict(type='flat', axis=0, eave=float(med), ridge=float(med), err=9.)
    mr = np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:4]; e0, e1 = mr[1] - mr[0], mr[2] - mr[1]
    L0, L1 = np.hypot(*e0), np.hypot(*e1); c = mr.mean(0); best = []
    def lsq(cols):
        G = np.column_stack(cols + [np.ones(len(H))]); w = np.ones(len(H))
        for _ in range(4):                       # robust: chimneys, edges and overhanging trees are outliers
            k, *_ = np.linalg.lstsq(G * w[:, None], H * w, rcond=None); r = H - G @ k; w = 1 / np.sqrt(1 + (r / 0.3) ** 2)
        return k, float(np.mean(np.minimum(np.abs(r), 1.5)))
    k, err = lsq([]); best.append((err * 0.97, 'flat', 0, k[0], k[0]))
    if g.area < 900:
        for (u, Lu, Lv) in ((e0 / L0, L0, L1), (e1 / L1, L1, L0)):      # ridge runs along u
            v = np.array([-u[1], u[0]]); dv = (P - c) @ v; du = (P - c) @ u
            k, err = lsq([np.abs(dv)]); s = -k[0]
            if 0.12 < s < 1.3: best.append((err + .015, 'gable', math.degrees(math.atan2(u[0], -u[1])) % 180, k[1] - s * Lv / 2, k[1]))
            k, err = lsq([dv]); s = abs(k[0])
            if 0.06 < s < 0.9: best.append((err + .03, 'shed', math.degrees(math.atan2(v[0] * np.sign(k[0]), -v[1] * np.sign(k[0]))) % 360, k[1] - s * Lv / 2, k[1] + s * Lv / 2))
            if Lu >= Lv:
                d = np.minimum(Lv / 2 - np.abs(dv), Lu / 2 - np.abs(du)); k, err = lsq([np.clip(d, 0, None)])
                if 0.12 < k[0] < 1.3: best.append((err, 'hip', math.degrees(math.atan2(u[0], -u[1])) % 180, k[1], k[1] + k[0] * Lv / 2))
    err, ty, ax, ev, rg = min(best)
    return dict(type=ty, axis=round(float(ax), 1), eave=round(float(ev), 2), ridge=round(float(rg), 2), err=round(float(err), 2))


def run(area):
    d = np.load(f'{geo.FILM}/cache/lidar/{area}.npz'); X0, Z0 = d['rect'][:2]; x0, z0, x1, z1 = RECT[area]
    sl = (slice(int((z0 - Z0) / CELL), int((z1 - Z0) / CELL)), slice(int((x0 - X0) / CELL), int((x1 - X0) / CELL)))
    dsm, dtm, veg = d['dsm'][sl], d['dtm'][sl], d['veg'][sl]; nh = dsm - dtm
    P4 = lambda a: slice(a.start * 2, a.stop * 2)
    ph = np.asarray(Image.open(f'{geo.FILM}/cache/lidar/{area}_ortho.jpg'))[P4(sl[0]), P4(sl[1])].astype(np.float32)
    H, W = dsm.shape; ix = lambda x: np.clip(((x - x0) / CELL).astype(int), 0, W - 1); iz = lambda z: np.clip(((z - z0) / CELL).astype(int), 0, H - 1)
    sea = dtm < FLOOR.get(area, 0) + 0.6
    # ---- take the photographed shadows out, so that the renderer can cast its own from the same sun
    sh = cast_shadow(ndimage.median_filter(dsm, 3), SUN_AZ, SUN_EL) & ~sea
    if area in getattr(config, 'NATIONAL_PHOTO', []):                    # where the survey photo is spoilt (steam), use the national one
        import rest_build_util as ru; ph = ru.photo_rect(x0, z0, x1, z1, W * 2, H * 2).astype(np.float32)
    lin = (ph / 255.) ** 2.2
    if hasattr(config, 'DEHAZE'):                                        # blue air light between the aeroplane and the ground
        q = np.percentile(lin[::7, ::7].reshape(-1, 3), 0.4, 0) * config.DEHAZE; lin = np.maximum(lin - q, 0.0015) / (1 - q)
    lum = lin.mean(2); lo = lum.reshape(H, 2, W, 2).mean((1, 3))
    m = ndimage.binary_erosion(sh, iterations=2); flat = (nh < 0.4) & ~sea
    ring = ndimage.binary_dilation(sh, iterations=8) & ~ndimage.binary_dilation(sh, iterations=2)
    gain = [float(np.clip(np.median(lin[..., c].reshape(H, 2, W, 2).mean((1, 3))[ring & flat]) / np.median(lin[..., c].reshape(H, 2, W, 2).mean((1, 3))[m & flat]), 1, 4)) for c in range(3)]
    # only pixels that really are dark are lifted (the survey and the photo were not taken at the same moment)
    w = ndimage.gaussian_filter(sh.astype(np.float32), 0.8); W2 = np.asarray(Image.fromarray(w).resize((W * 2, H * 2), Image.BILINEAR))
    mean = ndimage.gaussian_filter(lum, 60); dark = np.clip(1.25 - ndimage.gaussian_filter(lum, 1.2) / (mean * 0.75), 0, 1); W2 = W2 * np.clip(dark * 1.8, 0, 1)
    for c in range(3): lin[..., c] *= 1 + (gain[c] - 1) * 0.9 * W2
    if hasattr(config, 'DEHAZE'):                                        # what still is blue and dark is sky light in a shadow: give it the colour cast of the sunlit ground
        l3 = ndimage.gaussian_filter(lin, (1.5, 1.5, 0)); lm = l3.mean(2); lit = lm > np.percentile(lm[::5, ::5], 60); tone = lin[lit].mean(0) / lin[lit].mean()
        k = np.clip((l3[..., 2] / np.maximum(l3[..., 0], 1e-4) - 1.02) * 5.0, 0, 1) * np.clip(2.7 - lm / np.percentile(lm[::5, ::5], 60), 0, 1); k = k[..., None] * 0.92
        g = lin.mean(2, keepdims=True); lin = lin * (1 - k) + (g * 1.15 + 0.012) * tone * k
    if hasattr(config, 'MATCH'):                                         # large-scale tone follows the national photo around the tile, fully at the border
        import rest_build_util as ru; q = 16; Wq, Hq = W * 2 // q, H * 2 // q; N = (ru.scene_rect(x0, z0, x1, z1, Wq, Hq).astype(np.float32) / 255) ** 2.2
        Lq = np.asarray([np.asarray(Image.fromarray(lin[..., c].astype(np.float32)).resize((Wq, Hq), Image.BOX)) for c in range(3)]).transpose(1, 2, 0); s_ = (config.MATCH / (CELL / 2 * q),) * 2 + (0,)
        r = np.clip((ndimage.gaussian_filter(N, s_) + .004) / (ndimage.gaussian_filter(np.clip(Lq, 0, 1), s_) + .004), .3, 3.2)
        yy, xx_ = np.mgrid[0:Hq, 0:Wq]; e = np.minimum(np.minimum(yy, Hq - 1 - yy), np.minimum(xx_, Wq - 1 - xx_)) * (CELL / 2 * q); r = r ** (1 - .5 * np.clip(e / 160, 0, 1))[..., None]
        for c in range(3): lin[..., c] *= np.asarray(Image.fromarray(r[..., c].astype(np.float32)).resize((W * 2, H * 2), Image.BILINEAR))
    alb = np.clip(lin, 0, 1) ** (1 / 2.2) * 255
    print(f'[{area}] shadow {sh.mean():.0%} of cells, lift {[round(g, 2) for g in gain]}', flush=True)
    # ---- buildings
    B = []; mask = np.zeros((H, W), bool); miss = 0
    for _, g in footprints(RECT[area], modelled=True):                      # buildings with a hand-made model: nothing else may stand there
        r = np.asarray(g.buffer(2.5).exterior.coords); zz, xx = fillpoly((r[:, 1] - z0) / CELL, (r[:, 0] - x0) / CELL, (H, W)); mask[zz, xx] = True
    for ft, g in footprints(RECT[area]):
        g = orient(g.simplify(0.3), 1.0)
        if g.geom_type != 'Polygon': continue
        r = np.asarray(g.exterior.coords)[:-1]; zz, xx = fillpoly((r[:, 1] - z0) / CELL, (r[:, 0] - x0) / CELL, (H, W)); mask[zz, xx] = True
        gi = g.buffer(-0.7); core = None
        if not gi.is_empty:
            q = np.concatenate([np.stack(fillpoly((np.asarray(p.exterior.coords)[:, 1] - z0) / CELL, (np.asarray(p.exterior.coords)[:, 0] - x0) / CELL, (H, W))) for p in getattr(gi, 'geoms', [gi])], 1); core = q
        if core is None or core.shape[1] < 6: core = np.stack([zz, xx])
        if core.shape[1] < 4: continue
        hh = dsm[core[0], core[1]]; gnd = float(np.percentile(dtm[iz(r[:, 1]), ix(r[:, 0])], 10)); up = hh - dtm[core[0], core[1]]
        if np.median(up) < 1.8: miss += 1; continue                       # demolished before the survey, or a mapping error
        k = up > 1.2; f = fit_roof(np.column_stack([x0 + (core[1][k] + .5) * CELL, z0 + (core[0][k] + .5) * CELL]), hh[k], g)
        if f['ridge'] - gnd > 9 and float(np.median(veg[core[0], core[1]])) > 0.10:    # roof hidden under tree crowns: take the lowest returns
            e = gnd + float(np.clip(np.percentile(up, 8), 3.5, 7.5)); f.update(type='hip' if g.area < 300 else 'flat', eave=round(e, 2), ridge=round(e + 1.6, 2), err=9.)
        col = np.median(alb.reshape(H, 2, W, 2, 3)[core[0], :, core[1]].reshape(-1, 3), 0)
        B.append(dict(ring=[[round(float(a), 2), round(float(b), 2)] for a, b in r], ground=round(gnd, 2), ft=int(ft), area=round(g.area, 1), roof=[int(v) for v in col], **f))
    from collections import Counter
    print(f'  buildings {len(B)} (dropped {miss}), roofs {dict(Counter(b["type"] for b in B))}, median fit error {np.median([b["err"] for b in B]):.2f} m, median height {np.median([b["ridge"] - b["ground"] for b in B]):.1f} m', flush=True)
    # buildings the map does not have (newer than the map): smooth raised blocks in the point cloud
    lab, n = ndimage.label(ndimage.binary_opening((nh > 2.3) & (nh < 25) & ~ndimage.binary_dilation(mask, iterations=1) & (veg < 0.12) & (ndimage.generic_gradient_magnitude(ndimage.median_filter(nh, 3), ndimage.sobel) / 4 < 0.55) & ~sea, iterations=3))
    extra = 0
    for k, o in enumerate(ndimage.find_objects(lab), 1):
        q = np.argwhere(lab[o] == k); ar = len(q) * CELL * CELL
        if not 20 < ar < 2500: continue
        q = q + [o[0].start, o[1].start]; cells = MultiPoint([(x0 + (b + .5) * CELL, z0 + (a + .5) * CELL) for a, b in q[::max(1, len(q) // 400)]])
        g = cells.minimum_rotated_rectangle.buffer(0.7, join_style=2)
        if g.geom_type != 'Polygon' or ar / g.area < 0.55: continue
        P = np.column_stack([x0 + (q[:, 1] + .5) * CELL, z0 + (q[:, 0] + .5) * CELL]); hh = dsm[q[:, 0], q[:, 1]]; f = fit_roof(P, hh, g)
        if f['err'] > 0.45: continue                                       # hedges and tree tops are never this regular
        g = orient(g, 1.0); r = np.asarray(g.exterior.coords)[:-1]; zz, xx = fillpoly((r[:, 1] - z0) / CELL, (r[:, 0] - x0) / CELL, (H, W)); mask[zz, xx] = True
        col = np.median(alb.reshape(H, 2, W, 2, 3)[q[:, 0], :, q[:, 1]].reshape(-1, 3), 0)
        B.append(dict(ring=[[round(float(a), 2), round(float(b), 2)] for a, b in r], ground=round(float(np.percentile(dtm[zz, xx], 10)), 2), ft=0, area=round(g.area, 1), roof=[int(v) for v in col], **f)); extra += 1
    print(f'  added {extra} buildings found only in the point cloud', flush=True)
    # ---- trees: one per canopy top
    rgb = alb.reshape(H, 2, W, 2, 3).mean((1, 3)); bm = ndimage.binary_dilation(mask, iterations=2)
    exg = rgb[..., 1] - 0.5 * (rgb[..., 0] + rgb[..., 2]); rough = ndimage.generic_gradient_magnitude(ndimage.gaussian_filter(nh, .8), ndimage.sobel) / 4
    can = (nh > 1.3) & (nh < TREE_MAX) & ~bm & ~sea & ((veg > 0.10) | (rough > .5)) & (exg > LEAF_MIN)
    can = ndimage.binary_opening(can, iterations=1)
    lab, n = ndimage.label(can, structure=np.ones((3, 3))); idx = np.arange(1, n + 1)          # drop parked cars, poles and signs
    size, top = ndimage.sum(can, lab, idx) * CELL ** 2, ndimage.maximum(nh, lab, idx); bad = (size < 11) & (top < 3.2) | (size < 5)
    can &= ~np.concatenate([[True], bad])[lab]
    ch = ndimage.gaussian_filter(np.where(can, nh, 0), 1.6)
    room = ndimage.distance_transform_edt(can) * CELL
    T = []; taken = np.zeros((H, W), bool)
    pk = (ch == ndimage.maximum_filter(ch, size=5)) & can & (ch > 1.2); pi = np.argwhere(pk); pi = pi[np.argsort(-ch[pk])]
    for a, b in pi:
        if taken[a, b]: continue
        h = float(nh[max(a - 1, 0):a + 2, max(b - 1, 0):b + 2].max()); r = float(np.clip(0.9 + h * 0.31, 1.0, 5.2)); r = min(r, float(room[max(a - 2, 0):a + 3, max(b - 2, 0):b + 3].max()) * 1.25 + 0.45)
        if h > 6 and h > 4.1 * r: continue                                    # tall and thin: utility poles and their wires
        k = max(1, int(r * 0.62 / CELL))
        A0, B0 = max(0, a - k), max(0, b - k); taken[A0:a + k + 1, B0:b + k + 1] = True
        c = np.median(rgb[max(a - 2, 0):a + 3, max(b - 2, 0):b + 3].reshape(-1, 3), 0)
        T.append([round(x0 + (b + .5) * CELL, 1), round(z0 + (a + .5) * CELL, 1), round(float(dtm[a, b]), 2), round(h, 1), round(r, 1), *[int(v) for v in c]])
    print(f'  trees {len(T)}, median height {np.median([t[3] for t in T]):.1f} m, canopy {can.mean():.0%}', flush=True)
    # ---- terrain (1 m grid, building interiors come from the ground filter) and photo chunks
    g1 = ndimage.gaussian_filter(dtm, 0.7)[::2, ::2].astype(np.float32); g1[g1 < 0.05] = np.minimum(g1[g1 < 0.05], -0.3); g1.tofile(f'{OUT}/sv_{area}.f32')
    chunks = []; nx, nz = math.ceil(W * 2 / 4096), math.ceil(H * 2 / 4096); im = Image.fromarray(alb.astype(np.uint8))
    for j in range(nz):
        for i in range(nx):
            a, b, c, e = W * 2 * i // nx, H * 2 * j // nz, W * 2 * (i + 1) // nx, H * 2 * (j + 1) // nz; fn = f'sv_{area}_{j}_{i}.jpg'
            im.crop((a, b, c, e)).save(f'{OUT}/{fn}', quality=93, subsampling=0); chunks.append(dict(tex=fn, rect=[x0 + a * .25, z0 + b * .25, x0 + c * .25, z0 + e * .25]))
    json.dump(dict(area=area, rect=[x0, z0, x1, z1], gw=g1.shape[1], gh=g1.shape[0], heights=f'sv_{area}.f32', chunks=chunks, sun=[SUN_AZ, SUN_EL], buildings=B, trees=T), open(f'{OUT}/survey_{area}.json', 'w'))
    # inspection sheet
    X, Z = config.CHECK[area] if hasattr(config, 'CHECK') else (1098, 360) if area == 'cross' else geo.to_local(35.38919, 139.44427); a, b = int((Z - 100 - z0) * 4), int((X - 100 - x0) * 4)
    v = Image.fromarray(np.hstack([ph[a:a + 800, b:b + 800], alb[a:a + 800, b:b + 800]]).astype(np.uint8)); from PIL import ImageDraw; dr = ImageDraw.Draw(v)
    for q in B:
        p = [((x - x0) * 4 - b + 800, (zz - z0) * 4 - a) for x, zz in q['ring']]
        if all(800 < u < 1600 and 0 < w_ < 800 for u, w_ in p): dr.polygon(p, outline=(255, 60, 60)); dr.text((np.mean([u for u, _ in p]) - 14, np.mean([w_ for _, w_ in p]) - 6), f"{q['type'][:3]} {q['ridge'] - q['ground']:.0f}", fill=(255, 255, 0))
    for t in T:
        u, w_ = (t[0] - x0) * 4 - b + 800, (t[1] - z0) * 4 - a
        if u > 800: dr.ellipse((u - t[4] * 4, w_ - t[4] * 4, u + t[4] * 4, w_ + t[4] * 4), outline=(90, 255, 90))
    v.save(f'{geo.FILM}/cache/lidar/{area}_check.jpg', quality=90)


if __name__ == "__main__":
    for a in sys.argv[1:] or RECT: run(a)
