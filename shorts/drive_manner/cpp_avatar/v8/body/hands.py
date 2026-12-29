"""Re-sample the approved v7 limit surface along its knuckle and wrist isolines."""
import sys
from mesh import *
sys.path.insert(0,str(ROOT/'../../v7hands'))
import hand as ref

def sample():
    xyz,weights,tri=ref.hand()
    # Recover the Catmull-Clark patches by unwinding the two ordered splits.
    q=tri[:len(tri)//2,0].reshape(-1,4)
    assert len(q)==2360
    return xyz,weights,q
dense,weights,Q=sample()

def remesh(side,part,wrist):
    remap={}
    offset=24*side
    def idx(k):
        if k not in remap:
            p=dense[k];x,y,z=p
            w={8+offset+i:a for i,a in enumerate(weights[k]) if a>1e-6}
            blush=max(sstep(77,118,x),sstep(36,51,z)*sstep(20,53,x),.38*exp(-((x-64)/9)**2))
            ao=1-.08*sstep(1,-7,y)-.07*exp(-((x-67)/7)**2)
            remap[k]=part.v(J[9]+p,w,ao,blush)
        return remap[k]
    pos=0
    def patch(middle=True):
        nonlocal pos
        a,b,c,d=Q[pos:pos+4]
        pos+=4
        return [idx(a[0]),idx(a[1]),idx(b[0])],[idx(d[0]),idx(c[1]),idx(c[0])],([idx(a[3]),idx(a[2]),idx(b[1])] if middle else None)
    # The palm is expanded to 40 columns. Keep the shared edges at every web.
    base=[]
    for j in range(6):
        for i in range(20):
            if j in (2,3) and i in (19,0):continue
            a,b,m=patch()
            if j==0:base.extend(a[:2])
            us=[(2*i+h)/40 for h in range(3)]
            for k,(l,r) in enumerate([(a,m),(m,b)]):
                part.bridge(l,r,.47+.13*(2*j+k)/12,.47+.13*(2*j+k+1)/12,ring=False,ui=us)
    part.bridge(wrist,base,.45,.47)
    for dig,nr in enumerate([12,12,12,12,10]):
        start=pos
        u0=dig*.2+.006;v0=.62
        for r in range(nr):
            for j in range(8):
                a,b,m=patch(False)
                us=[u0+.188*(j*2+k)/16 for k in range(3)]
                part.bridge(a,b,v0+.305*r/nr,v0+.305*(r+1)/nr,ring=False,ui=us)
        # Eight quads at each fingertip fan around a single pole.
        for j in range(8):
            def uv(k,r):
                return (u0+.094+.047*cos(tau*k/8)*r,.961+.032*sin(tau*k/8)*r)
            part.face([idx(k) for k in Q[pos]], [uv(j,1),uv(j+.5,1),uv(j,0),uv(j-.5,1)])
            pos+=1
        nail(side,dig,Q[start:pos-8])
    assert pos==len(Q)
    # Fair only the thumb saddle where a dense edge of the reference ends.
    # Endpoint columns, nails, and the finger joint stations remain untouched.
    index=sorted(remap.values())
    lo=min(index)
    E=np.array([(a-lo,b-lo) for f in part.f if min(f)>=lo for a,b in zip(f,f[1:]+f[:1])])
    P=np.array(part.p[lo:])
    W=np.zeros((len(P),17))
    for j,w in enumerate(part.w[lo:]):
        for k,val in w.items():W[j,k-8-offset]=val
    x,y,z=(P-J[9]).T
    rate=.61*np.exp(-((x-42)/10)**4-((z-24)/8)**4-((y+7)/10)**4)
    V=np.c_[P,W]
    count=np.bincount(E[:,0],minlength=len(P))
    for _ in range(7):
        avg=np.zeros_like(V)
        np.add.at(avg,E[:,0],V[E[:,1]])
        V+=rate[:,None]*(avg/count.clip(1)[:,None]-V)
    for j in np.where(rate>1e-6)[0]:
        part.p[lo+j]=V[j,:3].copy()
        part.w[lo+j]=wt({8+offset+i:v for i,v in enumerate(V[j,3:])})

    # Soften the thumb web a little more as it tucks under a spoon handle.
    for _ in range(7):
        avg=np.zeros_like(V)
        np.add.at(avg,E[:,0],V[E[:,1]])
        V+=rate[:,None]*(avg/count.clip(1)[:,None]-V)
    for j in np.where(rate>1e-6)[0]:
        d=V[j,:3]-part.p[lo+j]
        if d@d>1e-8:part.morph['spoonHold'][lo+j]=d

def nail(side,dig,section):
    sideName=['L','R'][side]
    name=['Index','Middle','Ring','Little','Thumb'][dig]
    nail=Part(sideName+' / '+name+' nail','Nail','Nails',.28,tile='nail'+str(dig))
    rings=[]
    for r in section.reshape(-1,8,4,4):
        rings.append(np.array([v for q in r for v in (q[3,0],q[2,1])]))
    rows=[]
    for step,(t,width) in enumerate([(-4.94,.32),(-4.73,.68),(-4,1),(-3,.97),(-2.45,.81),(-2.24,.38)]):
        k=int(np.floor(t))
        ring=lerp(dense[rings[k]],dense[rings[k+1]],t-k)
        row=[]
        for j in range(5):
            f=12+(j-2)*width
            i=int(f)
            u,v=f-i,t-k
            # Interpolate on the same diagonal as the skin, including nail-bed weights.
            inds=[rings[k][i],rings[k][i+1],rings[k+1][i+1],rings[k+1][i]]
            bary=np.array([1-max(u,v),max(0,u-v),min(u,v),max(0,v-u)])
            p=bary@dense[inds]
            w={8+24*side+b:a for b,a in enumerate(bary@weights[inds])}
            axis=p-ring.mean(0)
            lift=.235+.055*(dig==4)+.17*(1-((j-2)/2)**2)*sin(pi*step/5)
            row.append(nail.v(J[9]+p+unit(axis)*lift,w,.95))
        rows.append(row)
    nail.grid(rows,ring=False)
    if side:nail.reflect()
