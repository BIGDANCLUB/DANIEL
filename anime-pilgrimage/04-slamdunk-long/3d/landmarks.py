"""Footprints of the buildings that are modelled by hand (config.MODELLED) -> build/landmarks.json, and bake.json (which buildings get full detail).
  cd ../../3d; FILM=../04-slamdunk-long/3d/<region> python3 ../04-slamdunk-long/3d/landmarks.py"""
import sys, os, json
sys.path.insert(0, os.getcwd())
import numpy as np
import geo, config, build_scene as bs, survey_build as sv
from shapely.geometry import Point
from shapely.geometry.polygon import orient
dem = {p['name']: bs.Dem(p['bbox'], p['dem']) for p in config.PATCHES if p['name'] in config.BUILDING_AREAS}; out = {}
for m in config.MODELLED:
    x, z = geo.to_local(m['lat'], m['lon']); q = Point(x, z)
    c = [(g.area, ft, g) for ft, g in sv.footprints((x - 90, z - 90, x + 90, z + 90), True) if g.distance(q) < .5]
    if not c: print('no footprint', m); continue
    _, ft, g = max(c, key=lambda v: v[0]); g = orient(g.simplify(.3), 1.0); r = np.asarray(g.exterior.coords)[:-1]
    n = next(p['name'] for p in config.PATCHES if p['name'] in dem and p['bbox'][0] < m['lon'] < p['bbox'][2] and p['bbox'][1] < m['lat'] < p['bbox'][3])
    out[m['key']] = dict(ring=[[round(float(a), 2), round(float(b), 2)] for a, b in r], ground=round(float(np.median(dem[n].sample(r[:, 0], r[:, 1]))), 2)); print(m['key'], round(x), round(z), 'area', round(g.area), out[m['key']]['ground'], len(r))
json.dump(out, open(f'{bs.OUT}/landmarks.json', 'w'))
L = geo.to_local; F = {'shonan': [[1098, 340, 170, 560], [1224, 150, 0, 420], [-4160, -8780, 120, 480], [-1700, -480, 0, 520], [-950, -260, 90, 460], [-420, 130, 0, 420], [100, 40, 50, 300], [3920, 180, 120, 560], [-13728, -3531, 90, 520]],
    'hiroshima': [[*L(34.3994, 132.4553), 90, 700], [*L(34.45107, 132.45594), 90, 500], [*L(34.4745, 132.2405), 160, 500]], 'noshiro': [[*L(40.2107, 140.0200), 170, 700], [*L(40.2100, 140.0260), 120, 500]]}
r = os.path.basename(geo.FILM); json.dump(dict(areas={'shonan': ['cross', 'gym', 'koshi', 'saka', 'hira', 'rest']}.get(r, ['rest']), focus=[[round(v, 1) for v in f] for f in F[r]], skip=[]), open(f'{geo.FILM}/bake.json', 'w'))
