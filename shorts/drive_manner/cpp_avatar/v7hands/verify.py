"""Compare to v6 directly, including attribute buffers and UV-seam duplicates."""
from vrm import ROOT,load,raw
import json
import numpy as np
from hashlib import sha256
base=ROOT.parent/'out'
j0,b0=load(base/'minase_v6.vrm')
j,b=load(base/'minase_v7.vrm')
def a0(k): return raw(j0,b0,k)
def a(k): return raw(j,b,k)
def view(doc,buf,i):
    v=doc['bufferViews'][i]
    start=v.get('byteOffset',0)
    return buf[start:start+v['byteLength']]

stats={}
for k in j0:
    if k not in ['accessors','bufferViews','buffers','nodes']:
        assert j0[k]==j[k],k
assert len(j['nodes'])==len(j0['nodes'])
assert len(j['accessors'])==len(j0['accessors'])
assert len(j['bufferViews'])==len(j0['bufferViews'])
assert len(j['extensions']['VRMC_vrm']['humanoid']['humanBones'])==52
for i,n in enumerate(j['nodes']):
    orig=j0['nodes'][i].copy()
    if i in [*range(10,25),*range(34,49)]:
        orig['translation']=n['translation']
        pos=-a(0)[i-1 if (i-10)%3 else (9 if i<30 else 33),12:15]
        assert np.allclose(pos+n['translation'],-a(0)[i,12:15],atol=1e-7)
    elif i<73:
        assert np.array_equal(a(0)[i],a0(0)[i])
    assert n==orig
stats.update(joints=len(j['skins'][0]['joints']),humanBones=52,retargetedFingerBones=30,
             unchangedMeshes=len(j['meshes'])-1,imagesUnchanged=len(j['images']))
for i in range(len(j['bufferViews'])):
    if i not in [0,*range(195,216)]:assert view(j,b,i)==view(j0,b0,i),i
for i in range(len(j['accessors'])):
    if i not in range(195,216):assert j['accessors'][i]==j0['accessors'][i]
wrist=-a(0)[9,12:15]
for outline,prim in zip([True,False],j['meshes'][8]['primitives']):
    name='outline' if outline else 'skin'
    att=prim['attributes']
    k=att['POSITION']
    v0=a0(k);f0=a0(prim['indices']).reshape(-1,3)
    v=a(k);f=a(prim['indices']).reshape(-1,3)
    cut=.0001 if outline else 0.
    kept=f0[(abs(v0[f0,0])-wrist[0]).min(1)<cut]
    ids,remap=np.unique(kept,return_inverse=True)
    assert np.array_equal(remap.reshape(-1,3),f[:len(kept)])
    morphs=[i for t in prim['targets'] for i in t.values()]
    for key in list(att.values())+morphs:
        assert np.array_equal(a0(key)[ids],a(key)[:len(ids)]),key
    for key in morphs:assert not np.any(a(key)[abs(v[:,0])>wrist[0]+.022])
    # Weld by position for the surface test, require identical skinning
    # and morphs across every split vertex on the wrist.
    joint=att['JOINTS_0'];weight=att['WEIGHTS_0']
    assert (a(weight).sum(1)==65535).all()
    coords,first,weld=np.unique(v,axis=0,return_index=True,return_inverse=True)
    weld=weld.ravel()
    idx=np.where(abs(v[:,0])>=wrist[0])[0]
    for key in [joint,weight]+morphs:
        assert np.array_equal(a(key)[idx],a(key)[first[weld[idx]]])
    edges=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
    edges=weld[edges[abs(v[edges,0]).max(1)>=wrist[0]]]
    unique,inv,count=np.unique(np.sort(edges,1),axis=0,return_inverse=True,return_counts=True)
    assert (count==2).all(),np.sum(count!=2)
    assert not np.bincount(inv.ravel(),np.sign(edges[:,0]-edges[:,1])).any()
    new=f[len(kept):]
    p,q,r=v[new].transpose(1,0,2)
    normals=np.cross(q-p,r-p)
    assert (np.sum(normals*a(att['NORMAL'])[new].mean(1),axis=1)>0).all()
    L,R=np.split(v[len(ids):],2)
    assert np.array_equal(L*[ -1,1,1],R)
    stats[name]=dict(retainedVertices=len(ids),retainedTriangles=len(kept),newTrianglesPerHand=len(new)//2,
                     newVerticesPerHandWithSeam=len(L),unpairedEdges=0,mirrored=True)
height=1610-float(a(19)[:,1].min())*1000
length=float(a(205)[:,0].max()-wrist[0])*1000
stats.update(hairlineApproxYmm=1610,chinYmm=1610-height,faceHeightMm=height,handLengthMm=length,
             v6LengthMm=float(a0(205)[:,0].max()-wrist[0])*1000,ratio=length/height)
assert .70<=length/height<=.78
stats['sha256']=sha256((base/'minase_v7.vrm').read_bytes()).hexdigest()
print(json.dumps(stats,indent=2))
(ROOT/'out/verified.json').write_text(json.dumps(stats,indent=2)+'\n')
