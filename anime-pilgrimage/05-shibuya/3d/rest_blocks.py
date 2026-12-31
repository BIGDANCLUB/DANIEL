"""survey_rest.json (map footprints, estimated heights) -> blocks_rest.json, the layout of city_build.py.  FILM=<folder> python3 rest_blocks.py"""
import json, os
B = os.environ['FILM'] + '/build/'; o = []
for b in json.load(open(B + 'survey_rest.json'))['buildings']:
    x = sum(p[0] for p in b['ring']) / len(b['ring']); z = sum(p[1] for p in b['ring']) / len(b['ring'])
    o.append(dict(ring=b['ring'], ground=b['ground'], top=round((b['eave'] + b['ridge']) / 2, 2), roof=b['roof'], seed=int(abs(x * 13.7 + z * 91.3)) % 100000, area=b['area'], kind='est'))
json.dump(o, open(B + 'blocks_rest.json', 'w')); print('estimated blocks', len(o), 'corners', sum(len(b['ring']) for b in o))
