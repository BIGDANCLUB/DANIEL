"""Hida only: the three tracks through Hida-Furukawa Station from the large-scale lines of the national map.
  cd ../../3d; FILM=../03-yourname/3d/hida python3 ../03-yourname/3d/hida_build.py  -> build/tracks.json"""
import sys, os, json, math
sys.path.insert(0, os.getcwd())
import geo, build_scene as bs
from shapely.ops import linemerge, unary_union
b = (137.1800, 36.2320, 137.1960, 36.2430); xs, ys = bs.tiles_for(geo.px_bounds(b, 16)); geo.prefetch('bvmap', 16, xs, ys)
u = unary_union([g for x in xs for y in ys for g, p in bs.mvt_features(16, x, y, 'railway') if p.get('ftCode') in (2801, 2802)]); L = [list(g.coords) for g in getattr(linemerge(u), 'geoms', [u])]
L = [l if l[0][0] < l[-1][0] else l[::-1] for l in L]
def chain(via):
    """west to east, always the piece that ends nearest to the wanted offset from the line through the station"""
    P, U = (195, 96), (.7856, .6188); off = lambda q: -U[1] * (q[0] - P[0]) + U[0] * (q[1] - P[1]); out = []
    mid = min((l for l in L if l[0][0] < 200 and l[-1][0] > 255), key=lambda l: abs(off(l[0]) - via)); out = list(mid)
    while True:
        n = [l for l in L if math.dist(l[0], out[-1]) < 1.5]
        if not n: break
        out += min(n, key=lambda l: abs(off(l[-1]) - via))[1:]
        if out[-1][0] > 700: break
    while True:
        n = [l for l in L if math.dist(l[-1], out[0]) < 1.5]
        if not n: break
        out = min(n, key=lambda l: abs(off(l[0]) - via))[:-1] + out
        if out[0][0] < -500: break
    return out
T = [[[round(a, 2), 0, round(c, 2)] for a, c in chain(v)] for v in (1.7, -1.9, -9.7)]
for t in T: print(len(t), t[0], t[-1])
json.dump(T, open(f'{bs.OUT}/tracks.json', 'w'))
