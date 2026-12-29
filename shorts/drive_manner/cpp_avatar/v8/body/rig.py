from mesh import *
from functools import lru_cache
import subprocess

@lru_cache
def settings():
    car=readjson(ROOT/'../../../exit3d/out/mob2_compact.glb')
    vehicle=next(o['extras'] for o in car['nodes'] if o.get('name')=='World')
    spec={k:vehicle[k] for k in ('driver_hip','steering_center','steering_axis','steering_radius')}
    tracks=V7['extras']['minasePerformance']['takes']['Drive']['tracks']
    tracks=[[n,a if len(a)==4 else a[144:148]] for n,a in tracks if n.endswith(('Leg','Foot'))]
    return dict(spec=spec,take=dict(tracks=tracks))
@lru_cache
def matrices():
    payload=json.dumps(dict(bones=bones,**settings()))
    frames=json.loads(subprocess.check_output(['node','frame.mjs'],input=payload,text=True,cwd=ROOT))
    ret={}
    for mode,v in frames.items():
        a=np.array(v).reshape(-1,4,4).transpose(0,2,1)
        a[:,:3,3]*=1000
        ret[mode]=a[:,:3]
    return ret
def skinmat(p,mode):
    W=np.zeros((len(p.p),len(bones)))
    for i,w in enumerate(p.w):
        for j,val in w.items():W[i,j]=val
    return (W@matrices()[mode].reshape(len(bones),12)).reshape(-1,3,4)
def morphs(mode):
    if mode=='drive':return ('seatDrape','wheelGrip')
    if mode=='chair':return ('seatDrape',)
    return ()
def posed(p,mode):
    P=np.array(p.p)
    for k in morphs(mode):
        for j,d in p.morph.get(k,{}).items():P[j]+=d
    if mode=='T':return P
    M=skinmat(p,mode)
    return np.einsum('nij,nj->ni',M[:,:,:3],P)+M[:,:,3]
def torus(P):
    spec=settings()['spec']
    C=(np.array(spec['steering_center'])-spec['driver_hip'])*1000+J[0]
    V=P-C
    axis=np.array(spec['steering_axis'])
    d=V@axis
    radius=np.linalg.norm(V-d[:,None]*axis,axis=1)
    return np.hypot(d,radius-1000*spec['steering_radius'])-16.8
