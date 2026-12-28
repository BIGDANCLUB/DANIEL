"""Areas shown on the ground instead of points -> web/areas.js (local metres, x east, z south).
City limits from GSI Global Map Japan 2016 (as shipped in the jpn-atlas npm package), cut along the coast of the GSI elevation model.
  cd ../../3d; FILM=../04-slamdunk-long/3d/shonan python3 ../04-slamdunk-long/3d/areas.py <package>/build/polbnda_jpn.shp"""
import sys, os, json
sys.path.insert(0, os.getcwd())
import numpy as np, shapefile
from scipy import ndimage
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union, transform
import geo, build_scene as bs
CITIES = {'14204': 'Kamakura', '14205': 'Fujisawa', '14207': 'Chigasaki', '14203': 'Hiratsuka'}      # the four Shonan cities the film visits; "Shonan" has no official limits
r = shapefile.Reader(sys.argv[1], encoding='utf-8', encodingErrors='replace'); names = [f[0] for f in r.fields[1:]]
got = {}
for sr in r.iterShapeRecords():
    rec = dict(zip(names, sr.record)); code = str(rec.get('adm_code', '')).strip()
    if code in CITIES: got.setdefault(code, []).append(shape(sr.shape.__geo_interface__).buffer(0))
print({CITIES[k]: len(v) for k, v in got.items()}, names)
loc = lambda x, y, z=None: tuple(np.array([geo.to_local(b, a) for a, b in zip(np.atleast_1d(x), np.atleast_1d(y))]).T)
city = unary_union([transform(loc, unary_union(v)) for v in got.values()])
# land from the elevation model (sea = no height)
bbox = (139.27, 35.27, 139.60, 35.44); d = bs.Dem(bbox, [('dem', 13 if 'dem13' in os.environ else 14)]); mpp = geo.K / (256 * 2 ** d.z); land = ndimage.gaussian_filter((~d.sea).astype(float), 1.2)
import contourpy
def polys(field, level, ox, oy, z):
    out = []
    for o in contourpy.contour_generator(z=np.pad(field, 1)).lines(level):
        if len(o) > 8: a = geo.px_to_local(ox, oy, z); out.append(Polygon([(a[0] + (x - .5) * mpp, a[1] + (y - .5) * mpp) for x, y in o]).buffer(0))
    out.sort(key=lambda p: -p.area); g = None
    for p in out: g = p if g is None else (g.difference(p) if g.contains(p.representative_point()) else g.union(p))
    return g
L = polys(land, .5, d.ox, d.oy, d.z)
isle = min((p for p in L.geoms if p.area > 5e4), key=lambda p: p.distance(shape(dict(type='Point', coordinates=(-915, 960)))))
main = max(L.geoms, key=lambda p: p.area)
shonan = city.buffer(250).buffer(-250).union(city.buffer(500).difference(unary_union([main.buffer(-600)]))).intersection(main); shonan = max(getattr(shonan, 'geoms', [shonan]), key=lambda p: p.area)
def ring(p, tol, step):
    c = Polygon(p.exterior).simplify(tol).exterior; n = max(8, int(c.length / step)); return [[round(q.x), round(q.y)] for q in (c.interpolate(i / n, normalized=True) for i in range(n))]
out = dict(shonan=ring(shonan, 25, 90), enoshima=ring(isle, 4, 12))
print({k: (len(v), round(Polygon(v).area / 1e6, 2), [round(q) for q in Polygon(v).bounds]) for k, v in out.items()})
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web/areas.js'), 'w').write('// written by areas.py from GSI Global Map Japan 2016 and the GSI elevation model\nexport const AREAS = ' + json.dumps(out, separators=(',', ':')) + ';\n')
from PIL import Image, ImageDraw
b = Polygon(out['shonan']).bounds; k = 900 / (b[2] - b[0]); im = Image.new('RGB', (960, int((b[3] - b[1]) * k) + 160), (20, 90, 140)); D = ImageDraw.Draw(im); f = lambda p: [((x - b[0]) * k + 30, (y - b[1]) * k + 30) for x, y in p]
for p in main.simplify(10).intersection(Polygon([(b[0] - 900, b[1] - 900), (b[2] + 900, b[1] - 900), (b[2] + 900, b[3] + 3000), (b[0] - 900, b[3] + 3000)])).geoms if hasattr(main.intersection(Polygon([(b[0] - 900, b[1] - 900), (b[2] + 900, b[1] - 900), (b[2] + 900, b[3] + 3000), (b[0] - 900, b[3] + 3000)])), 'geoms') else [main]:
    D.polygon(f(p.exterior.coords), fill=(220, 215, 200))
D.polygon(f(out['shonan']), fill=(255, 212, 0), outline=(0, 0, 0)); D.polygon(f(out['enoshima']), fill=(255, 90, 60)); im.save('/tmp/claude-0/s/206156175962/scratchpad/l1/area.png')
