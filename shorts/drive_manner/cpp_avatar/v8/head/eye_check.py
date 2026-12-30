"""Read back B. Check the archived GLB and optionally the assembled performance."""
from pathlib import Path
from itertools import product, combinations
from argparse import ArgumentParser
from hashlib import sha256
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


def poses(data, extended=False):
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
            # Orthographic side views also need the bridge and temple between
            # the far eye and the camera. Only the frontal depth test below
            # should ignore the back of the head through an open aperture.
            full_face=indices[((y>172)&(y<293))[indices].all(1)]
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
    if extended:
        # Crossfade the different eyelids. The five vowels and press have the
        # neutral eye shape. Single-key poses above also cover both winks.
        states=['','blink',*(s for s in EMOTION if s!='press')]
        for a,b in combinations(states,2):
            for t in (.25,.5,.75):
                pair={a:t,b:1.-t}
                pair.pop('',None)
                if pair not in expressions:expressions.append(pair)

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
    report=dict(poses=combos,expression_settings=len(expressions),gaze_settings=len(gazes),
                checks={k:{'mm':round(v,5),'pose':p} for k,(v,p) in results.items()})
    if extended:report['views']=check_views(morph,tris|{'Face':full_face},gazes)
    return report


def check_views(morph,tris,gazes):
    # Orthographic front, three-quarter and grazing sight lines. Verify that
    # any glint still visible in the aperture is backed by the iris itself.
    angles=[0,32,-32,35,-35,65,-65,85,-85,90,-90]
    cases=[{},*({k:1.} for k in BLINK+EMOTION if k!='press')]
    cases.extend({'blink':b,'smile':s} for s,b in product((0.,.5,1.),(.4,.8,.98,1.)))
    count=visible=0
    for a in angles:
        co,si=np.cos(np.deg2rad(a)),np.sin(np.deg2rad(a))
        rotate=np.array([[co,0,si],[0,1,0],[-si,0,co]])
        def facing(name,pose):
            tri=(morph(name,pose)@rotate)[tris[name]]
            ab,ac=(tri[:,1:]-tri[:,:1]).transpose(1,0,2)
            return tri[np.cross(ab,ac)[:,2]<0]
        for q in cases:
            lid=facing('Face',q)
            hair=facing('Lash',q)
            white=facing('EyeWhite',q)
            for gaze in gazes:
                pose=q|gaze
                count+=1
                shine=facing('EyeShine',pose)
                if not len(shine):continue
                points=np.unique(shine.reshape(-1,3),axis=0)
                for surface in (lid,hair,white):
                    points=points[projected_gap(points,surface)>0.]
                    if not len(points):break
                if not len(points):continue
                assert not any(q.get(k)==1 for k in ('blink','delight','smilingEyes','closedSmile')),(a,q)
                gap=projected_gap(points,facing('Iris',pose))
                assert np.isfinite(gap).all(),('floating shine',a,pose)
                visible+=1
    return dict(angles=angles,tests=count,glints_visible_in=visible,unbacked_glints=0)


def main():
    parser = ArgumentParser()
    parser.add_argument('--base',type=Path)
    parser.add_argument('--assembled',type=Path,help='Also check the merged VRM in its final coordinates')
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--b',action='store_true')
    parser.add_argument('--extended',action='store_true')
    args=parser.parse_args()
    path = OUT/'.preview.glb' if args.preview else HERE/'head_b.glb'
    data = read(source=path)
    report = {'sha256':sha256(path.read_bytes()).hexdigest(),'validator':validator(path)}
    if args.base:
        report[args.base.stem]=unchanged(args.base,data)
    report['geometry']=poses(data,args.extended)
    if args.assembled:
        merged=read(source=args.assembled)
        vrm=merged[0]['extensions']['VRMC_vrm']
        groups=vrm['expressions']
        assignments={k:e['morphTargetBinds'] for g in groups.values() for k,e in g.items()}
        assert all(assignments.get(k) for k in KEYS)
        report['assembled']={'sha256':sha256(args.assembled.read_bytes()).hexdigest(),
                             'bound_expressions':len(KEYS),'geometry':poses(merged,args.extended)}
    print(json.dumps(report,indent=2))
    for version in [report]+([report['assembled']] if args.assembled else []):
        for check,measurement in version['geometry']['checks'].items():
            assert measurement['mm']>0.,(check,measurement)

if __name__=='__main__':main()
