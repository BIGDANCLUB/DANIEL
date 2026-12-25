"""Japan outline for the opening inset, Tokyo highlighted, from the jpn-atlas npm package (BSD-3-Clause; GSI Global Map Japan 2016).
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
pref = {g['id']: geom(g) for g in T['objects']['prefectures']['geometries']}
kid = next(k for k in pref if str(k) in ('13', '13000')); sj = geom(next(g for g in T['objects']['municipalities']['geometries'] if str(g['id']) == '13104'))      # Shinjuku ward: Yotsuya is its south-east corner
A = unary_union(list(pref.values())); K = pref[kid]; K = MultiPolygon([p for p in getattr(K, 'geoms', [K]) if p.distance(sj) < 25]); near = {k: v for k, v in pref.items() if v.distance(K) < 40 and k != kid}; b = sj.bounds
out = dict(bounds=[round(v, 1) for v in A.bounds], kbounds=[round(v, 2) for v in K.bounds], spot=[round(b[0] + .78 * (b[2] - b[0]), 2), round(b[1] + .72 * (b[3] - b[1]), 2)], land=path(A, .35, .6), detail=''.join(path(v, .03, .02) for v in near.values()), pref=path(K, .02, .01))
open('web/japan.js', 'w').write('// written by japan_map.py from jpn-atlas (BSD-3-Clause; source: GSI Global Map Japan 2016)\nexport const JAPAN = ' + json.dumps(out) + ';\n'); print(out['bounds'], out['kbounds'], out['spot'])
