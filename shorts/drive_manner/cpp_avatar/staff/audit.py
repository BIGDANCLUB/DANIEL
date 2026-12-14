"""Fail the build on a missed pose, a tested intersection or a discontinuity."""
from pathlib import Path
import hashlib
import json
import struct

out = Path('out')

def load(name):
    return json.loads((out / (name + '.json')).read_text())

schema = load('schema_vrm')
assert schema['checksPassed']
with (out/'staff_v1.vrm').open('rb') as src:
    src.seek(12)
    size, tag = struct.unpack('<I4s', src.read(8))
    assert tag == b'JSON'
    settings = json.loads(src.read(size))['extras']['staffPerformance']

# A missing VRM rotation means identity, a missing expression means zero.
takes = settings['takes']
prev = dict(takes['Carry']['tracks'])
nxt = dict(takes['Place']['tracks'])
assert {'@hips','@plate'} <= prev.keys() & nxt.keys()
delta = 0
for name in prev.keys() | nxt.keys():
    width = 3 if name.startswith('@') else 1 if name.startswith('$') else 4
    default = [0,0,0,1][:width]
    a = prev.get(name,default)[-width:]
    b = nxt.get(name,default)[:width]
    delta = max(delta, max(abs(x-y) for x,y in zip(a,b)))
assert delta < 1e-6
report = {'fps':settings['fps'], 'carryToPlaceMaxChannelDelta':delta}
for kind in ('vrm','glb'):
    issues = load('validator_'+kind)['issues']
    assert issues['numErrors'] == issues['numWarnings'] == 0
    checks = load('check_'+kind)
    assert abs(checks['rest']['metrics']['heightM'] - 1.72) < .005
    if kind == 'vrm':
        peaks = checks['rest']['morphPeakM']
        assert len(peaks) == 22 and all(v > 0 for v in peaks.values())
    results = checks['results']
    assert results.keys() == schema['takes'].keys()
    tested = 0
    for key,r in results.items():
        assert r['frames'] == takes[key]['frames'] + 1
        assert not r['hits'], (kind,key,r['hits'])
        assert len(r['pairs']) == {'Carry':17,'Place':22}.get(key,12)
        assert r['shoeErrorMm'] < 1 and r['maxAngle'] < 15
        tested += r['frames'] * len(r['pairs'])
    p = results['Place']
    assert p['minHandAboveTableMm'] > 0 and p['dishPositionErrorMm'] < .1
    digest = hashlib.sha256((out / ('staff_v1.'+kind)).read_bytes()).hexdigest()
    report[kind] = dict(sha256=digest, errors=0, warnings=0, framesIncludingEnds=checks['count'],
                        testedPairsAcrossFrames=tested, intersections=0,
                        minHandAboveTableMm=p['minHandAboveTableMm'],
                        dishPositionErrorMm=p['dishPositionErrorMm'])
print('Verified',report['vrm']['framesIncludingEnds'],'frames each in VRM and GLB, including both endpoints')
(out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
