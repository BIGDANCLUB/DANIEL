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
    meal=V7['extras']['minasePerformance']['takes']['Itadakimasu']['tracks']
    spoon=[[n,a if len(a)==4 else a[120:124]] for n,a in meal if n in names and n!='hips']
    study={k:track_sample(k,f) for k,f in [('Waiting',0),('Walk',4),('Turn',22),('RaiseHand',33)]}
    return dict(spec=spec,take=dict(tracks=tracks,spoon=spoon,study=study))

def track_sample(take,frame):
    tracks=V7['extras']['minasePerformance']['takes'][take]['tracks']
    return [[n,a if len(a)==4 else a[4*frame:4*frame+4]] for n,a in tracks if n in names]
@lru_cache
def matrices(sweep=(),samples=()):
    clips={}
    for take,frame in samples:
        clips[f'{take}_{frame}']=track_sample(take,frame)
    payload=json.dumps(dict(bones=bones,sweep=sweep,clips=clips,**settings()))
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
    if mode=='spoon':return ('seatDrape','spoonHold')
    return ()
def channels(mode):
    if '/' not in mode:return {k:1. for k in morphs(mode)}
    m1,m2,j,n=mode.split('/')
    amount=int(j)/int(n)
    w=defaultdict(float)
    for m,weight in ((m1,1-amount),(m2,amount)):
        for k in morphs(m):w[k]+=weight
    return w

def posed(p,mode):
    P=np.array(p.p)
    for k,t in channels(mode).items():
        for j,d in p.morph.get(k,{}).items():P[j]+=d*t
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

def correct(part,mode,key,ids,goals,fade=1):
    """Invert linear skinning at a set of target points, one delta per control vertex."""
    p=np.asarray(part.p)[ids]
    frame=skinmat(part,mode)[ids]
    delta=np.linalg.solve(frame[:,:,:3],(goals-frame[:,:,3])[...,None]).squeeze(-1)-p
    for i,d in zip(ids,delta*fade):
        if np.dot(d,d)>1e-10:part.morph[key][int(i)]=d.copy()

def round_joint(p,mode,key,bone,radius,strength):
    # Scale compensation from the polar factor of each vertex's blended frame.
    P=np.asarray(p.p)
    axis=1 if p.tile=='leg' else 0
    d=np.abs(P[:,axis]-J[bone,axis])
    ids=np.flatnonzero(d<radius)
    mat=skinmat(p,mode)[ids,:,:3]
    u,_,vt=np.linalg.svd(mat)
    radial=P[ids]-J[bone]
    radial[:,axis]=0
    w=np.cos(d[ids]*pi/(2*radius))**2*strength
    diff=np.einsum('nij,nj->ni',u@vt-mat,radial)
    delta=np.linalg.solve(mat,diff[...,None]).squeeze(-1)
    for i,v in zip(ids,w[:,None]*delta):
        if v@v>1e-8:p.morph[key][int(i)]=v.copy()

def wheel_cap(part,side):
    # Redirect the sleeve-to-deltoid rings through the forward reach. The
    # centre line turns 90 degrees while the radial frame also twists 45°.
    sign=1 if side==0 else -1
    sym=np.array([sign,1,1])
    base=posed(part,'drive')[:40]*sym
    end=posed(part,'drive')[21*40:22*40]*sym
    a=np.arange(40)*tau/40
    c,s=np.cos(a),np.sin(a)
    # Cubic control sections outside the facing and below the upper arm.
    first=base.copy()
    first[:,0]+=39-22*np.maximum(0,c)
    first[:,1]+=14
    first[:,2]+=2+6*c
    mid=np.stack([117-34*c-14*s,1314-38*s,28+27*c],axis=-1)
    guide=np.stack([117-25*c-21*s,1317+21*c-25*s,54+3*c],axis=-1)
    result=[]
    for j in range(1,21):
        t=j/21
        u=1-t
        row=u**4*base+4*t*u**3*first+6*t*t*u*u*mid+4*t**3*u*guide+t**4*end
        result.extend(row*sym)
    strip=np.concatenate([base[None]*sym,np.reshape(result,(-1,40,3)),end[None]*sym])
    q=strip[1:-1]
    for _ in range(64):
        q+=((np.roll(q,1,axis=1)+np.roll(q,-1,axis=1)+strip[:-2]+strip[2:])/4-q)*(.12+.8*np.maximum(0,c))[:,None]
    correct(part,'drive','wheelGrip',np.arange(40,21*40),q.reshape(-1,3))

def grip_web(p):
    # Keep the thenar web just tangent to the reference rim.
    q=posed(p,'drive')
    gap=torus(q)
    ids=np.flatnonzero((gap<.61)&(np.abs(np.array(p.p)[:,0])-J[9,0]<54))
    if not len(ids):return
    n=np.column_stack([(torus(q[ids]+d)-torus(q[ids]-d))/.02 for d in np.eye(3)*.01])
    target=q[ids]+n*((.61-gap[ids])*.91)[:,None]
    correct(p,'drive','wheelGrip',ids,target)

def pose_keys():
    for side,p in enumerate([p for p in parts if p.tile=='arm']):
        offset=24*side
        wheel_cap(p,side)
        grip_web(p)
        for mode,name in [('drive','wheelGrip'),('spoon','spoonHold')]:
            round_joint(p,mode,name,8+offset,54,.94)
            round_joint(p,mode,name,9+offset,23,.80)
        # A slight ease at the seat-side wrist in the two seated poses.
        round_joint(p,'drive','seatDrape',9+offset,14,.17)
    for side,p in enumerate([p for p in parts if p.tile=='leg']):
        round_joint(p,'chair','seatDrape',26+24*side,60,.81)
