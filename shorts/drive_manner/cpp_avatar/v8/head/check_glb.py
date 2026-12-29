"""Read back GLB accessors, joint positions, vertex weights, deltas and UVs."""
from mesh import *
import json,struct
from export import BONES,POS
from expression import KEYS
from collections import defaultdict

def read(preview=False):
    a=(OUT/'.preview.glb' if preview else MODEL.with_suffix('.glb')).read_bytes()
    assert struct.unpack('<4sII',a[:12])==(b'glTF',2,len(a))
    n=struct.unpack_from('<I',a,12)[0]
    doc=json.loads(a[20:n+20])
    binary=a[n+28:]
    def acc(i):
        spec=doc['accessors'][i]
        view=doc['bufferViews'][spec['bufferView']]
        segment=memoryview(binary)[view['byteOffset']:view['byteOffset']+view['byteLength']]
        vals=np.frombuffer(segment,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[spec['componentType']])
        return vals.reshape(spec['count'],-1)
    return doc,acc
def check():
    from face import GAZE_RANGE, PIVOT_X, EYE_DEPTH
    doc,acc=read()
    assert doc['nodes'][:len(BONES)]==BONES
    bind=acc(doc['skins'][0]['inverseBindMatrices'])
    assert np.allclose(bind[:,12:15],-POS,atol=1.e-7)
    names=set()
    total=0
    used=defaultdict(float)
    top=0
    for m in doc['meshes']:
        label=m['name']
        p=m['primitives'][0]
        x={k:acc(v) for k,v in p['attributes'].items()}
        assert all(np.isfinite(v).all() for v in x.values())
        assert np.allclose(x['WEIGHTS_0'].sum(1),1.)
        assert np.min(x['WEIGHTS_0'])>=0.
        assert x['JOINTS_0'].max()<len(BONES)
        assert np.max(np.abs(np.linalg.norm(x['NORMAL'],axis=1)-1.))<1.e-5,label
        assert x['TEXCOORD_0'].min()>=0 and x['TEXCOORD_0'].max()<=1,label
        for j in np.unique(x['JOINTS_0']):
            used[BONES[j]['name']]+=float(x['WEIGHTS_0'][x['JOINTS_0']==j].sum())
        keys=m.get('extras',{}).get('targetNames',[])
        names.update(keys)
        P=x['POSITION']
        if label=='Iris':
            centre=P[np.linalg.norm(x['TEXCOORD_0']-.5,axis=1)<1e-6]
            assert len(centre)==2
            assert abs(centre[0,1]-centre[1,1])<1.e-6
            # Ground truth for the neutral sight rays is the pair of disc centres,
            # not the normals at the edges of these concave, stylised irises.
            pivot=centre.copy().astype(float)
            pivot[:,0]=np.sign(centre[:,0])*PIVOT_X*S
            pivot[:,2]-=EYE_DEPTH*S
            target=centre+(centre-pivot)*GAZE_RANGE/EYE_DEPTH
            assert np.linalg.norm(target[0]-target[1])<.000002
            assert abs(float(target[0,2]-centre[0,2])-1.5)<1.e-6
            print('Fixation (m)',target.mean(0).round(6))
        for target in p.get('targets',[]):
            assert np.isfinite(acc(target['POSITION'])).all()
            assert acc(target['POSITION']).shape==P.shape
        assert len(keys)==len(p.get('targets',[]))
        f=acc(p['indices']).reshape(-1,3)
        assert len(np.unique(f))==len(P)
        total+=len(f)
        top=max(top,float(P[:,1].max()))
        if label=='Face':
            bottom=float(P[:,1].min())
            blinking={name:acc(target['POSITION']) for name,target in zip(keys,p['targets'])}
            assert np.allclose(blinking['blink'],blinking['blinkLeft']+blinking['blinkRight'])
        a,b,c=P[f].transpose(1,0,2)
        assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>0.,label
    assert names==set(KEYS+['seatDrape']),names
    assert total==json.loads(report('counts').read_text())['total']['triangulated']
    assert all(used[k]>0 for k in ['neck','head','leftPendant','rightPendant','HairNape','HairMid','HairEnds','HairTip'])
    assert .245<top-bottom<.255
    assert abs(bottom-(1.40948+.0025*SOFT))<.00001
    assert abs(GAZE_RANGE*S-1.5)<1.e-6
    assert abs(top-1.657)<.0001,top
    print(len(BONES),'bones,',len(names),'targets,',total,'triangles, top',top,'chin',bottom)
    return doc,acc
if __name__=='__main__':check()
