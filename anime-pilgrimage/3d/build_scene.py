"""Build the 3D scene data (terrain patches, buildings, rail) from GSI tiles.

Usage: python3 build_scene.py [patch names...]   (default: everything)
Output: build/scene.json + binary/JPEG assets.
"""
import sys, os, json, math, hashlib
import numpy as np
from PIL import Image
import mapbox_vector_tile, mapbox_earcut
from shapely.geometry import shape, box, Point, Polygon, MultiPolygon, LineString, MultiLineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, linemerge
from shapely import affinity
import geo, config

OUT = os.path.join(geo.FILM, 'build')
os.makedirs(OUT, exist_ok=True)
SEA_H = -2.0
MAXTEX = 4096


def tiles_for(bounds):
    x0, y0, x1, y1 = bounds
    return range(x0 // 256, (x1 - 1) // 256 + 1), range(y0 // 256, (y1 - 1) // 256 + 1)


# ---------------------------------------------------------------- DEM
class Dem:
    """Height mosaic at zoom z over a bbox, built from the first valid source per pixel."""

    def __init__(self, bbox, sources, margin=0.002):
        lon0, lat0, lon1, lat1 = bbox
        bbox = (lon0 - margin, lat0 - margin, lon1 + margin, lat1 + margin)
        self.z = max(z for _, z in sources)
        b = geo.px_bounds(bbox, self.z)
        xs, ys = tiles_for(b)
        self.ox, self.oy = xs[0] * 256, ys[0] * 256
        H = np.full((len(ys) * 256, len(xs) * 256), np.nan, np.float32)
        for layer, z in sources:
            if not np.isnan(H).any():
                break
            f = 2 ** (self.z - z)
            txs = range(xs[0] // f, xs[-1] // f + 1)
            tys = range(ys[0] // f, ys[-1] // f + 1)
            geo.prefetch(layer, z, txs, tys)
            for tx in txs:
                for ty in tys:
                    t = geo.dem_tile(layer, z, tx, ty)
                    if t is None:
                        continue
                    if f > 1:   # bilinear upsample, NaN-aware
                        nanm = np.isnan(t)
                        tt = np.where(nanm, 0, t)
                        im = Image.fromarray(tt).resize((256 * f, 256 * f), Image.BILINEAR)
                        mk = Image.fromarray(nanm.astype(np.float32)).resize((256 * f, 256 * f), Image.BILINEAR)
                        t = np.asarray(im).copy()
                        t[np.asarray(mk) > 0.5] = np.nan
                    gx, gy = tx * 256 * f - self.ox, ty * 256 * f - self.oy
                    sx0, sy0 = max(0, -gx), max(0, -gy)
                    dx0, dy0 = max(0, gx), max(0, gy)
                    w = min(t.shape[1] - sx0, H.shape[1] - dx0)
                    h = min(t.shape[0] - sy0, H.shape[0] - dy0)
                    if w <= 0 or h <= 0:
                        continue
                    dst = H[dy0:dy0 + h, dx0:dx0 + w]
                    src = t[sy0:sy0 + h, sx0:sx0 + w]
                    m = np.isnan(dst) & ~np.isnan(src)
                    dst[m] = src[m]
        self.sea = np.isnan(H)
        H[self.sea] = SEA_H
        self.H = H

    def sample(self, x, z):
        """local metres (arrays) -> height (bilinear)"""
        n = 256 * 2 ** self.z
        px = (np.asarray(x) / geo.K + geo.NX0) * n - self.ox - 0.5
        py = (np.asarray(z) / geo.K + geo.NY0) * n - self.oy - 0.5
        px = np.clip(px, 0, self.H.shape[1] - 1.001)
        py = np.clip(py, 0, self.H.shape[0] - 1.001)
        ix, iy = np.floor(px).astype(int), np.floor(py).astype(int)
        fx, fy = px - ix, py - iy
        H = self.H
        return (H[iy, ix] * (1 - fx) * (1 - fy) + H[iy, ix + 1] * fx * (1 - fy)
                + H[iy + 1, ix] * (1 - fx) * fy + H[iy + 1, ix + 1] * fx * fy)


# ---------------------------------------------------------------- photo mosaic
def photo_mosaic(bounds, z):
    x0, y0, x1, y1 = bounds
    xs, ys = tiles_for(bounds)
    geo.prefetch('photo', z, xs, ys)
    W, Hh = x1 - x0, y1 - y0
    M = np.zeros((Hh, W, 3), np.uint8)
    have = np.zeros((Hh, W), bool)
    for tx in xs:
        for ty in ys:
            t = geo.photo_tile(z, tx, ty)
            if t is None:
                continue
            gx, gy = tx * 256 - x0, ty * 256 - y0
            sx0, sy0 = max(0, -gx), max(0, -gy)
            dx0, dy0 = max(0, gx), max(0, gy)
            w = min(256 - sx0, W - dx0); h = min(256 - sy0, Hh - dy0)
            if w <= 0 or h <= 0:
                continue
            M[dy0:dy0 + h, dx0:dx0 + w] = t[sy0:sy0 + h, sx0:sx0 + w]
            have[dy0:dy0 + h, dx0:dx0 + w] = True
    M[~have] = (38, 74, 96)     # no imagery (open sea)
    return M


def build_patch(p):
    name, z = p['name'], p['pz']
    b = geo.px_bounds(p['bbox'], z)
    x0, y0, x1, y1 = b
    lx0, lz0 = geo.px_to_local(x0, y0, z)
    lx1, lz1 = geo.px_to_local(x1, y1, z)
    print(f'[{name}] photo z{z} {x1 - x0}x{y1 - y0}px  local {lx1 - lx0:.0f}x{lz1 - lz0:.0f}m', flush=True)
    M = photo_mosaic(b, z)
    if hasattr(config, 'flatten'):
        M = config.flatten(p, M, (lx1 - lx0) / (x1 - x0))
    if z >= 18:
        from PIL import ImageFilter
        M = np.asarray(Image.fromarray(M).filter(ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2)))
    W, Hh = x1 - x0, y1 - y0
    nx, ny = math.ceil(W / MAXTEX), math.ceil(Hh / MAXTEX)
    chunks = []
    for j in range(ny):
        for i in range(nx):
            cx0, cx1 = W * i // nx, W * (i + 1) // nx
            cy0, cy1 = Hh * j // ny, Hh * (j + 1) // ny
            fn = f'tex_{name}_{j}_{i}.jpg'
            Image.fromarray(M[cy0:cy1, cx0:cx1]).save(os.path.join(OUT, fn), quality=90, subsampling=0)
            a = geo.px_to_local(x0 + cx0, y0 + cy0, z); c = geo.px_to_local(x0 + cx1, y0 + cy1, z)
            chunks.append(dict(tex=fn, rect=[a[0], a[1], c[0], c[1]]))
    # height grid
    dem = Dem(p['bbox'], p['dem'])
    step = p['step']
    gw = int(round((lx1 - lx0) / step)) + 1
    gh = int(round((lz1 - lz0) / step)) + 1
    gx = np.linspace(lx0, lx1, gw); gz = np.linspace(lz0, lz1, gh)
    X, Z = np.meshgrid(gx, gz)
    Hgrid = dem.sample(X, Z).astype(np.float32)
    Hgrid.tofile(os.path.join(OUT, f'h_{name}.f32'))
    print(f'    grid {gw}x{gh}, h range {Hgrid.min():.1f}..{Hgrid.max():.1f}', flush=True)
    shore = None
    if dem.sea.any() and p['prio'] >= 3:
        from scipy import ndimage
        mpp_d = geo.K / (256 * 2 ** dem.z)
        dist = ndimage.distance_transform_edt(dem.sea) * mpp_d          # metres from land, inside the sea
        dist = ndimage.gaussian_filter(dist, 1.2)
        img = np.clip(dist / 400.0 * 255, 0, 255).astype(np.uint8)
        fn = f'shore_{name}.png'
        Image.fromarray(img).save(os.path.join(OUT, fn))
        a = geo.px_to_local(dem.ox, dem.oy, dem.z); c = geo.px_to_local(dem.ox + img.shape[1], dem.oy + img.shape[0], dem.z)
        shore = dict(file=fn, rect=[a[0], a[1], c[0], c[1]], max=400.0)
    meta = dict(name=name, prio=p['prio'], rect=[lx0, lz0, lx1, lz1], gw=gw, gh=gh, shore=shore,
                heights=f'h_{name}.f32', chunks=chunks, mpp=(lx1 - lx0) / W)
    return meta, M, dem, b


# ---------------------------------------------------------------- vector tiles
def mvt_features(z, tx, ty, layer):
    b = geo.tile_bytes('bvmap', z, tx, ty)
    if not b:
        return []
    d = mapbox_vector_tile.decode(b, default_options={'y_coord_down': True})
    lay = d.get(layer)
    if not lay:
        return []
    ext = lay.get('extent', 4096)
    n = 2 ** z
    sx = geo.K / (n * ext)
    offx = (tx / n - geo.NX0) * geo.K
    offz = (ty / n - geo.NY0) * geo.K
    tilebox = box(0, 0, ext, ext)
    out = []
    for f in lay['features']:
        try:
            g = shape(f['geometry'])
            if not g.is_valid:
                g = g.buffer(0)
            g = g.intersection(tilebox)
            if g.is_empty:
                continue
            g = affinity.affine_transform(g, [sx, 0, 0, sx, offx, offz])
            out.append((g, f['properties']))
        except Exception:
            continue
    return out


def hash01(*a):
    h = hashlib.md5(('|'.join(f'{v:.1f}' for v in a)).encode()).digest()
    return h[0] / 255.0, h[1] / 255.0


def est_height(ft, area, cx, cz):
    """Estimated building height in metres (no height data in GSI footprints)."""
    r, r2 = hash01(cx, cz)
    if ft == 3103:                     # high-rise
        return 32 + 14 * r
    if ft == 3102:                     # robust (RC etc.)
        return float(np.clip(6.5 + math.sqrt(area) * 0.16 + 3 * r, 7.5, 17))
    if ft in (3111, 3112):             # roof without walls
        return 4.0
    if area < 45:
        return 3.2 + 1.0 * r
    if area < 300:
        return 5.6 + 2.2 * r           # typical 2-storey house
    return 7 + 3 * r


def build_buildings(name, bbox, dem, M, bounds, z_photo, chunks):
    Z = 16
    xs, ys = tiles_for(geo.px_bounds(bbox, Z))
    geo.prefetch('bvmap', Z, xs, ys)
    by = {}
    for tx in xs:
        for ty in ys:
            for g, pr in mvt_features(Z, tx, ty, 'building'):
                if g.geom_type not in ('Polygon', 'MultiPolygon'):
                    continue
                by.setdefault(pr.get('ftCode', 3101), []).append(g)
    polys = []
    for ft, gs in by.items():
        # close the hairline gaps left where vector tiles cut a building in two
        u = unary_union([g.buffer(0.15, join_style=2) for g in gs]).buffer(-0.15, join_style=2)
        for g in (u.geoms if u.geom_type == 'MultiPolygon' else [u]):
            if g.geom_type == 'Polygon' and g.area > 8:
                polys.append((ft, g))
    skip = [Point(*geo.to_local(m['lat'], m['lon'])) for m in config.MODELLED]
    polys = [(ft, g) for ft, g in polys if not any(g.distance(q) < 0.5 for q in skip)]
    print(f'    buildings: {len(polys)}', flush=True)
    # photo colour lookup (downsampled mosaic)
    ds = 4
    Ms = np.asarray(Image.fromarray(M).resize((M.shape[1] // ds, M.shape[0] // ds), Image.BOX)).astype(np.float32)
    n = 256 * 2 ** z_photo

    def colour_at(x, zz):
        px = int(((x / geo.K + geo.NX0) * n - bounds[0]) / ds)
        py = int(((zz / geo.K + geo.NY0) * n - bounds[1]) / ds)
        px = min(max(px, 1), Ms.shape[1] - 2); py = min(max(py, 1), Ms.shape[0] - 2)
        return Ms[py - 1:py + 2, px - 1:px + 2].reshape(-1, 3).mean(0)

    # roofs: textured with the aerial photo (one mesh per texture chunk); walls: vertex colours per 500 m cell
    def lin(c):
        return (np.asarray(c, np.float32) / 255.0) ** 2.2
    cells, roofs = {}, {}
    for ft, g in polys:
        g = orient(g.simplify(0.25), 1.0)
        if g.is_empty or g.geom_type != 'Polygon':
            continue
        c = g.representative_point()
        h = est_height(ft, g.area, c.x, c.y)
        ext = np.asarray(g.exterior.coords)[:-1]
        base = float(dem.sample(ext[:, 0], ext[:, 1]).min())
        if base < -0.5:
            continue
        top = float(dem.sample(np.array([c.x]), np.array([c.y]))[0]) + h
        col = colour_at(c.x, c.y)
        r, r2 = hash01(c.x + 7, c.y)
        wall_base = np.array([250, 244, 232]) if ft != 3102 else np.array([244, 244, 240])
        wall = np.clip(wall_base * (0.90 + 0.10 * r2) * 0.84 + col * 0.16, 0, 255)
        # which texture chunk holds this roof
        ci = 0
        for i, ch in enumerate(chunks):
            x0, z0, x1, z1 = ch['rect']
            if x0 <= c.x <= x1 and z0 <= c.y <= z1:
                ci = i; break
        x0, z0, x1, z1 = chunks[ci]['rect']
        rf = roofs.setdefault(ci, dict(pos=[], uv=[], idx=[], n=0))
        rings = [ext] + [np.asarray(i.coords)[:-1] for i in g.interiors]
        flat = np.vstack(rings).astype(np.float64)
        ends = np.cumsum([len(r_) for r_ in rings]).astype(np.uint32)
        tri = mapbox_earcut.triangulate_float64(flat, ends).reshape(-1, 3).astype(np.int64)
        a_, b_, c_ = flat[tri[:, 0]], flat[tri[:, 1]], flat[tri[:, 2]]
        sgn = (b_[:, 0] - a_[:, 0]) * (c_[:, 1] - a_[:, 1]) - (b_[:, 1] - a_[:, 1]) * (c_[:, 0] - a_[:, 0])
        flip = sgn > 0
        tri[flip] = tri[flip][:, [0, 2, 1]]
        rf['pos'].append(np.column_stack([flat[:, 0], np.full(len(flat), top), flat[:, 1]]).astype(np.float32))
        rf['uv'].append(np.column_stack([(flat[:, 0] - x0) / (x1 - x0), 1 - (flat[:, 1] - z0) / (z1 - z0)]).astype(np.float32))
        rf['idx'].append(tri.reshape(-1).astype(np.uint32) + rf['n'])
        rf['n'] += len(flat)
        key = (int(c.x // 500), int(c.y // 500))
        cell = cells.setdefault(key, dict(pos=[], nor=[], col=[], fac=[], idx=[], n=0))
        wl, dk = lin(wall), lin(np.clip(wall * 0.86, 0, 255))
        for ring in rings:
            m = len(ring)
            for i in range(m):
                a, b2 = ring[i], ring[(i + 1) % m]
                dx, dz = b2[0] - a[0], b2[1] - a[1]
                L = math.hypot(dx, dz)
                if L < 0.05:
                    continue
                nrm = (dz / L, 0, -dx / L)
                o = cell['n']
                cell['pos'].append(np.asarray([(a[0], base - 1, a[1]), (b2[0], base - 1, b2[1]), (b2[0], top, b2[1]), (a[0], top, a[1])], np.float32))
                cell['nor'].append(np.asarray([nrm] * 4, np.float32))
                cell['col'].append(np.asarray([dk, dk, wl, wl], np.float32))
                # facade coordinates for the window pattern: metres along the wall, metres above ground, wall length, wall height
                H_ = top - base
                cell['fac'].append(np.asarray([(0, -1, L, H_), (L, -1, L, H_), (L, H_, L, H_), (0, H_, L, H_)], np.float32))
                cell['idx'].append(np.asarray([0, 2, 1, 0, 3, 2], np.uint32) + o)
                cell['n'] += 4
    walls = []
    for key, cell in cells.items():
        pos = np.vstack(cell['pos']); nor = np.vstack(cell['nor']); col = np.vstack(cell['col']); fac = np.vstack(cell['fac']); idx = np.concatenate(cell['idx'])
        fn = f'bld_{name}_{key[0]}_{key[1]}.bin'
        with open(os.path.join(OUT, fn), 'wb') as f:
            f.write(pos.tobytes()); f.write(nor.tobytes()); f.write(col.tobytes()); f.write(fac.tobytes()); f.write(idx.tobytes())
        walls.append(dict(file=fn, nv=int(len(pos)), ni=int(len(idx)),
                          center=[float(pos[:, 0].mean()), float(pos[:, 1].mean()), float(pos[:, 2].mean())]))
    rmeta = []
    for ci, rf in roofs.items():
        pos = np.vstack(rf['pos']); uv = np.vstack(rf['uv']); idx = np.concatenate(rf['idx'])
        fn = f'roof_{name}_{ci}.bin'
        with open(os.path.join(OUT, fn), 'wb') as f:
            f.write(pos.tobytes()); f.write(uv.tobytes()); f.write(idx.tobytes())
        rmeta.append(dict(file=fn, nv=int(len(pos)), ni=int(len(idx)), tex=chunks[ci]['tex']))
    return dict(walls=walls, roofs=rmeta)


def build_rail(dems):
    Z = 16
    xs, ys = tiles_for(geo.px_bounds(config.RAIL_BBOX, Z))
    geo.prefetch('bvmap', Z, xs, ys)
    lines = {}
    for tx in xs:
        for ty in ys:
            for g, pr in mvt_features(Z, tx, ty, 'railway'):
                code = str(pr.get('rtCode', ''))
                if pr.get('ftCode') != 8201 or code not in config.RAIL_CODES:
                    continue
                parts = g.geoms if g.geom_type.startswith('Multi') else [g]
                for part in parts:
                    if part.geom_type == 'LineString':
                        # snap to 0.5 m so tile-edge pieces merge
                        cs = [(round(x * 2) / 2, round(y * 2) / 2) for x, y in part.coords]
                        if len(cs) >= 2:
                            lines.setdefault(config.RAIL_CODES[code], []).append(LineString(cs))
    out = {}
    for k, ls in lines.items():
        m = linemerge(unary_union(ls))
        segs = list(m.geoms) if m.geom_type == 'MultiLineString' else [m]
        segs.sort(key=lambda s: -s.length)
        res = []
        for s in segs:
            if s.length < 15:
                continue
            s = s.segmentize(8.0)
            c = np.asarray(s.coords)
            h = sample_best(dems, c[:, 0], c[:, 1])
            if len(h) > 9:
                w = np.hanning(11)[1:-1]; w /= w.sum()
                h = np.convolve(np.pad(h, 4, mode='edge'), w, mode='valid')
            res.append([[round(float(x), 1), round(float(y), 2), round(float(z), 1)] for (x, z), y in zip(c, h)])
        out[k] = res
        print(f'    rail {k}: {len(res)} pieces, {sum(s.length for s in segs) / 1000:.1f} km', flush=True)
    return out


def sample_best(dems, x, z):
    """dems: list of (rect, Dem) highest detail first"""
    x = np.asarray(x, float); z = np.asarray(z, float)
    h = np.full(x.shape, np.nan)
    for rect, d in dems:
        inside = (x >= rect[0]) & (x <= rect[2]) & (z >= rect[1]) & (z <= rect[3]) & np.isnan(h)
        if inside.any():
            h[inside] = d.sample(x[inside], z[inside])
    h[np.isnan(h)] = 0
    return h


def main():
    want = sys.argv[1:]
    mf_path = os.path.join(OUT, 'scene.json')
    scene = json.load(open(mf_path)) if os.path.exists(mf_path) else dict(patches={}, buildings={}, rail={}, sites=[])
    dems = []
    for p in sorted(config.PATCHES, key=lambda q: -q['prio']):
        if want and p['name'] not in want:
            # still need DEM for rail/site sampling
            dems.append((scene['patches'][p['name']]['rect'], Dem(p['bbox'], p['dem']))) if p['name'] in scene['patches'] and p['prio'] >= 2 else None
            continue
        meta, M, dem, bounds = build_patch(p)
        scene['patches'][p['name']] = meta
        if p['prio'] >= 2:
            dems.append((meta['rect'], dem))
        if p['name'] in config.BUILDING_AREAS:
            scene['buildings'][p['name']] = build_buildings(p['name'], p['bbox'], dem, M, bounds, p['pz'], meta['chunks'])
        del M
    scene['rail'] = build_rail(dems)
    sites = []
    for s in config.SITES:
        x, z = geo.to_local(s['lat'], s['lon'])
        y = float(sample_best(dems, [x], [z])[0])
        sites.append(dict(s, x=round(x, 1), z=round(z, 1), y=round(y, 1)))
    scene['sites'] = sites
    scene['origin'] = dict(lat=geo.LAT0, lon=geo.LON0)
    json.dump(scene, open(mf_path, 'w'), ensure_ascii=False)
    print('tiles fetched this run:', geo._stats, flush=True)


if __name__ == '__main__':
    main()
