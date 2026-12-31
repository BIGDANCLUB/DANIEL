"""survey_rest.json (map footprints, estimated heights) -> blocks_rest.json, the layout of city_build.py.  FILM=<folder> python3 rest_blocks.py"""
import json, math, os, sys
sys.path.insert(0, os.environ['FILM']); import config
TALL = getattr(config, 'TALL', [])           # x, z, radius, extra metres: guessed city-centre heights where no survey exists
B = os.environ['FILM'] + '/build/'; o = []
for b in json.load(open(B + 'survey_rest.json'))['buildings']:
    x = sum(p[0] for p in b['ring']) / len(b['ring']); z = sum(p[1] for p in b['ring']) / len(b['ring'])
    n = int(abs(x * 13.7 + z * 91.3)) % 100000; u = (n * 7919 % 1000) / 1000
    if 260 < b['area'] < 5000: b['eave'] = b['ridge'] = max((b['eave'] + b['ridge']) / 2, b['ground'] + max([h * (.22 + .78 * u ** 2.2) * math.exp(-((x - a) ** 2 + (z - c) ** 2) / (2 * q * q)) for a, c, q, h in TALL] or [0]))
    o.append(dict(ring=b['ring'], ground=b['ground'], top=round((b['eave'] + b['ridge']) / 2, 2), roof=b['roof'], seed=int(abs(x * 13.7 + z * 91.3)) % 100000, area=b['area'], kind='est'))
json.dump(o, open(B + 'blocks_rest.json', 'w')); print('estimated blocks', len(o), 'corners', sum(len(b['ring']) for b in o))
