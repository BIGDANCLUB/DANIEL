"""Downtown buildings from the survey: every footprint is cut into the levels its roof really has, and each level becomes a block of its own.
  FILM=<shibuya folder> python3 city_build.py <area> ...   (run after tokyo_survey.py and survey_build.py)
  -> build/blocks_<area>.json : [{ring, ground, top, roof:[r,g,b], seed, tower}]   heights and roof colours measured; facades are drawn by web/city.js"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../3d')
import numpy as np
from PIL import Image
from scipy import ndimage
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from skimage import measure
import geo, config, survey_build as sv
Image.MAX_IMAGE_PIXELS = None
C = .5; OUT = geo.FILM + '/build/'


def levels(h, m, gap=2.6, least=60):
    """label map of flat levels inside the mask: cells joined while the step between neighbours is small"""
    lab = np.zeros(h.shape, np.int32); s = ndimage.median_filter(h, 5); v = np.sort(s[m]); cut = [v[0] - 1]
    if len(v) < 8: lab[m] = 1; return lab, 1
    hist, e = np.histogram(v, bins=np.arange(v[0] - .5, v[-1] + 1.5, 1.0)); k = ndimage.gaussian_filter1d(hist.astype(float), 1.0)
    pk = [i for i in range(len(k)) if k[i] >= max(k[max(0, i - 2):i + 3]) and k[i] * 1.0 > least * .12]; mids = []
    for i in pk:                                                     # roof levels: peaks of the height histogram, at least `gap` apart
        z = e[i] + .5
        if mids and z - mids[-1][0] < gap: mids[-1] = max(mids[-1], (z, k[i]), key=lambda q: q[1]); continue
        mids.append((z, k[i]))
    if not mids: mids = [(float(np.median(v)), 1)]
    z = np.array([q[0] for q in mids]); near = np.abs(s[..., None] - z).argmin(-1); n = 0
    for i in range(len(z)):
        l, c = ndimage.label(m & (near == i)); l[l > 0] += n; lab += l; n += c
    while True:                                                      # small scraps join the neighbour they touch most
        size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0; bad = [i for i in np.argsort(size) if 0 < size[i] < least]
        if not bad or (size > 0).sum() < 2: break
        i = bad[0]; o = ndimage.binary_dilation(lab == i) & (lab != i) & (lab > 0); c = np.bincount(lab[o]) if o.any() else []
        if len(c): lab[lab == i] = int(np.argmax(c))
        else: lab[lab == i] = 0
    return lab, n


def outline(mask, x0, z0, tol):
    """clean polygon around a cell mask"""
    p = np.pad(mask, 2); q = []
    for c in measure.find_contours(ndimage.gaussian_filter(p.astype(np.float32), .7), .5):
        if len(c) > 8: q.append(Polygon([(x0 + (b - 1.5) * C, z0 + (a - 1.5) * C) for a, b in c]).buffer(0))
    if not q: return None
    g = max(q, key=lambda i: i.area); g = max(getattr(g, 'geoms', [g]), key=lambda i: i.area).simplify(tol)
    return g if g.geom_type == 'Polygon' and g.area > 12 else None


for area in sys.argv[1:]:
    R = config.SURVEY_RECT[area]; d = np.load(f'{geo.FILM}/cache/lidar/{area}.npz'); dsm, dtm, veg = d['dsm'], d['dtm'], d['veg']; H, W = dsm.shape; X0, Z0 = R[:2]
    im = np.asarray(Image.open(f'{geo.FILM}/cache/lidar/{area}_ortho.jpg').resize((W, H), Image.BOX)).astype(np.float32); nh = dsm - dtm; out = []; used = np.zeros((H, W), bool)
    def add(mask, g, tol, kind):
        i, j = np.argwhere(mask).min(0); a, b = np.argwhere(mask).max(0) + 1; s = (slice(i, a), slice(j, b)); m = mask[s]; lab, n = levels(dsm[s], m)
        for k in np.unique(lab[lab > 0]):
            c = lab == k; whole = c.sum() > .93 * m.sum() and g is not None; p = g.simplify(.3) if whole else outline(ndimage.binary_closing(c, iterations=1), X0 + j * C, Z0 + i * C, tol)
            if p is None: continue
            if g is not None and not whole: p = p.intersection(g.buffer(.3)); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area)
            if p.is_empty or p.geom_type != 'Polygon' or p.area < 12: continue
            top = float(np.median(dsm[s][c])); gnd = float(np.percentile(dtm[s][c], 8))
            if top - gnd < 2.2: continue
            r = np.asarray(orient(Polygon(p.exterior), 1.0).exterior.coords)[:-1]
            out.append(dict(ring=[[round(float(u), 2), round(float(v), 2)] for u, v in r], ground=round(gnd, 2), top=round(top, 2), roof=[int(v) for v in np.median(im[s][c], 0)], seed=int(abs(p.centroid.x * 13.7 + p.centroid.y * 91.3)) % 100000, area=round(p.area, 1), kind=kind))
    for ft, g in sv.footprints((X0, Z0, X0 + W * C, Z0 + H * C)):
        r = np.asarray(g.exterior.coords); a, b = sv.fillpoly((r[:, 1] - Z0) / C, (r[:, 0] - X0) / C, (H, W)); m = np.zeros((H, W), bool); m[a, b] = True; m &= nh > 2.0
        if m.sum() < 40 or np.median(veg[m]) > .35 and np.median(nh[m]) < 12: continue
        used |= m; add(m, g, 1.0, 'block')
    base = len(out); lab, n = ndimage.label(ndimage.binary_opening((nh > 2.6) & ~ndimage.binary_dilation(used, iterations=2) & (veg < .14), iterations=4))      # newer than the map
    for k, o in enumerate(ndimage.find_objects(lab), 1):
        m = np.zeros((H, W), bool); m[o] = lab[o] == k
        if m.sum() * C * C < 90: continue
        im3 = im[m].mean(0); green = im3[1] - (im3[0] + im3[2]) / 2
        if green > 5: continue
        add(m, None, 1.4, 'new')
    json.dump(out, open(OUT + f'blocks_{area}.json', 'w')); t = np.array([b['top'] - b['ground'] for b in out]); print(area, 'blocks', len(out), 'of them not on the map', len(out) - base, 'heights 50/95/100 %', np.percentile(t, [50, 95, 100]).round(1), 'corners', sum(len(b['ring']) for b in out), flush=True)
