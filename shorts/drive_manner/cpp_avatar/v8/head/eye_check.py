"""Read back B. Use --base path/to/F1.glb to check the edit boundary."""
from pathlib import Path
from argparse import ArgumentParser
import subprocess
import json
import numpy as np

from mesh import HERE, OUT, S, Y0
from check_glb import read
from expression import KEYS, LOOK, BLINK, VOWELS, EMOTION

EYE = {'Face','Iris','EyeShine','EyeWhite','Lash','Brow','LidLine'}


def validator(path):
    script = """
    const fs = require('node:fs')
    const validator = require('../../staff/.cache/node_modules/gltf-validator')
    validator.validateBytes(new Uint8Array(fs.readFileSync(process.argv[1]))).then(report => {
        const {numErrors, numWarnings, messages} = report.issues
        if (numErrors || numWarnings) console.error(messages.filter(m => m.severity < 2))
        console.log(JSON.stringify({version:validator.version(), numErrors, numWarnings}))
    })"""
    result = json.loads(subprocess.check_output(['node','-e',script,str(path)],cwd=HERE))
    assert result['numErrors']==0, result
    return result


def unchanged(base, current):
    doc0, old = read(source=base)
    doc, acc = current
    assert doc['nodes']==doc0['nodes'] and doc['skins']==doc0['skins']
    assert np.array_equal(acc(doc['skins'][0]['inverseBindMatrices']),
                          old(doc0['skins'][0]['inverseBindMatrices']))
    for field in ('meshes','materials'):
        assert [m['name'] for m in doc[field]]==[m['name'] for m in doc0[field]]
    for m,n in zip(doc['meshes'],doc0['meshes']):
        label = m['name']
        p,q = m['primitives'][0],n['primitives'][0]
        assert p['material']==q['material'] and m.get('extras')==n.get('extras'),label
        assert m.get('weights')==n.get('weights')
        assert np.array_equal(acc(p['indices']),old(q['indices'])),label
        a,b = p['attributes'],q['attributes']
        assert a.keys()==b.keys()
        for k in a:
            if label in EYE and k in ('POSITION','NORMAL','COLOR_0'):
                continue
            assert np.array_equal(acc(a[k]),old(b[k])),(label,k)
        origin = (old(b['POSITION'])-[0,Y0,0])/(S,-S,S)
        x,y,z = origin.T
        protect = np.ones(len(x),dtype=bool)
        if label=='Face':
            protect = (abs(x)<17)|(abs(x)>93)|(y<210)|(y>270)|(z<80)
        elif label=='LidLine':
            protect = y>285  # The nose shares this material.
        elif label in EYE:
            continue
        for d,e in [(a,b),*zip(p.get('targets',[]),q.get('targets',[]))]:
            assert np.array_equal(acc(d['POSITION'])[protect],old(e['POSITION'])[protect]),label
            if label not in EYE and 'NORMAL' in d:
                assert np.array_equal(acc(d['NORMAL']),old(e['NORMAL'])),label
    return {'mesh_count':len(doc['meshes']),'bone_count':len(doc['skins'][0]['joints']),
            'expression_count':len(KEYS),'matching_uv_indices_bindings_and_names':True,
            'matching_non_eye_positions_and_morphs':True}


def main():
    parser = ArgumentParser()
    parser.add_argument('--base',type=Path)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--b',action='store_true')
    args=parser.parse_args()
    path = OUT/'.preview.glb' if args.preview else HERE/'head_b.glb'
    data = read(source=path)
    report = {'validator':validator(path)}
    if args.base:
        report['F1']=unchanged(args.base,data)
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
