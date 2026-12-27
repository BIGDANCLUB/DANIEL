"""Japan outline for the full-screen route maps, three prefectures highlighted, from the jpn-atlas npm package (BSD-3-Clause; GSI Global Map Japan 2016).
  python3 japan_map.py <package>/japan/japan.json  -> web/japan.js"""
import json, sys
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union
T = json.load(open(sys.argv[1])); sx, sy = T['transform']['scale']; tx, ty = T['transform']['translate']; ARCS = []
for a in T['arcs']:
    x = y = 0; o = []
    for dx, dy in a: x += dx; y += dy; o.append((x * sx + tx, y * sy + ty))
    ARCS.append(o)
def ring(ix):
    o = []
    for i in ix: p = ARCS[i] if i >= 0 else ARCS[~i][::-1]; o += p if not o else p[1:]
    return o
def geom(g):
    polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']] if g['type'] == 'Polygon' else []
    return unary_union([Polygon(ring(p[0]), [ring(h) for h in p[1:]]).buffer(0) for p in polys])
def path(g, tol, amin):
    g = g.simplify(tol); ps = list(g.geoms) if isinstance(g, MultiPolygon) else [g]; o = ''
    for p in ps:
        if p.area < amin: continue
        for r in [p.exterior, *p.interiors]: o += 'M' + 'L'.join(f'{x:.2f},{y:.2f}' for x, y in r.coords[:-1]) + 'Z'
    return o
pref = {str(g['id']): geom(g) for g in T['objects']['prefectures']['geometries']}; muni = {str(g['id']): g for g in T['objects']['municipalities']['geometries']}
A = unary_union(list(pref.values())); key = lambda n: next(k for k in pref if k in (str(n), f'{n:02d}', f'{n}000', f'{n:02d}000'))
big = lambda g: MultiPolygon([p for p in getattr(g, 'geoms', [g]) if p.area > .04])
P = {n: path(big(pref[key(c)]), .05, .04) for n, c in (('kanagawa', 14), ('hiroshima', 34), ('akita', 5))}
spot = lambda c, u=.5, v=.5: (lambda b: [round(b[0] + u * (b[2] - b[0]), 2), round(b[1] + v * (b[3] - b[1]), 2)])(geom(muni[c]).bounds)
S = dict(shonan=spot('14205', .7, .8), hiroshima=spot(next(k for k in ('34101', '34100') if k in muni), .45, .75), noshiro=spot(next(k for k in ('05202', '5202') if k in muni), .3, .5))
out = dict(bounds=[round(v, 1) for v in A.bounds], land=path(A, .25, .3), pref=P, spots=S)
open('web/japan.js', 'w').write('// written by japan_map.py from jpn-atlas (BSD-3-Clause; source: GSI Global Map Japan 2016)\nexport const JAPAN = ' + json.dumps(out) + ';\n'); print(out['bounds'], S, len(out['land']))
