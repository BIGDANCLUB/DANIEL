"""Left hand control cage in wrist coordinates (mm). +Y dorsal, +Z radial."""
import numpy as np
from math import sin, cos, pi
from collections import defaultdict

# Index through little. MCP x, tip x, centre height, z, radius.
fingers = [(64,124,-1,19.9,6.95),(66,132,0,5.95,7.05),
           (63,121,-.25,-7.6,6.65),(57,102,-2,-20.1,5.8)]
thumbBase = np.array([19,-6,13])
D = np.array([.77,-.29,.588])
D /= np.linalg.norm(D)
Y = np.array([0.,1,0])
Y -= D*D[1]
Y /= np.linalg.norm(Y)
Z = np.cross(D,Y)
thumbJoint = np.array([39,-11,29])
joints = []
for x,tip,y,z,r in fingers:
    joints.append(np.array([[x,y,z],[x+.44*(tip-x),y,z],[x+.73*(tip-x),y,z]]))
joints.append(np.stack([thumbBase,thumbJoint,thumbJoint+D*17]))

def subdivide(points,faces):
    # Catmull-Clark interpolates both geometry and skin weights.
    around=defaultdict(list)
    edges=defaultdict(list)
    incident=defaultdict(list)
    mid=[]
    for k,f in enumerate(faces):
        mid.append(points[f].mean(0))
        for a,b in zip(f,f[1:]+f[:1]):
            around[a].append(k)
            edges[tuple(sorted((a,b)))].append(k)
    M=np.array(mid)
    eids={}
    new=list(points)+mid
    border=defaultdict(list)
    for (a,b),adj in edges.items():
        eids[a,b]=eids[b,a]=len(new)
        incident[a].append(b)
        incident[b].append(a)
        if len(adj)==1:
            border[a].append(b)
            border[b].append(a)
            new.append((points[a]+points[b])*.5)
        else:
            assert len(adj)==2
            new.append((points[a]+points[b]+M[adj].sum(0))*.25)
    for a,nei in incident.items():
        if a in border:
            new[a]=.75*points[a]+.25*points[border[a]].mean(0)
        else:
            n=len(nei)
            new[a]=((n-2)*points[a]+points[nei].mean(0)+M[around[a]].mean(0))/n
    tiles=[]
    for k,f in enumerate(faces):
        for i,a in enumerate(f):
            tiles.append([a,eids[a,f[(i+1)%len(f)]],len(points)+k,eids[a,f[i-1]]])
    return np.array(new),tiles

def hand():
    v=[]; fs=[]
    def add(p,w=None):
        data=np.zeros(20)
        data[:3]=p
        for k,amount in (w or {9:1}).items():data[k-8+3]=amount
        v.append(data)
        return len(v)-1
    def bridge(a,b,skip=()):
        for i in range(len(a)):
            if i not in skip:
                k=(i+1)%len(a)
                fs.append([a[i],a[k],b[k],b[i]])
    # Four future knuckle squares share three short dividing edges.
    # Sections go from thumb side around the palm to the back.
    palm=[]
    for row,(x,ry,rz) in enumerate([(6,13.95,19.35),(11,13,19.95),(17,12.5,21.8),
                                     (29,12.2,24.7),(44,10.8,27.1),(56,9,27.2),(67,7.5,27)]):
        loop=[]
        for i in range(20):
            t=i*pi/10
            y=-sin(t)*ry-.55
            z=cos(t)*rz
            j=min(i,20-i)
            if row in (2,3,4) and j<=1:
                y=([0,-1.5,-2.8,-4,-2.8,0,0][row]+(-1 if i==1 else 1 if i==19 else 0)*ry*.62)
                z=rz-(j*1.55)
            if row>=3:
                l=[0,0,0,.34,.76,.9,1][row]
                zp=[27.1,27.1,19.9,12.9,5.95,-1.0,-7.6,-14.3,-20.1,-26.25,-26.25][j]
                edge=(max(0,(j-6)/4))**2
                yp=(-1 if i<10 else 1)*(ry*(.76 if j in (1,9) else .91 if j%2 else 1.05) if j not in (0,10) else 0)-2.1*edge
                y=y*(1-l)+yp*l
                z=z*(1-l)+zp*l
                x1=x+l*[-1,-1,-.6,.3,1,0,-1.8,-4.3,-7,-9,-9][j]
            else:x1=x
            if row==4 and j<=1:
                z-=2.4
                x1+=2
            if row==3 and i in (1,2):
                y-=1.3
            wh=[.73,.87,.97,1,1,1,1][row]
            wt={8:1-wh,9:wh}
            if row in (2,3,4) and j<=2:
                a=([.21,.53,.34][row-2])*[1,.8,.19][j]
                wt={9:1-a,22:a}
            if row>=5:
                a=(.16 if row==5 else .56)
                wt={9:1-a}
                for n in (max(0,(j-2)//2), min(3,max(0,(j-1)//2))):
                    k=10+n*3
                    wt[k]=wt.get(k,0)+a*.5
            loop.append(add([x1,y,z],wt))
        if palm:bridge(palm[-1],loop,[19,0] if row in (3,4) else [])
        palm.append(loop)
    # The middle vertex of the thumb aperture is unused.
    end=palm[-1]
    web=[end[0]]
    for i in range(3):
        p=(v[end[3+2*i]][:3]+v[end[17-2*i]][:3])*.5
        p[0]+=1.5
        web.append(add(p,{9:.26,10+3*i:.37,13+3*i:.37}))
    web.append(end[10])
    for i,(_,tip,y,z,r) in enumerate(fingers):
        a=1+i*2
        prev=[web[i],*end[a:a+3],web[i+1],end[18-a],end[19-a],end[20-a]]
        base,pip,dip=joints[i][:,0]
        k=10+i*3
        for x,w in [(base+6,{9:.14,k:.86}),(base+10,{k:1}),
                    (pip-5,{k:1}),(pip,{k:.5,k+1:.5}),(pip+5,{k+1:1}),
                    (dip-4,{k+1:1}),(dip,{k+1:.5,k+2:.5}),(dip+4,{k+2:1}),
                    (tip-6,{k+2:1}),(tip-3,{k+2:1}),(tip-.8,{k+2:1}),(tip+.12,{k+2:1})]:
            t=(x-base)/(tip-base)
            rad=r*(1.13-.39*t)*np.interp(tip-x,[-.12,.8,3,6],[.28,.64,.93,1])
            ring=[]
            for j in range(8):
                u=j*pi/4
                ring.append(add([x,y-.85*t*t-sin(u)*rad*.93,z+cos(u)*rad],w))
            bridge(prev,ring)
            prev=ring
        fs.append(prev)
    # Opposable thumb grows from an opening in the radial side of the palm.
    prev=[palm[2][0],palm[2][1],palm[3][1],palm[4][1],palm[4][0],palm[4][19],palm[3][19],palm[2][19]]
    for h,r,w in [(-6,10,{9:.16,22:.84}),(0,8.6,{22:.5,23:.5}),(6,7.7,{23:1}),
                  (12,7.35,{23:1}),(17,7.1,{23:.5,24:.5}),(22,6.8,{24:1}),
                  (29,6.05,{24:1}),(33,4.95,{24:1}),(35,3.38,{24:1}),(36.5,1.28,{24:1})]:
        ring=[]
        for j in range(8):
            u=j*pi/4
            ring.append(add(thumbJoint+D*h+[0,0,max(0,1.15-h*.15)]+r*(Z*cos(u)-Y*sin(u)),w))
        bridge(prev,ring)
        prev=ring
    fs.append(prev)
    # Drop the interior point of the thumb hole.
    v=np.array(v)
    used=np.unique(np.concatenate(fs))
    renumber=np.zeros(len(v),int);renumber[used]=np.arange(len(used))
    fs=[renumber[f].tolist() for f in fs]
    v=v[used]
    for _ in range(2):v,fs=subdivide(v,fs)
    f=np.array(fs)
    f=np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]])
    # Fair the three interdigital webs and the thumb saddle. Smooth their
    # skin weights as well so the palm unfolds continuously during abduction.
    edge=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
    val=np.bincount(edge[:,0],minlength=len(v))
    xx,yy,zz=v[:,:3].T
    amount=np.exp(-((xx-34)/15)**4-((zz-24)/12)**4)
    for x,z in [(69,12.9),(69,-1),(63,-14.3)]:
        amount+=np.exp(-((xx-x)/6.8)**2-((zz-z)/3.8)**2)
    rate=.59*np.minimum(amount,1)[:,None]
    rate[xx<13]=0
    for _ in range(12):
        avg=np.zeros_like(v)
        np.add.at(avg,edge[:,0],v[edge[:,1]])
        v+=rate*(avg/val[:,None]-v)
    return v[:,:3],v[:,3:],f
