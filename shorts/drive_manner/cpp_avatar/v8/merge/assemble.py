"""頭（head.glb）と体（body.glb）を、v7 の骨組み・ゆれ物・動き・表情の名前にのせて、1つの VRM にする。
python3 assemble.py [出力先]   … 骨は v7 のノードをそのまま使う。表情は、同じ名前のモーフを持つ全メッシュに結ぶ。"""
import json, struct, sys, copy
import numpy as np
import os
OUT = sys.argv[1] if len(sys.argv) > 1 else '../../out/minase_v8.vrm'; HEAD = sys.argv[2] if len(sys.argv) > 2 else '../head/head.glb'; HAIR = '../hair/hair.glb'; PARTS = [HEAD, '../body/body.glb'] + ([HAIR] if os.path.exists(HAIR) else [])     # hair.glb があれば、頭の側の髪は使わない
def rd(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
V, _ = rd('../../out/minase_v7.vrm'); mesh0 = min(i for i, n in enumerate(V['nodes']) if 'mesh' in n); nodes = [copy.deepcopy(n) for n in V['nodes'][:mesh0]]; assert not any('mesh' in n for n in nodes)
name = {n['name']: i for i, n in enumerate(nodes)}; G = dict(asset={'version': '2.0', 'generator': 'Minase v8'}, scene=0, nodes=nodes, meshes=[], skins=[], materials=[], textures=[], images=[], samplers=[], accessors=[], bufferViews=[]); B = bytearray(); warn = []
def world(N):
    par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; W = {}
    for i, n in enumerate(N):
        p = np.zeros(3); k = i
        while k is not None: p = p + np.array(N[k].get('translation', [0, 0, 0])); k = par.get(k)
        W[n.get('name')] = p
    return W
WV = world(nodes); names = {}
for f in PARTS:
    g, b = rd(f)
    if f == HEAD and '--raw' not in sys.argv: import soft, neck; b = neck.apply(g, soft.apply(g, b))
    if f == HAIR and '--raw' not in sys.argv: import fringe, side, bangs; b = bangs.apply(g, side.apply(g, fringe.apply(g, b)), b)
    if f == HAIR and '--bezier' in sys.argv: import bezier; b = bezier.apply(g, b)
    if f.endswith('body.glb') and '--raw' not in sys.argv: import shape, neck; b = neck.apply(g, shape.apply(g, b))
    o = {k: len(G[k]) for k in ('accessors', 'bufferViews', 'materials', 'textures', 'images', 'samplers', 'meshes', 'skins')}; WP = world(g['nodes'])
    for v in g['bufferViews']:
        a = v.get('byteOffset', 0); d = b[a:a + v['byteLength']]; B += b'\0' * (-len(B) % 4); w = {**v, 'buffer': 0, 'byteOffset': len(B)}; B += d; G['bufferViews'].append(w)
    for a in g['accessors']:
        a = copy.deepcopy(a); 
        if 'bufferView' in a: a['bufferView'] += o['bufferViews']
        if 'sparse' in a: a['sparse']['indices']['bufferView'] += o['bufferViews']; a['sparse']['values']['bufferView'] += o['bufferViews']
        G['accessors'].append(a)
    G['samplers'] += g.get('samplers', []); G['images'] += [{**m, 'bufferView': m['bufferView'] + o['bufferViews']} for m in g.get('images', [])]
    G['textures'] += [{**t, 'source': t['source'] + o['images'], **({'sampler': t['sampler'] + o['samplers']} if 'sampler' in t else {})} for t in g.get('textures', [])]
    def tex(x):
        if isinstance(x, dict):
            for k, q in x.items():
                if k.endswith('Texture') and isinstance(q, dict): q['index'] += o['textures']
                else: tex(q)
    for m in g['materials']: m = copy.deepcopy(m); tex(m); G['materials'].append(m)
    for s in g['skins']:
        J = [g['nodes'][j]['name'] for j in s['joints']]; miss = [j for j in J if j not in name]; assert not miss, miss
        for j in J:
            e = np.abs(WP[j] - WV[j]).max()
            if e > 2e-4: warn.append(f'{f} {j} が {e * 1000:.1f}mm ちがう')
        G['skins'].append({'joints': [name[j] for j in J], 'inverseBindMatrices': s['inverseBindMatrices'] + o['accessors'], 'skeleton': name['hips']})
    for n in g['nodes']:
        if 'mesh' not in n: continue
        m = copy.deepcopy(g['meshes'][n['mesh']])
        if len(PARTS) == 3 and f == HEAD and all(g['materials'][p['material']]['name'].startswith('Hair') for p in m['primitives']): continue
        for p in m['primitives']:
            p['attributes'] = {k: v + o['accessors'] for k, v in p['attributes'].items()}; p['material'] += o['materials']
            if 'indices' in p: p['indices'] += o['accessors']
            for t in p.get('targets', []):
                for k in t: t[k] += o['accessors']
        tn = (m.get('extras') or {}).get('targetNames') or (p.get('extras') or {}).get('targetNames') or []; i = len(G['nodes']); names[i] = tn
        if m['primitives'][0].get('targets'): m['weights'] = [0.] * len(m['primitives'][0]['targets']); assert len(tn) == len(m['weights']), (n['name'], len(tn), len(m['weights']))
        assert 'skin' in n, n['name']; G['meshes'].append(m); G['nodes'].append({'name': n['name'], 'mesh': len(G['meshes']) - 1, 'skin': n['skin'] + o['skins']})
X = copy.deepcopy(V['extensions']); vrm = X['VRMC_vrm']; none = []
for grp in ('preset', 'custom'):
    for k, e in vrm['expressions'][grp].items():
        e['morphTargetBinds'] = [{'node': i, 'index': t.index(k), 'weight': 1} for i, t in names.items() if k in t]
        if not e['morphTargetBinds']: none.append(k)
vrm['firstPerson'] = {'meshAnnotations': [{'node': i, 'type': 'both'} for i in names]}; vrm['meta'].pop('thumbnailImage', None); vrm['meta']['version'] = '8.0'
G['extensions'] = X; G['extras'] = V['extras']; G['extensionsUsed'] = ['VRMC_vrm', 'VRMC_springBone'] ; G['scenes'] = [{'name': 'Minase', 'nodes': [name['hips'], *names]}]
used = {k for m in G['materials'] for k in m.get('extensions', {})}; G['extensionsUsed'] += sorted(used)
for k in ('textures', 'images', 'samplers'):
    if not G[k]: del G[k]
B += b'\0' * (-len(B) % 4); G['buffers'] = [{'byteLength': len(B)}]; j = json.dumps(G, ensure_ascii=False, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
print(OUT, round((28 + len(j) + len(B)) / 1e6, 1), 'MB', 'メッシュ', len(names), '材質', len(G['materials'])); print('モーフのない表情', none); print('\n'.join(warn[:20]) or '骨の位置はすべて一致')
