"""Surface construction. All profiles are in millimetres in the runtime Y-up frame."""
from pathlib import Path
from math import pi, sin, cos, atan2, exp, sqrt, radians, hypot
import numpy as np
import json,struct,os
from collections import defaultdict,Counter
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
OUT.mkdir(exist_ok=True)
def readjson(path):
    with open(path,'rb') as f:
        n=struct.unpack_from('<I',f.read(20),12)[0]
        return json.loads(f.read(n))
V7=readjson(ROOT/'../../out/minase_v7.vrm')
bones=V7['nodes'][:84]
names=[b['name'] for b in bones]
parent=[-1]*len(names)
J=np.zeros((len(bones),3))
for i,b in enumerate(bones):
    J[i]=np.array(b['translation'])*1000+(J[parent[i]] if i else 0)
    for k in b.get('children',[]):parent[k]=i
parts=[]
tau=2*pi
def clamp(t):return max(0,min(1,t))
def sstep(a,b,x):
    t=clamp((x-a)/(b-a))
    return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def unit(v):
    return np.array(v)/max(1e-9,np.linalg.norm(v))
def profile(rows,y):
    """Local cubic Hermite fit with slopes limited at extrema."""
    k=0
    while k+2<len(rows) and rows[k+1][0]<y:k+=1
    a,b=rows[k:k+2]
    c,d=rows[max(k-1,0)],rows[min(k+2,len(rows)-1)]
    t=clamp((y-a[0])/(b[0]-a[0]))
    def at(i):
        h=b[0]-a[0]
        p,q=a[i],b[i]
        m0=(q-c[i])/(b[0]-c[0])*h if c==a or (p-c[i])*(q-p)>0 else 0
        m1=(d[i]-p)/(d[0]-a[0])*h if b==d or (q-p)*(d[i]-q)>0 else 0
        return p+(q-p)*t*t*(3-2*t)+t*(1-t)*((1-t)*m0-t*m1)
    return [at(i) for i in range(1,len(a))]
def blendw(a,b,t):
    return {a:1-t,b:t}
def wt(w):
    if isinstance(w,(str,int)):w={w:1}
    x=sorted(((names.index(k) if isinstance(k,str) else int(k),v) for k,v in w.items() if v>1e-6),key=lambda p:-p[1])[:4]
    tot=sum(v for k,v in x)
    assert tot>0
    return {k:v/tot for k,v in x}
def tr(y):
    for a,b,i in [(1030,1130,0),(1130,1220,1),(1220,1320,2)]:
        if y<b:return blendw(i,i+1,sstep(a,b,y))
    return blendw(3,4,sstep(1350,1450,y)*.7)

class Part:
    def __init__(self,name,mat,group=None,line=.70,tile=None):
        self.name,self.mat,self.group=name,mat,group or mat
        self.line=line
        self.tile=tile or name
        self.p=[];self.f=[];self.uv=[];self.w=[];self.ao=[];self.tint=[]
        self.morph=defaultdict(dict)
        parts.append(self)
    def v(self,p,w,ao=1,tint=0):
        self.p.append(np.array(p,dtype=float));self.w.append(wt(w))
        self.ao.append(ao);self.tint.append(tint)
        return len(self.p)-1
    def face(self,inds,uv=None,flip=False):
        if uv is None:uv=[(0.,0.),(1.,0.),(1.,1.),(0.,1.)][:len(inds)]
        self.f.append(list(inds[::-1] if flip else inds))
        self.uv.append(list(uv[::-1] if flip else uv))
    def bridge(self,a,b,vl,vh,flip=False,ring=True,ui=None):
        n=len(a)-(not ring)
        for i in range(n):
            j=(i+1)%len(a)
            u,v=(i/n,(i+1)/n) if ui is None else (ui[i],ui[i+1])
            self.face([a[i],a[j],b[j],b[i]],[(u,vl),(v,vl),(v,vh),(u,vh)],flip)
    def grid(self,rows,flip=False,ring=True,close=False,vs=None):
        m=len(rows)-(not close)
        for r in range(m):
            a,b=(vs[r],vs[r+1]) if vs is not None else (r/m,(r+1)/m)
            self.bridge(rows[r],rows[(r+1)%len(rows)],a,b,flip,ring)
    def retain_bounds(self,controls):
        """Constrain interpolation overshoot to the original garment extents.
        Preserve existing vertices and deltas, both at rest and at each key."""
        anchors=np.asarray(controls).ravel()
        def limit(x):
            ref=x[anchors]
            return np.clip(x,ref.min(0),ref.max(0))
        pos=np.asarray(self.p)
        base=limit(pos)
        for deltas in self.morph.values():
            target=pos.copy()
            for i,d in deltas.items():target[i]+=d
            bounded=limit(target)
            # glTF stores base + offset as two float32 values in metres.
            # Allow for that addition's rounding at newly clipped extremes.
            bounded+=np.sign(target-bounded)*(-.0001)
            moved=(base!=pos)|(bounded!=target)
            for i in np.flatnonzero(moved.any(axis=1)):
                deltas[int(i)]=bounded[i]-base[i]
        self.p=list(base)
    def compact(self):
        remap={v:i for i,v in enumerate(sorted(set(v for f in self.f for v in f)))}
        for k in ('p','ao','tint','w'):
            v=getattr(self,k)
            setattr(self,k,[v[i] for i in remap])
        self.f=[[remap[i] for i in f] for f in self.f]
        for k,d in self.morph.items():self.morph[k]={remap[i]:v for i,v in d.items() if i in remap}
    def reflect(self):
        for p in self.p:p[0]*=-1
        for m in self.morph.values():
            for d in m.values():d[0]*=-1
        self.f=[f[:1]+f[:0:-1] for f in self.f]
        self.uv=[f[:1]+f[:0:-1] for f in self.uv]
    def faces(self):
        return np.array([(f[0],f[j],f[j+1]) for f in self.f for j in range(1,len(f)-1)],dtype=np.int32)
    def normal(self,p):
        tri=self.faces()
        n=np.zeros_like(p)
        a,b,c=p[tri].transpose(1,0,2)
        fn=np.cross(b-a,c-a)
        fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
        for i in range(3):
            src=p[tri[:,i]]
            r=p[tri[:,(i+1)%3]]-src
            t=p[tri[:,(i+2)%3]]-src
            theta=np.arctan2(np.linalg.norm(np.cross(r,t),axis=1),(r*t).sum(1))
            np.add.at(n,tri[:,i],theta[:,None]*fn)
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
        return n

    def course_average(self,data,amount,passes):
        # Use only the edges of the source quads. Triangulation diagonals
        # otherwise cause a bias along the grain of the cloth.
        cells=np.asarray(self.f)
        i,j=cells.ravel(),np.roll(cells,-1,axis=1).ravel()
        a,b=np.unique(np.c_[np.r_[i,j],np.r_[j,i]],axis=0).T
        degree=np.bincount(a,minlength=len(data))[:,None]
        q=data.copy()
        for _ in range(passes):
            avg=np.zeros_like(q)
            np.add.at(avg,a,q[b])
            q+=amount[:,None]*(avg/degree-q)
        return q

    def bind_normals(self,p):
        n=self.normal(p)
        if self.tile=='Bodice / rib knit':
            # Filter the substrate, including the shoulder transition, before
            # adding back the small periodic turn of each raised rib.
            x,y,z=np.asarray(self.p).T
            lower=np.exp(-((y-1177)/57)**4)
            reach=np.clip((y-1092)/30,0,1)*np.clip((1330-y)/60,0,1)
            soft=self.course_average(n,.13+.48*reach,40)
            soft[:,1]*=1-.28*lower
            for grid in self.fabric_grid:
                tangent=np.gradient(p[grid],axis=1)
                tangent/=np.linalg.norm(tangent,axis=2,keepdims=True)
                tilt=-.049*np.sin(np.arange(grid.shape[1])*tau/8)
                soft[grid]+=tangent*tilt[None,:,None]*(1-.53*lower[grid][...,None])
            return soft/np.linalg.norm(soft,axis=1,keepdims=True)
        if self.tile=='Collar / stand':
            soft=self.course_average(n,np.full(len(n),.51),3)
            # Keep the rounded rib on the actual six-section frame. The
            # smaller loops and twisted plies are independent of that frame.
            grid=self.fabric_grid
            tangent=p[np.roll(grid,-1,axis=1)]-p[np.roll(grid,1,axis=1)]
            tangent/=np.linalg.norm(tangent,axis=2,keepdims=True)
            tilt=-.093*np.sin(np.arange(grid.shape[1])*tau/6)
            soft[grid]+=tangent*tilt[None,:,None]
            return soft/np.linalg.norm(soft,axis=1,keepdims=True)
        if self.tile!='arm':return n
        # Carry the broader upper arm highlight up through the compressed folds
        # of the armpit. Ease into the real arm section before the deltoid ends.
        rows=n[:40*18].reshape(18,40,3)
        a=np.arange(40)*tau/40
        s=np.sin(a);c=np.cos(a)
        r=np.arange(18)[:,None]
        sym=1 if self.name.startswith('L') else -1
        local=np.stack([sym*.117*s,-.153*s,c+.138*np.maximum(0,s)**3],axis=-1)
        local/=np.linalg.norm(local,axis=1,keepdims=True)
        influence=.97*np.clip((s-.04)/.71,0,1)**.69*np.clip((18-r)/7,0,1)
        rows+=influence[:,:,None]*(local[None]-rows)
        for _ in range(3):
            rows+=.27*influence[:,:,None]*(np.roll(rows,-1,1)+np.roll(rows,1,1)-2*rows)
        return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def pipe(name,mat,path,radius,w,n=8,closed=False,ref=(0,0,1),group=None,line=.4,tile=None,span=1):
    part=Part(name,mat,group,line,tile)
    rows=[];path=np.array(path)
    for j,p in enumerate(path):
        head=path[(j+span)%len(path) if closed else min(j+span,len(path)-1)]
        tail=path[j-span if closed else max(j-span,0)]
        d=unit(head-tail)
        u=unit(np.cross(d,ref if not callable(ref) else ref(j)))
        v=np.cross(d,u)
        row=[]
        for k in range(n):
            a=k*tau/n
            r=radius if not callable(radius) else radius(j)
            x,y=r if isinstance(r,tuple) else (r,r)
            row.append(part.v(p+u*(cos(a)*x)+v*(sin(a)*y),w if not callable(w) else w(j),.91+.09*cos(a-.8)))
        rows.append(row)
    part.grid(rows,close=closed)
    return part
