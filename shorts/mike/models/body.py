"""CC0 hm08 data reader. Authoring coordinates in cm, forward = -Y."""
import json,sys,math
from pathlib import Path
import numpy as np
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[3]/'_work/mike'
OUT=ROOT/'models'
TMP=OUT/'tmp'
TMP.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(OUT/'.deps'))
if __import__('os').getenv('MIKE_PREP')=='1':
    OUT=TMP/'next'
    OUT.mkdir(exist_ok=True)
MP=ROOT/'assets/mpfb_data'
MH=ROOT/'assets/mh_system'
SRC=ROOT/'turn/source'

def obj(path,group=None):
    v,t,f,u=[],[],[],[]
    g=''
    for s in path.read_text().splitlines():
        if s.startswith('v '): v.append(s.split()[1:4])
        elif s.startswith('vt '): t.append(s.split()[1:3])
        elif s.startswith('g '): g=s.split()[1]
        elif s.startswith('f ') and (not group or group==g):
            a=[a.split('/') for a in s.split()[1:]]
            f.append([int(i[0])-1 for i in a])
            u.extend([int(i[1])-1 for i in a])
    return np.array(v,float), f, np.array(t,float)[u]

base,F,UV=obj(MP/'3dobjs/base.obj','body')
F=np.array(F)
N=13380
groups=json.loads((MP/'mesh_metadata/basemesh_vertex_groups.json').read_text())
bones={k[10:]:v for k,v in json.loads((MP/'rigs/standard/rig.mixamo.json').read_text())['bones'].items()}
weights={k[10:]:np.array(v).reshape(-1,2) for k,v in json.loads((MP/'rigs/standard/weights.mixamo.json').read_text())['weights'].items()}
def ids(g):
    return np.concatenate([np.arange(a,b+1) for a,b in groups[g]])
def loc(v,k):
    if isinstance(k,str): return v[ids(k)].mean(0)
    return v[k.get('vertex_indices') if 'vertex_indices' in k else ids(k['cube_name'])].mean(0)
def joint(v,name,end='head'):
    return loc(v,bones[name][end])
def xyz(v):
    return v[:,[0,2,1]]*[10,-10,10]
@lru_cache(None)
def target(t):
    d=np.loadtxt(MP/'targets'/(t+'.target.gz'))
    a=np.zeros_like(base)
    a[d[:,0].astype(int)]=d[:,1:]
    return xyz(a)
def mix(v,terms):
    for k,w in terms.items():
        if w:
            for side in ('l','r') if '*' in k else ('',):
                v+=w*target(k.replace('*',side))
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def gauss(t):
    return np.exp(-t*t)
def form(name):
    fem=name in ('emily','npc_woman','npc_b')
    mike=name=='mike'
    sex='female' if fem else 'male'
    v=xyz(base)
    macro='macrodetails/'
    age={'npc_woman':.52,'npc_man':.31,'npc_a':.11}.get(name,0)
    for a,f in [('young',1-age),('old',age)]:
        mix(v,{macro+('african-' if name=='npc_a' else 'caucasian-')+sex+'-'+a:f})
        if mike: mix(v,{macro+'universal-male-young-maxmuscle-averageweight':.78*f,
                       macro+'universal-male-young-maxmuscle-maxweight':.22*f})
    if mike:
        mix(v,{'torso/torso-vshape-incr':.55,'torso/torso-muscle-pectoral-incr':.85,
             'torso/torso-muscle-dorsi-incr':.52,'arms/*-upperarm-muscle-incr':.52,
             'arms/*-lowerarm-muscle-incr':.45,'arms/*-upperarm-shoulder-muscle-incr':.56,
             'legs/*-upperleg-muscle-incr':.32,'neck/neck-scale-horiz-incr':.36})
    elif name=='emily':
        mix(v,{'breast/female-young-averagemuscle-averageweight-maxcup-maxfirmness':.51,
            'torso/measure-waist-circ-decr':.34,'hip/hip-scale-horiz-incr':.16,
            'buttocks/buttocks-volume-incr':.19})
    else:
        mix(v,{'eyes/*-eye-scale-incr':.49 if fem else .33,'eyes/*-eye-height2-incr':.25})
        if fem:
            mix(v,{'chin/chin-width-decr':.47,'breast/female-young-averagemuscle-averageweight-maxcup-averagefirmness':.39,
                   'hip/hip-scale-horiz-incr':.21,'neck/neck-scale-horiz-decr':.29,'mouth/mouth-angles-up':.19})
        if name=='npc_woman':
            mix(v,{'head/head-age-incr':.19,'cheek/*-cheek-trans-down':.56,'cheek/*-cheek-volume-incr':.25,
                   'mouth/mouth-laugh-lines-in':.41,'torso/measure-waist-circ-incr':.31})
        if name=='npc_b':
            mix(v,{'head/head-round':.22,'torso/measure-waist-circ-decr':.45,'cheek/*-cheek-bones-incr':.29})
        if name=='npc_man':
            mix(v,{'torso/measure-waist-circ-incr':.66,'head/head-fat-incr':.45,'head/head-round':.46})
        if name=='npc_a':
            mix(v,{'torso/torso-vshape-incr':.46,'arms/*-upperarm-muscle-incr':.36,
                   macro+'universal-male-young-maxmuscle-averageweight':.36})
    return v
HEIGHT=dict(mike=188,emily=172,npc_man=178,npc_woman=164,npc_a=182,npc_b=169)
def rotation(a,b):
    a=a/np.linalg.norm(a)
    b=b/np.linalg.norm(b)
    x,y,z=np.cross(a,b)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+k+k@k/(1+a@b)

def refine(v,name):
    hero=name=='mike'
    female=name in ('emily','npc_woman','npc_b')
    x,y,z=v.T.copy()
    s=np.sign(x); r=np.abs(x)
    p=v*[1,1,1]; p[:,0]=r
    a,e,h=[joint(v,'Left'+k) for k in ('Arm','ForeArm','Hand')]
    u=(e-a)/np.linalg.norm(e-a)
    f=(h-e)/np.linalg.norm(h-e)
    arm=smooth(((p-a)@u+6)/15)*smooth((r-a[0]+4)/9)*smooth((z-76)/12)
    arm=np.maximum(arm,smooth((r-a[0]-2)/9))*smooth((z-95)/10+r/10-2.15)
    d=(p-a)@u; g=(p-e)@f
    slope=.42 if female else .44
    q=np.array([slope,0,-np.sqrt(1-slope**2)])
    w=np.array([.59,-.055,-.805])
    elbow=a+q*np.linalg.norm(e-a)
    R=rotation(u,q); S=rotation(f,w)
    upper=(p-a)@R.T+a
    lower=(p-e)@S.T+elbow
    hand=h-e
    wr=hand@S.T+elbow
    rot=rotation(w,np.array([.54,.15,-.83]))
    lower+=((lower-wr)@(rot-np.eye(3)).T)*smooth(((p-h)@f+4)/8)[:,None]
    t=smooth((d-21)/12)[:,None]
    out=upper*(1-t)+lower*t
    out[:,0]*=s
    v+=(out-v)*arm[:,None]
    v[:,0]-=s*(3 if hero else 5.6 if female else 4)*np.clip((87-z)/66,0,1)*smooth((r-1)/6)
    if name=='emily':
        v[:,0]*=1-.092*gauss((z-116)/11)*(1-arm)
        v[:,2]+=3.3*gauss((z-126)/16)
        v[:,1]+=(y+5)*(.18*gauss((z-124)/15)+.14*gauss((z-109)/18))*(1-arm)
        v[:,0]-=s*1.15*smooth((r-12)/6)*gauss((z-137)/20)
    if hero:
        v[:,1]+=1.8*smooth((z-152)/17)
        v[:,0]*=1+(.085*gauss((z-130)/18)+.055*gauss((z-100)/12))*(1-arm)
        v[:,1]+=(y+3)*(.13*gauss((z-135)/23)+.1*gauss((z-104)/18))*(1-arm)
        v[:,0]+=s*(r-17)*.18*gauss((z-38)/18)
        radial=p-a-d[:,None]*u
        v+=(radial@R.T)*np.array([s,np.ones_like(x),np.ones_like(x)]).T*(.205*gauss((d-18)/11)*arm)[:,None]
        v[:,0]-=s*.9*gauss((z-151)/14)*smooth((r-14)/8)
    return v

def body(name):
    v=form(name)
    v[:,2]-=v[:N,2].min()
    v*=HEIGHT[name]/v[:N,2].max()
    return refine(v,name)
if __name__=='__main__':
    for name in ['mike','emily']:
        v=body(name)
        print(name,len(v),F.shape,v[:N].min(0),v[:N].max(0))
        for b in bones:
            if not ('Right' in b or 'Hand' in b and b!='LeftHand'): print(b,joint(v,b).round(2))
        for z in range(10,HEIGHT[name],5):
            w=v[:N][(abs(v[:N,2]-z)<2.5)&(v[:N,0]>=0)]
            x=np.sort(w[:,0]); print(z,' '.join('%.1f..%.1f'%(a.min(),a.max()) for a in np.split(x,np.where(np.diff(x)>4)[0]+1) if len(a)),w[:,1].min().round(2),w[:,1].max().round(2))

@lru_cache(None)
def proxy_data(kind):
    folder=MH/kind
    path=next(folder.glob('*.mhclo'))
    lines=path.read_text().splitlines()
    v,f,uv=obj(next(folder.glob('*.obj')))
    scale={}
    for i,s in enumerate(lines):
        if s[1:7]=='_scale':
            k,a,b,r=s.split()
            scale['xzy'.index(k[0])]=(int(a),int(b),float(r)*10)
        if s.startswith('verts '):break
    t=np.array([s.split() for s in lines[i+1:i+1+len(v)]],float)
    return f,uv,t,scale
def proxy(v,kind):
    f,uv,t,scale=proxy_data(kind)
    if t.shape[1]==1: return v[t[:,0].astype(int)],f,uv
    q=(v[t[:,:3].astype(int)]*t[:,3:6,None]).sum(1)
    delta=xyz(t[:,6:9])
    for j,(a,b,r) in scale.items():
        delta[:,j]*=abs(v[a,j]-v[b,j])/r
    return q+delta,f,uv
