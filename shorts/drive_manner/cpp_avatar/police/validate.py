"""Inspect the exported skin and motion as read from the VRM."""

from pathlib import Path
import struct, json
import numpy as np
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4


def model(file):
    with Path(file).open('rb') as f:
        magic, version, size, n, kind = struct.unpack('<4sIII4s', f.read(20))
        assert magic == b'glTF' and version == 2 and kind == b'JSON'
        doc = json.loads(f.read(n))
        count, kind = struct.unpack('<I4s', f.read(8))
        assert kind == b'BIN\0' and count + n + 28 == size
        return doc, f.read(count)


def bones(d):
    b = d['extensions']['VRMC_vrm']['humanoid']['humanBones']
    parents = {c: n for n, k in b.items() for c in d['nodes'][k['node']].get('children', [])}
    assert all(n == d['nodes'][j['node']]['name'] for n, j in b.items())
    return {n: parents.get(j['node']) for n, j in b.items()}


doc, binary = model('out/police_v1.vrm')
glb, _ = model('out/police_v1.glb')
vrm = doc['extensions']['VRMC_vrm']
files = ['../staff/out/staff_v1.vrm', '../out/minase_v3.vrm', '../kanamori/out/kanamori_v1.vrm']
assert len(bones(doc)) == 52 and all(bones(model(f)[0]) == bones(doc) for f in files)
schemas = {f.name: json.loads(f.read_text()) for f in Path('../staff/.cache/schemas').glob('*.schema.json')}
reg = Registry().with_resources(
    (name, Resource.from_contents(s, default_specification=DRAFT4)) for name, s in schemas.items()
)
Draft4Validator(schemas['VRMC_vrm.schema.json'], registry=reg).validate(vrm)
expr = vrm['expressions']['preset'] | vrm['expressions']['custom']
for key, e in expr.items():
    for b in e['morphTargetBinds']:
        mesh = doc['meshes'][doc['nodes'][b['node']]['mesh']]
        target = mesh['extras']['targetNames'][b['index']]
        assert target == key or key == 'blink' and target in ('blinkLeft', 'blinkRight')
        assert all(len(p['targets']) > b['index'] for p in mesh['primitives'])
takes = doc['extras']['policePerformance']['takes']
assert set(takes) == {v['name'] for v in glb['animations']}


def read(index):
    a = doc['accessors'][index]
    b = doc['bufferViews'][a['bufferView']]
    return np.frombuffer(
        binary,
        {5126: '<f4', 5121: 'u1', 5123: '<u2'}[a['componentType']],
        offset=b['byteOffset'],
        count=a['count'] * {'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']],
    ).reshape(a['count'], -1)


def getpart(tag):
    chunk = []
    for mesh in doc['meshes']:
        if not mesh['name'].startswith(tag):
            continue
        for p in mesh['primitives']:
            if doc['materials'][p['material']]['name'] == 'Contour':
                continue
            a = p['attributes']
            chunk.append([read(a[k]) for k in ['POSITION', 'JOINTS_0', 'WEIGHTS_0']])
    pos, j, w = [np.vstack(m) for m in zip(*chunk)]
    return np.column_stack((pos, np.ones(len(pos)))), j, w / 65535


def skin(part, mat):
    p, j, w = part
    return np.einsum('njxy,ny,nj->nx', mat[j, :3], p, w)


def rotation(x, y, z, w):
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]


rig = doc['skins'][0]
ibm = read(rig['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
assert rig['joints'] == list(range(52))
names = [n['name'] for n in doc['nodes'][:52]]
parent = {i: j for j, n in enumerate(doc['nodes'][:52]) for i in n.get('children', [])}
palms = getpart('12 /')
feet = getpart('18 /')
pos = [doc['accessors'][p['attributes']['POSITION']] for m in doc['meshes'] for p in m['primitives']]
height = max(a['max'][1] for a in pos) - min(a['min'][1] for a in pos)
report = {
    'schemas': ['VRMC_vrm 1.0'],
    'sameHumanoidParentsAs': files,
    'humanBones': len(names),
    'heightMetres': height,
    'triangles': sum(
        doc['accessors'][p['indices']]['count'] // 3 for m in doc['meshes'] for p in m['primitives']
    ),
    'expressions': list(expr),
    'clips': {},
}
for key, take in takes.items():
    count = take['frames'] + 1
    tracks = {}
    peak = 0.0
    for name, values in take['tracks']:
        width = {'@': 3, '$': 1}.get(name[0], 4)
        a = np.array(values).reshape(-1, width)
        assert np.isfinite(a).all() and len(a) in [1, count]
        tracks[name] = np.broadcast_to(a, (count, width))
        if width == 4:
            assert np.max(abs(np.linalg.norm(a, axis=1) - 1)) < 1e-5
            if len(a) > 1:
                peak = max(peak, np.degrees(2 * np.arccos(np.clip(abs((a[1:] * a[:-1]).sum(1)), 0, 1))).max())
        if width == 1:
            assert name[1:] in expr and a.min() >= 0 and a.max() <= 1
    m = np.tile(np.eye(4), (52, 1, 1))
    floor = []
    tablet = []
    head = []
    for i in range(count):
        for j, n in enumerate(names):
            m[j, :3, 3] = tracks['@hips'][i] if not j else doc['nodes'][j]['translation']
            m[j, :3, :3] = rotation(*tracks[n][i]) if n in tracks else np.eye(3)
            if j in parent:
                m[j] = m[parent[j]] @ m[j]
        skinning = m @ ibm
        head.append(m[names.index('head'), 1, 3])
        low = skin(feet, skinning)[:, 1].min()
        floor.append(low)
        if key == 'Tablet':
            pts = skin(palms, skinning) - tracks['@tablet'][i]
            for s in [-1, 1]:
                q = abs(pts[pts[:, 0] * s > 0]) - [0.128, 0.077, 0.007]
                tablet.append((np.linalg.norm(q.clip(0), axis=1) + np.minimum(0, q.max(1))).min())
    r = {
        'samples': count,
        'largestJointStepDeg': round(peak, 3),
        'maxPlantedSoleErrorMm': round(max(abs(np.array(floor))) * 1e3, 3),
        'headHeightMinM': round(min(head), 4),
        'forwardMetres': round(float(np.ptp(tracks['@hips'][:, 2])), 4),
    }
    if tablet:
        r['handVertexToBoxMm'] = [round(f(v * 1e3 for v in tablet), 4) for f in [min, max]]
    assert r['maxPlantedSoleErrorMm'] < 1, (key, 'sole height', r)
    assert r['largestJointStepDeg'] < 12, (key, 'joint jump', r)
    if tablet:
        # Signed distance to the enclosing box. A negative value puts a hand inside it.
        assert min(tablet) > -0.0001 and max(tablet) < 0.001, (key, 'tablet grip', r)
    print(key, r)
    report['clips'][key] = r
Path('out/checks.json').write_text(json.dumps(report, indent=2) + '\n')
