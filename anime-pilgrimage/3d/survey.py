"""Rasterise Kanagawa Prefecture's 2021 airborne survey (LAS point cloud + 25 cm orthophoto, CC BY) into local metres.

Usage: python3 survey.py <folder with orglas/ and ortjpeg/ tiles>
Output: cache/lidar/<area>.npz (dsm, dtm, veg; 0.5 m cells) and cache/lidar/<area>_ortho.jpg (0.25 m pixels)
"""
import sys, os, glob, json
import numpy as np, laspy
from PIL import Image
from pyproj import Transformer
from scipy import ndimage
import geo, build_scene as bs
Image.MAX_IMAGE_PIXELS = None
AREAS = getattr(bs.config, 'SURVEY', None) or {'cross': ['09MD5214', '09MD5223', '09MD5232', '09MD5241'], 'gym': ['09MD2113', '09MD2131', '09MD2132']}
CELL, PX = 0.5, 0.25
fwd = Transformer.from_crs('EPSG:6677', 'EPSG:6668', always_xy=True)
inv = Transformer.from_crs('EPSG:6668', 'EPSG:6677', always_xy=True)


def to_local(e, n):
    lon, lat = fwd.transform(e, n)
    q = np.array([geo.to_local(a, b) for a, b in zip(np.ravel(lat), np.ravel(lon))]); return q[:, 0], q[:, 1]


def affine(pts):
    """Local metres are a scaled/rotated copy of the survey grid over a 2 km area: fit x,z = A*(e,n,1)."""
    e, n = pts[:, 0], pts[:, 1]
    x, z = to_local(e, n)
    G = np.column_stack([e, n, np.ones(len(e))])
    A, *_ = np.linalg.lstsq(G, np.column_stack([x, z]), rcond=None)
    err = np.abs(G @ A - np.column_stack([x, z])).max()
    return A.T, err


def ground(low, x0, z0):
    """Bare ground: lowest points that agree with the 5 m national DEM and with their surroundings, gaps filled via the DEM."""
    H, W = low.shape; X, Z = np.meshgrid(x0 + (np.arange(W) + .5) * CELL, z0 + (np.arange(H) + .5) * CELL)
    lat = lambda z: float(np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (z / geo.K + geo.NY0)))))); lon = lambda x: (x / geo.K + geo.NX0) * 360 - 180
    dem = bs.Dem((lon(x0), lat(z0 + H * CELL), lon(x0 + W * CELL), lat(z0)), [('dem5a', 15), ('dem5b', 15), ('dem5c', 15), ('dem', 14)])
    D = dem.sample(X, Z).astype(np.float32); sea = D < -0.5; r = low - D
    slope = ndimage.maximum_filter(ndimage.gaussian_gradient_magnitude(D, 6) / CELL, 13)
    f = np.where(np.isnan(r), 99, r); open_ = ndimage.grey_opening(f, size=(5, 5))
    base = ndimage.percentile_filter(np.clip(f[::4, ::4], -9, 9), 15, size=11); base = np.asarray(Image.fromarray(base.astype(np.float32)).resize((W, H), Image.BILINEAR))
    ok = (np.abs(r) < 0.8 + 3.0 * slope) & (r - base < 0.45 + 2.0 * slope) & (f - open_ < 0.3 + slope) & ~sea
    w = ok.astype(np.float32); v = np.where(ok, r, 0).astype(np.float32); out = np.zeros_like(D); done = np.zeros((H, W), bool)
    for s in (0.7, 2, 5, 14, 40):                 # nearest scale that has enough ground points wins
        ww = ndimage.gaussian_filter(w, s); q = ndimage.gaussian_filter(v, s) / np.maximum(ww, 1e-6); use = ~done & (ww > 0.12); out[use] = q[use]; done |= use
    out = ndimage.gaussian_filter(out, 0.8); G = np.where(sea & ~ok, np.nan, D + out)
    print('  ground points', f'{ok.mean():.1%}', 'median offset to the national DEM', round(float(np.median(r[ok])), 2), flush=True)
    return np.where(np.isnan(G), np.where(np.isnan(low), -2, low), G).astype(np.float32)


def run(root, area):
    las = [glob.glob(f'{root}/orglas/{t}/*.las')[0] for t in AREAS[area]]
    P = [laspy.read(f) for f in las]
    lo = np.min([p.header.mins for p in P], 0); hi = np.max([p.header.maxs for p in P], 0)
    g = np.array([(a, b) for a in np.linspace(lo[0], hi[0], 9) for b in np.linspace(lo[1], hi[1], 9)])
    A, err = affine(g)
    c = (A @ np.column_stack([g, np.ones(len(g))]).T).T
    x0, z0 = np.floor(c.min(0)); x1, z1 = np.ceil(c.max(0))
    W, H = int((x1 - x0) / CELL), int((z1 - z0) / CELL)
    print(area, f'fit error {err:.3f} m, local {x0:.0f}..{x1:.0f}, {z0:.0f}..{z1:.0f}, scale {np.hypot(*A[0, :2]):.6f}', flush=True)
    dsm = np.full(W * H, -np.inf, np.float32); low = np.full(W * H, np.inf, np.float32)
    nall = np.zeros(W * H, np.int32); nmulti = np.zeros(W * H, np.int32)
    for p in P:
        e, n, h = np.asarray(p.x), np.asarray(p.y), np.asarray(p.z, np.float32)
        X = A[0, 0] * e + A[0, 1] * n + A[0, 2]; Z = A[1, 0] * e + A[1, 1] * n + A[1, 2]
        i = np.clip(((Z - z0) / CELL).astype(np.int64), 0, H - 1) * W + np.clip(((X - x0) / CELL).astype(np.int64), 0, W - 1)
        cl = np.asarray(p.classification); nr = np.asarray(p.number_of_returns); rn = np.asarray(p.return_number)
        ok = np.ones(len(h), bool)          # classification here is the return order, not ground/building
        np.maximum.at(dsm, i[ok], h[ok]); np.minimum.at(low, i[ok], h[ok])
        nall += np.bincount(i, minlength=W * H).astype(np.int32)
        nmulti += np.bincount(i[(nr > 1) & (rn < nr)], minlength=W * H).astype(np.int32)
    sh = (H, W)
    dsm = dsm.reshape(sh); hole = ~np.isfinite(dsm)
    # fill gaps from the nearest measured cell, then smooth only the filled ground
    j = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True); dsm = dsm[tuple(j)]
    low = low.reshape(sh); low[hole] = np.nan
    dtm = ground(low, x0, z0)
    veg = ndimage.uniform_filter((nmulti / np.maximum(nall, 1)).reshape(sh).astype(np.float32), 3)
    far = (ndimage.distance_transform_edt(hole) * 0 + ndimage.distance_transform_edt(hole)) > 12   # large gaps: open sea or outside
    np.savez_compressed(f'{geo.FILM}/cache/lidar/{area}.npz', dsm=dsm.astype(np.float32), dtm=dtm, veg=veg, void=far, rect=[x0, z0, x0 + W * CELL, z0 + H * CELL])
    # orthophoto resampled into local axes
    out = np.zeros((int((z1 - z0) / PX), int((x1 - x0) / PX), 3), np.uint8)
    M = np.linalg.inv(np.vstack([A, [0, 0, 1]]))
    xx = x0 + (np.arange(out.shape[1]) + .5) * PX
    for t in AREAS[area]:
        o = t if os.path.exists(f'{root}/ortjpeg/{t}') else t[:6]          # some years ship one photo per larger tile
        jp = np.asarray(Image.open(f'{root}/ortjpeg/{o}/{o}.jpg').convert('RGB')); w = [float(v) for v in open(f'{root}/ortjpeg/{o}/{o}.jgw').read().split()]
        for r in range(0, out.shape[0], 512):
            zz = z0 + (np.arange(r, min(r + 512, out.shape[0])) + .5) * PX
            XX, ZZ = np.meshgrid(xx, zz); E = M[0, 0] * XX + M[0, 1] * ZZ + M[0, 2]; N = M[1, 0] * XX + M[1, 1] * ZZ + M[1, 2]
            u = np.round((E - w[4]) / w[0]).astype(int); v = np.round((N - w[5]) / w[3]).astype(int)
            k = (u >= 0) & (u < jp.shape[1]) & (v >= 0) & (v < jp.shape[0]); out[r:r + 512][k] = jp[v[k], u[k]]
    Image.fromarray(out).save(f'{geo.FILM}/cache/lidar/{area}_ortho.jpg', quality=95, subsampling=0)
    print(area, 'cells', sh, 'filled', f'{hole.mean():.1%}', 'ortho', out.shape, flush=True)


for a in sys.argv[2:] or AREAS:
    run(sys.argv[1], a)
