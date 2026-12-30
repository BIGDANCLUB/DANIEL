"""Fair 3-D strokes and intersect orthographic drawing rays (mm, positive Y down)."""
import numpy as np
from lines import CAM,SHELL

def vec(a):
    return np.asarray(a,dtype=float)
def length(p):
    return np.linalg.norm(p,axis=-1)
def unit(p):
    return p/np.maximum(length(p)[...,None],1.e-10)
def sat(x):
    return np.clip(x,0.,1.)
def smooth(x):
    x=sat(x)
    return x*x*(3-2*x)
def mix(a,b,x):
    return a+(b-a)*x
def arc(p):
    return np.r_[0,np.cumsum(length(np.diff(p,axis=0)))]
def parse(txt):
    return [tuple(map(float,q.split(','))) for q in txt.split()]
def ink(txt,y):
    t,v=vec([p.split(':') for p in txt.split()]).T
    return np.interp(y,t,v)
def screen(p,view):
    x0,y0,k=CAM[view]
    u={'S':-p[...,2],'B':-p[...,0],'T':p[...,0],'F':p[...,0]}[view]
    return np.stack([x0+u/k,y0+p[...,1]/k],axis=-1)
def depth(v,view='F'):
    return (vec(v)-CAM[view][1])*CAM[view][2]

class Pchip:
    def __init__(self,x,y):
        self.x,self.y=vec(x),vec(y)
        h=np.diff(self.x)[:,None]
        q=np.diff(self.y,axis=0)/h
        a,b=q[:-1],q[1:]
        w=2*h[1:]+h[:-1]
        v=h[1:]+2*h[:-1]
        den=w*b+v*a
        d=np.divide((w+v)*a*b,den,out=np.zeros_like(a),where=a*b>0)
        self.d=np.vstack([q[0],d,q[-1]])
    def __call__(self,t):
        t=vec(t)
        i=np.clip(np.searchsorted(self.x,t)-1,0,len(self.x)-2)
        h=self.x[i+1]-self.x[i]
        u=sat((t-self.x[i])/h)[...,None]
        p=mix(self.y[i],self.y[i+1],smooth(u))
        return p+(h[...,None]*u*(1-u))*((1-u)*self.d[i]-u*self.d[i+1])

# Quintic Hermite. Positions, velocities and accelerations determine a segment.
# Minimise the integral of squared variation of the curvature vector wrt
# chord length. Eliminate all tangents/accelerations exactly, then solve the
# small convex problem for knot displacements inside Euclidean balls.
M=vec([[1,0,0,0,0,0],[0,1,0,0,0,0],[0,0,.5,0,0,0],
       [-10,-6,-1.5,10,-4,.5],[15,8,1.5,-15,7,-1],[-6,-3,-.5,6,-3,.5]])
D=M[3:]*vec([6,24,60])[:,None]
H=D.T@(1/(1+np.add.outer(np.arange(3),np.arange(3))))@D
def minimise(K,p,r):
    # Solve the Lagrange dual by projected Newton. Each active multiplier
    # enforces one round 3-D trust region (not three independent box bounds).
    b=K@p
    eps=1e-9
    base=K+np.eye(len(p))*eps
    lam=np.maximum(length(b)/r,.00001)
    def trial(l):
        A=base+np.diag(l)
        d=np.linalg.solve(A,-b)
        val=(b*d).sum()-l@(r*r)
        return d,A,val
    d,A,val=trial(lam)
    for _ in range(70):
        g=(length(d)**2-r*r)
        ids=(g>1e-8)|(lam>0)
        if not ids.any() or np.max(abs(g[ids])/(r[ids]**2))<1.e-5:break
        J=(d@d.T)*np.linalg.inv(A)
        step=np.zeros_like(lam)
        for _ in range(len(lam)):
            if not ids.any():break
            sub=J[ids][:,ids]
            step[ids]=np.linalg.solve(sub+1.e-15*np.eye(len(sub)),g[ids]*.5)
            block=ids&(step<0)&(lam==0)
            if not block.any():break
            ids[block]=False
            step[block]=0.
        t=1.
        for _ in range(34):
            cand=np.maximum(0,lam+t*step)
            dd,AA,value=trial(cand)
            if value>=val+.001*g@(cand-lam)-1.e-13:break
            t*=.5
        if t<1e-10:break
        lam,d,A,val=cand,dd,AA,value
    return p+d*np.minimum(1,r/np.maximum(length(d),1.e-12))[:,None]

class Fair:
    maximum=0.
    def __init__(self,p,r=1.098):
        p=vec(p)
        s=arc(p)
        assert (np.diff(s)>.005).all(),p
        self.raw=p
        self.s=s/s[-1]
        n=len(p)
        h=np.diff(s)/np.median(np.diff(s))
        idx=np.arange(n*3).reshape(n,3)
        pos=idx[:,0]
        deriv=idx[:,1:].ravel()
        u=np.arange(n-1)[:,None]*3+np.arange(6)
        scale=h[:,None]**vec([0,1,2,0,1,2])
        A=np.zeros((n*3,n*3))
        G=H[None,:,:]*scale[:,:,None]*scale[:,None,:]/h[:,None,None]**5
        np.add.at(A,(u[:,:,None],u[:,None,:]),G)
        B=-np.linalg.solve(A[deriv][:,deriv],A[deriv][:,pos])
        K=A[pos][:,pos]+A[pos][:,deriv]@B
        K=(K+K.T)*.5
        # Tip, split and root positions receive a tighter allowance.
        radius=np.broadcast_to(r,(n,)).copy().astype(float)
        radius[[0,-1]]=np.minimum(radius[[0,-1]],.024)
        q=minimise(K,p-p[0],radius)+p[0]
        self.points=q
        Fair.maximum=max(Fair.maximum,length(q-p).max())
        a=np.zeros((n*3,3))
        a[pos]=q
        a[deriv]=B@q
        self.C=M@(a[u]*scale[:,:,None])
    def __call__(self,t):
        i=np.clip(np.searchsorted(self.s,t)-1,0,len(self.s)-2)
        u=sat((t-self.s[i])/(self.s[i+1]-self.s[i]))
        return (self.C[i]*((u[...,None]**np.arange(6))[...,None])).sum(axis=-2)

# Interpolate squared radii to keep the cap round all the way to the apex.
sect=vec(SHELL)
squared=np.column_stack((sect[:,1],sect[:,3],sect[:,2]**2,
                         (sect[:,4]-sect[:,3])**2,(sect[:,5]-sect[:,3])**2))
_section=Pchip(sect[:,0],squared)
def shell(y,coat=4.5):
    x,z,r,f,b=np.moveaxis(_section(y),-1,0)
    # The shell is the inward parallel section of the traced outer envelope.
    return (x,z,*[np.sqrt(np.maximum(v,.01))-4.5+coat for v in (r,f,b)])
def ray(u,y,view,side=1,side_u=None,back=False):
    """Ray through a pixel of a frontal/reverse view and optional side ray.
    The incident normal gives the confidence of each observation. Smooth it
    over 30 mm of travel, especially where a stroke disappears in one view.
    """
    y=np.atleast_1d(vec(y))
    u=np.atleast_1d(vec(u))
    cx,cz,rx,rf,rb=shell(y)
    xx=((u-CAM[view][0])*CAM[view][2]*(-1 if view=='B' else 1)-cx)/rx
    if side_u is None:
        x=xx
        z=(1 if not back else -1)*np.sqrt(np.maximum(0,1.-x*x))
        return np.stack([cx+rx*x,y,cz+z*(rb if back else rf)],-1)
    zz=(CAM['S'][0]-vec(side_u))*CAM['S'][2]-cz
    present=np.isfinite(zz)
    zz=np.where(present,zz/np.where(zz>0,rf,rb),-1 if back else 1)
    # Angular coordinates avoid a flattened chord where the drawings disagree.
    a=np.arcsin(np.clip(side*xx,-.99999,.99999))
    a=np.where(zz<0,np.pi-a,a)
    b=np.arccos(np.clip(zz,-1,1))
    weight=xx**2/(xx**2+zz**2+.00001)
    s=arc(np.stack([rx*xx,y,cz+zz*np.where(zz>0,rf,rb)],-1))
    W=np.maximum(0,1.-abs(s[:,None]-s[None,:])/30.)**2
    factor=W@(weight*present)/W.sum(1)
    factor=np.where(present,factor,0)
    # Near a grazing ray, the second drawing is more reliable.
    factor=np.where((abs(xx)>=1)&present,1.,factor)
    theta=mix(a,b,factor)
    return np.stack((cx+side*rx*np.sin(theta),y,cz+np.cos(theta)*np.where(theta<=np.pi*.5,rf,rb)),-1)
def read(txt,view='F',side=1,back=False):
    p=vec([(*a,np.nan) if len(a)==2 else a for a in parse(txt)])
    x,y,z=p.T
    return ray(x,depth(y,view),view,side,None if np.isnan(z).all() else z,back)
def free(txt):
    p=vec(parse(txt))
    return np.column_stack(((p[:,0]-CAM['F'][0])*CAM['F'][2],depth(p[:,1]),(CAM['S'][0]-p[:,2])*CAM['S'][2]))
def normal(p):
    x,y,z=np.moveaxis(p,-1,0)
    cx,cz,r,f,b=shell(y)
    a=(x-cx)/np.maximum(3,r)
    h=np.where(z>=cz,f,b)
    c=(z-cz)/np.maximum(3,h)
    # Compute the vertical component from the moving section, not a strand crest.
    def at(dy):
        dx,dz,ss,fr,bk=shell(y+dy)
        return dx+a*ss,dz+c*np.where(z>=cz,fr,bk)
    u,v=at(.33)
    l,m=at(-.33)
    nx=a/np.maximum(r,3)
    nz=c/np.maximum(h,3)
    ny=-(nx*(u-l)+nz*(v-m))/.66
    field=unit(np.stack((nx,ny,nz),-1))
    # The radius of a horizontal section vanishes at the pole. Its limiting
    # normal comes from a paraboloid fit to the 0..14 mm sections.
    pole=unit(np.stack((x+1.,np.full_like(y,-100.),(z+5.)*.68),-1))
    return unit(mix(pole,field,smooth((y-2.)/8.)[...,None]))

def simplify(rows,tol=.35):
    """Keep entire cross sections. Bound the largest displacement of any
    vertex along a longitudinal column, including both edges and underside."""
    s=arc(rows.mean(axis=1))
    keep=[0,len(rows)-1]
    def visit(i,j):
        if i+1>=j:return
        f=((s[i+1:j]-s[i])/(s[j]-s[i]))[:,None,None]
        err=length(mix(rows[i],rows[j],f)-rows[i+1:j]).max(axis=1)
        if err.max()>tol:
            k=i+1+err.argmax()
            keep.append(k)
            visit(i,k)
            visit(k,j)
    visit(0,len(rows)-1)
    return np.sort(keep)

def top(u,w):
    """Downward ray from the crown plan assembled from both drawings."""
    x=(u-CAM['F'][0])*CAM['F'][2]
    z=(CAM['S'][0]-w)*CAM['S'][2]
    lo,hi=0.,90.
    for _ in range(22):
        y=(lo+hi)/2
        cx,cz,r,f,b=shell(y)
        if ((x-cx)/r)**2+((z-cz)/(f if z>cz else b))**2>1:lo=y
        else:hi=y
    return np.array([x,hi,z])

def lifted_path(parent,t,start,end,a,b,lift,sweep,phase,short):
    """Arc-length path leaving the actual parent strip, with a soft return."""
    # A few control points in the moving surface frame, with endpoints
    # embedded. Smooth out the kinks of the already simplified quad rows.
    v=np.linspace(0,1,9 if short else 21)
    p,n=parent.get(mix(start,end,v),mix(a,b,smooth(v)))
    tangent=unit(np.gradient(p,axis=0))
    across=unit(np.cross(tangent,n))
    s=np.sin(np.pi*v)
    rise=s**1.54*(1+.23*np.sin((2*v+phase)*np.pi))
    swing=s**1.46*np.cos(np.pi*(.8*v+.34*phase))
    if not short:
        rise=.8*s**1.08*(1+.33*np.sin((3*v+phase)*np.pi))
        swing=s**1.8*np.sin(np.pi*(1.3*v+phase))
    p+=n*(rise*lift-.72*(1-s)**5)[:,None]+across*(sweep*swing)[:,None]
    path=Fair(p,.31 if short else .64)
    q=path(t)
    # Roll fine sections slightly around the tangent so the cross section
    # remains legible at grazing views. No camera-facing cards.
    angle=(.87+phase*.36 if short else .24)*np.sign(sweep)
    twist=angle*(.83+.17*np.sin((v+.3)*np.pi))
    axis=n*np.cos(twist[:,None])+across*np.sin(twist[:,None])
    normals=unit(Pchip(path.s,axis)(t))
    return q,normals
