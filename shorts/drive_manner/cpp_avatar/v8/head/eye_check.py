"""Read back B. Use --base path/to/F1.glb to check the edit boundary."""
from pathlib import Path
from itertools import product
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


def projected_gap(points, triangles):
    """Distance along +Z to the visible part of a mesh at each sample xy."""
    # Bin points along x. Only a narrow run can lie inside a given triangle.
    order = np.argsort(points[:,0])
    xs = points[order,0]
    lo = triangles.min(axis=1)
    hi = triangles.max(axis=1)
    start = xs.searchsorted(lo[:,0]-1.e-8)
    stop = xs.searchsorted(hi[:,0]+1.e-8, side='right')
    count = stop-start
    faces = np.repeat(np.arange(len(count)),count)
    sample = order[np.arange(count.sum())+(stop-count.cumsum())[faces]]
    y = points[sample,1]
    valid = (lo[faces,1] <= y) & (y <= hi[faces,1])
    sample = sample[valid]
    a,b,c = triangles[faces[valid]].transpose((1,0,2))
    d = points[sample]-a
    b -= a
    c -= a
    def det(p,q):
        return p[:,0]*q[:,1]-p[:,1]*q[:,0]
    den = det(b,c)
    den[abs(den)<1.e-12] = np.nan
    u,v = det(d,c)/den,det(b,d)/den
    inside = (u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.+1.e-8)
    out = np.full(len(points), np.inf)
    np.minimum.at(out,sample[inside],(d[:,2]-u*b[:,2]-v*c[:,2])[inside])
    return out


def poses(data):
    doc,access = data
    mesh = {}
    tris = {}
    for m in doc['meshes']:
        name = m['name']
        if name not in EYE:continue
        p=m['primitives'][0]
        rest=access(p['attributes']['POSITION'])
        xyz=(rest-[0,Y0,0])/(S,-S,S)
        delta={k:access(v['POSITION'])/(S,-S,S) for k,v in zip(m['extras']['targetNames'],p['targets'])}
        mesh[name]=(xyz,delta)
        indices=access(p['indices']).reshape(-1,3)
        if name=='Face':
            x,y,z=xyz.T
            mask=(y>182)&(y<291)&(abs(x)<100)&(abs(x)>7)&(z>60)
            indices=indices[mask[indices].all(1)]
        if name=='EyeWhite':
            uv=access(p['attributes']['TEXCOORD_0'])
            # Exclude the thin tear film, which sits in front of the sclera.
            indices=indices[(uv[indices,1]<.90).all(1)]
        tris[name]=indices

    def morph(name, pose):
        xyz,delta=mesh[name]
        p=xyz.copy()
        for k,w in pose.items():
            if k in delta:p+=w*delta[k]
        return p

    results={}
    def extreme(name,value,pose,maximum=False):
        if name not in results or (value>results[name][0] if maximum else value<results[name][0]):
            results[name]=(float(value),pose)

    expressions=[{},*({k:1.} for k in VOWELS+EMOTION+BLINK)]
    expressions.extend({'smile':s, 'blink':b}
                       for s,b in product((0.,.5,1.),(.25,.5,.75,.9,.98,1.)) if s or b!=1.)
    expressions.extend({'smile':1.,k:1.} for k in BLINK[1:])
    # Transitions to and from the most deeply lowered pose.
    expressions.extend({'relaxed':w, k:1.-w}
                       for w,k in product((.25,.5,.75),('blink','smile','surprised','angry')))
    gazes=[{},*({k:1.} for k in LOOK)]
    gazes.extend({v:1.,h:1.} for v,h in product(LOOK[:2],LOOK[2:]))
    combos=0
    for expression in expressions:
        lashes=morph('Lash',expression)
        line=morph('LidLine',expression)
        hair=np.concatenate([lashes,line[line[:,1]<275]])
        skin=morph('Face',expression)[tris['Face']]
        white=morph('EyeWhite',expression)[tris['EyeWhite']]
        for gaze in gazes:
            pose=expression|gaze
            disk=morph('Iris',pose)
            iris=disk[tris['Iris']]
            lights=morph('EyeShine',pose)
            # Sample the triangle centres as well as vertices of the painted disc.
            samples=np.vstack([disk,iris.mean(axis=1)])
            gap=projected_gap(lights,iris)*S*1000
            assert np.isfinite(gap).all(),('outside iris',pose)
            extreme('glint_to_iris_min_mm',gap.min(),pose)
            extreme('glint_to_iris_max_mm',gap.max(),pose,True)
            extreme('lash_to_iris_min_mm',projected_gap(hair,iris).min()*S*1000,pose)
            for label,points in [('glint',lights),('iris',samples)]:
                depth=projected_gap(points,skin)
                covered=np.isfinite(depth)
                if covered.any():
                    extreme('lid_to_'+label+'_min_mm',-depth[covered].max()*S*1000,pose)
                if label=='iris' and not covered.all():
                    gap=projected_gap(points[~covered],white)
                    assert np.isfinite(gap).all(),('outside sclera',pose)
                    extreme('iris_to_sclera_min_mm',gap.min()*S*1000,pose)
                # Both complete closures and one-sided winks. The tiny seam of
                # the rolled rims must be masked by the upper lash at full blink.
                if any(pose.get(k)==1. for k in BLINK+['closedSmile','smilingEyes','delight']):
                    closed=np.ones(len(points),bool)
                    if 'blinkLeft' in pose:closed=points[:,0]>0
                    if 'blinkRight' in pose:closed=points[:,0]<0
                    lid=depth[closed]
                    if not np.isfinite(lid).all():
                        lid=np.minimum(lid,projected_gap(points[closed],lashes[tris['Lash']]))
                    extreme('closed_to_'+label+'_min_mm',-lid.max()*S*1000,pose)
            combos+=1
    return dict(poses=combos,expression_settings=len(expressions),gaze_settings=len(gazes),
                checks={k:{'mm':round(v,5),'pose':p} for k,(v,p) in results.items()})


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
    report['geometry']=poses(data)
    print(json.dumps(report,indent=2))
    for check,measurement in report['geometry']['checks'].items():
        assert measurement['mm']>0.,(check,measurement)

if __name__=='__main__':main()
