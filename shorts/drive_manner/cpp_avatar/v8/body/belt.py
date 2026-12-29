"""Curved strap, punched tongue holes, rolled edges, keepers and box stitching."""
from mesh import *
BONE=tr(1066.5)
M=72
STEP=tau/M
HOLES=(0,M-4,M-6,M-11)
def at(a,h,d):
    return np.array([(85+d)*sin(a),1066.5-1.1*cos(a)+h,32+(77+d)*cos(a)])

def strap():
    part=Part('Belt / strap','Belt','Belt',.65,tile='strap')
    rows=[]
    prof=[(-14.4,-4.8),(-14.4,-1.4),(-13.1,-.12),(-11.25,.11),(-3.,0),(0.,0),
          (3.,0),(11.25,.11),(13.1,-.12),(14.4,-1.4),(14.4,-4.8)]
    for h,d in prof:
        rows.append([part.v(at(i*STEP,h,d),BONE,.82 if d<-3 else .99) for i in range(M)])
    L=len(rows)
    # The reverse face is nearly 29 mm high. Reserve a full 80 pixels for it.
    vs=np.r_[np.array([0,.047,.075,.12,.33,.4,.47,.68,.725,.758,.8])*(15/17),1.]
    for k,r in enumerate(rows):
        q=rows[(k+1)%L]
        for j in range(M):
            if k in (4,5) and (j in HOLES or (j+1)%M in HOLES):continue
            i=(j+1)%M
            part.face([r[j],r[i],q[i],q[j]],[(j/M,vs[k]),((j+1)/M,vs[k]),((j+1)/M,vs[k+1]),(j/M,vs[k+1])])
    # Fill the space from the rectangular grid to each circular punched edge.
    for k,j in enumerate(HOLES):
        a=STEP*j
        outer=[];inner=[];u0=[];u1=[]
        for i in range(8):
            t=tau*i/8
            dx,dy=round(cos(t)),round(sin(t))
            outer.append(rows[5+dy][(j+dx)%M])
            h=1.64*sin(t)
            x=1.64*cos(t)/(85*STEP)
            inner.append(part.v(at((j+x)*STEP,h,-.22),BONE,.61))
            u0.append(((j+dx)/M,vs[5+dy]))
            u1.append(((j+x)/M,(.4+.07*h/3)*(15/17)))
        for i in range(8):
            q=(i+1)%8
            uv=[u0[i],u0[q],u1[q],u1[i]]
            if j==0 and i in range(2,6):uv=[(u+1,v) for u,v in uv]
            part.face([outer[i],outer[q],inner[q],inner[i]],uv)
        # A recessed, dark metal eyelet is rolled over the outer skin.
        rim=Part('Belt / eyelet '+str(k),'Metal','Belt',.31,tile='eyelet '+str(k))
        rings=[]
        for r,d in [(2.16,-.16),(2.04,.23),(1.54,.33),(1.39,-.13),(1.39,-4.62)]:
            rings.append([rim.v(at(a+r*cos(i*tau/8)/83,r*sin(i*tau/8),d),BONE,.41 if d<-.1 else .72) for i in range(8)])
        rim.grid(rings)
    # Trim the unused centre vertices of the four punched patches.
    part.compact()

def keeper(k,a):
    p=Part('Keeper '+str(k),'Belt','Belt',.56)
    rows=[]
    prof=[(-17,-4.3),(-17.85,-1),(-17.7,1.7),(-16,3.4),(-13.3,3.9),(0,4.15),
          (13.3,3.9),(16,3.4),(17.7,1.7),(17.85,-1),(17,-4.3)]
    if k!=1:
        prof=[(h,d-1.82*sstep(-1,3.7,d)) for h,d in prof]
    # Rounded rectangle transverse to the strip. The back is against the belt.
    for j,(h,d) in enumerate(prof):
        row=[]
        dy,dz=unit(np.subtract(prof[min(len(prof)-1,j+1)],prof[max(0,j-1)]))
        for t,u in [(-.062,-1.85),(-.067,-.8),(-.058,.05),(-.045,.27),(.045,.27),(.058,.05),(.067,-.8),(.062,-1.85)]:
            row.append(p.v(at(a+t,h-dz*u,d+dy*u),BONE,.65 if u<-.7 else .966))
        rows.append(row)
    points=np.asarray(p.p)[rows]
    width=np.linalg.norm(np.roll(points,-1,axis=1)-points,axis=2).mean(0)
    length=np.linalg.norm(np.diff(points,axis=0),axis=2).mean(1)
    u=np.r_[0.,np.cumsum(width)]/width.sum()
    v=np.r_[0.,np.cumsum(length)]/length.sum()
    for j,(first,second) in enumerate(zip(rows,rows[1:])):
        p.bridge(first,second,v[j],v[j+1],ui=u)
    # Short individual stitches along the facing side of the front keepers.
    if k<2:
        for edge in (-1,1):
            for j in range(9):
                sub=Part('Loop thread %d %d %d'%(k,edge,j),'Belt','Belt',.14,tile='thread %d %d %d'%(k,edge,j))
                start=(j-4)*3.14
                rows=[]
                for l in [-1.21,-.68,.68,1.21]:
                    h=start+l
                    d=profile(prof,h)[0]+(.50 if abs(l)<1 else .13)
                    rows.append([sub.v(at(a+edge*.042+v*.0033,h,d-.19*abs(v)),BONE,.93) for v in (-1,0,1)])
                sub.grid(rows,ring=False)

def buckle():
    path=[]
    for j in range(4):
        a=j*pi/2
        for k in range(6):
            q=a+k*pi/10
            path.append([(1 if j in (0,3) else -1)*12.1+2.8*cos(q),1065.45+(1 if j<2 else -1)*10.7+2.8*sin(q),112])
    frame=pipe('Buckle / gilt frame','Metal',path,(2.35,1.95),BONE,10,True,group='Belt',tile='frame')
    # Allocate the long rails their share of the atlas, preserving the brush
    # direction and positions of the individual highlights at the corners.
    P=np.asarray(frame.p).reshape(len(path),10,3)
    steps=np.linalg.norm(np.roll(P,-1,axis=0)-P,axis=2).max(1)
    arclength=np.r_[0.,np.cumsum(steps)]/steps.sum()
    frame.travel=arclength
    frame.uv=[[(arclength[round(v*len(path))],u) for u,v in face] for face in frame.uv]
    p=[[-15.9,1065.45,112.8],[-15,1065.45,114],[-13,1065.45,114.55],
       [-9,1065.45,114.6],[-2.6,1065.45,113.6],[-.8,1065.45,112.21],[0,1065.45,109.4],[0,1065.45,106.2]]
    pipe('Buckle / pin','Metal',p,lambda j:(1.33 if j in (1,2,3) else 1.03),BONE,8,ref=(0,1,0),group='Belt',tile='pin')
    pipe('Buckle / hinge','Metal',[[-14.9,y,112] for y in [1062.8,1063.2,1067.6,1068.1]],
        lambda j:(2.53,2.57) if j in (1,2) else (2.0,2.1),BONE,10,group='Belt',tile='hinge')

def tongue():
    # End of the top layer disappears under the right-hand keeper, then tapers.
    p=Part('Belt / rounded end','Belt','Belt',.46,'Short tongue')
    rings=[]
    for theta,width in [(.118,13.2),(.164,13.25),(.22,13.25),(.31,13.25),(.41,13.25),(.51,13.25),
                        (.61,13.25),(.73,13.25),(.82,13.25),(.893,13.15),(.943,12.7),(.99,10.8),(1.027,7),(1.04,1.65)]:
        ring=[]
        for h,d in [(-.965,.045),(-1,.94),(-.98,1.74),(-.87,2.02),(.87,2.02),(.98,1.74),(1,.94),(.965,.045)]:
            ring.append(p.v(at(theta,h*width,d),BONE,.88 if d<.55 else .98))
        rings.append(ring)
    # Allocate the UV width in proportion to the cross-section arc length.
    P=np.asarray(p.p)[rings]
    ds=np.linalg.norm(np.diff(P,axis=0),axis=2).max(1)
    vs=np.r_[0,np.cumsum(ds)]/ds.sum()
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        p.bridge(a,b,vs[j],vs[j+1],flip=True,ring=False,ui=[0,.032,.058,.111,.889,.942,.968,1])

def belt():
    strap();buckle();tongue()
    for k,a in enumerate([-.73,.73,1.78,-1.78,2.68,-2.68]):keeper(k,a)
