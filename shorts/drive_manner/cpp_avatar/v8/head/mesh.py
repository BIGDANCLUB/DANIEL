"""Control geometry in the coordinates of the top left drawing. Positive z faces the camera."""
import math, os, sys
import numpy as np
from math import sin, cos, pi, sqrt, atan2, exp
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE/'out'
REF=HERE.parent/'ref'
SOFT='--b' in sys.argv
SUFFIX='_b' if SOFT else ''
MODEL=HERE/('head'+SUFFIX)
def report(stem,ext='json'):
    return OUT/(stem+SUFFIX+'.'+ext)
S=.00068
Y0=1.657+S*9
# Index of the visible edge in each aperture. Ring zero is the outer boundary.
RIM=16
RETURN=4
def world(p):
    return np.asarray(p)*(S,-S,S)+(0,Y0,0)
def sat(t):
    return max(0.,min(1.,t))
def mix(a,b,t):
    return a+(b-a)*t
def smooth(t):
    t=sat(t)
    return t*t*(3-2*t)
def norm(v):
    return v/max(np.linalg.norm(v),1e-12)
def ga(t):
    return exp(-t*t)
def unitcircle(i,n):
    a=2*pi*i/n
    return cos(a),sin(a)

class Curve:
    """Shape preserving cubic Hermite spline. Each column is interpolated independently."""
    def __init__(self,rows):
        self.t=[a[0] for a in rows]
        self.pts=[tuple(a[1:]) for a in rows]
        def slope(a,b,c,d):
            if a*b<=0: return 0.
            return 3*(c+d)/((2*d+c)/a+(d+2*c)/b)
        h=[b-a for a,b in zip(self.t,self.t[1:])]
        q=[[(y-x)/z for x,y in zip(a,b)] for a,b,z in zip(self.pts,self.pts[1:],h)]
        self.d=[q[0]]+[[slope(x,y,h[i],h[i+1]) for x,y in zip(a,b)] for i,(a,b) in enumerate(zip(q,q[1:]))]+[q[-1]]
    @lru_cache(8192)
    def __call__(self,t):
        i=max(0,min(bisect_right(self.t,t)-1,len(self.t)-2))
        w=self.t[i+1]-self.t[i]
        f=sat((t-self.t[i])/w)
        u=f*f*(3-2*f)
        v=f*(1-f)*w
        return tuple(mix(a,b,u)+v*((1-f)*c-f*d) for a,b,c,d in zip(self.pts[i],self.pts[i+1],self.d[i],self.d[i+1]))

def interp(points,t):
    a=sat(t)*(len(points)-1)
    i=min(int(a),len(points)-2)
    return mix(points[i],points[i+1],a-i)

PARTS=[]
class Mesh:
    def __init__(self,name,mat,bone='head',ao=1.,line=.5,var=.5,flip=False):
        self.name=name
        self.mat=mat
        self.bone=bone
        self.p=[]
        self.f=[]
        self.uv=[]
        self.colors=[]
        self.attrs=(ao,line,var)
        self.flip=flip
        self.shapes={}
        PARTS.append(self)
    def v(self,p,uv=(.5,.5),ao=None,line=None,var=None):
        self.p.append(tuple(p))
        self.uv.append(uv)
        self.colors.append(tuple(float(d if c is None else c) for d,c in zip(self.attrs,(ao,line,var))))
        return len(self.p)-1
    def face(self,*q):
        self.f.append(q[::-1] if self.flip else q)
    def span(self,a,b,loop=True):
        for i in range(len(a)-(not loop)):
            j=(i+1)%len(a)
            self.face(a[i],b[i],b[j],a[j])
    def cap(self,a,center,uv=(.5,.5),flip=False):
        c=self.v(center,uv)
        for i in range(len(a)):
            if flip:self.face(a[i-1],c,a[i])
            else:self.face(a[i-1],a[i],c)
    def to_numpy(self):
        self.p=np.array(self.p,dtype=np.float64)
        self.colors=np.array(self.colors)
        self.uv=np.array(self.uv)
def reset():
    PARTS.clear()
    Curve.__call__.cache_clear()
def finish():
    for m in PARTS:
        if not isinstance(m.p,np.ndarray):m.to_numpy()
def ellipsoid(name,mat,center,r,n=14,k=8,bone='head',rot=0.,**kw):
    m=Mesh(name,mat,bone,**kw)
    def at(a,b,c):
        return np.array(center)+(a*r[0]*cos(rot)-c*r[2]*sin(rot),b*r[1],c*r[2]*cos(rot)+a*r[0]*sin(rot))
    for i in range(1,k):
        t=pi*i/k
        row=[m.v(at(sin(t)*sin(j*2*pi/n),-cos(t),sin(t)*cos(j*2*pi/n)),(j/n,i/k)) for j in range(n)]
        if i>1:m.span(prev,row)
        else:m.cap(row,at(0,-1,0),(.5,0))
        prev=row
    m.cap(row,at(0,1,0),(.5,1),True)
    return m
