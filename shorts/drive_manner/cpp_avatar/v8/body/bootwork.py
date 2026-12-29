"""Trim and hardware fitted to the upper. All paths use its actual ring positions."""
from mesh import *

def box(name,mat,origin,A,B,C,w,tile):
    # A,B,C are half extents of a local right-handed frame.
    m=Part(name,mat,'Boots',.18,tile)
    a,b,c=np.array(A),np.array(B),np.array(C)
    if np.dot(np.cross(a,b),c)<0:c=-c
    rings=[]
    for sign in (-1,1):
        rings.append([m.v(origin+a*x+b*y+c*sign,w,.90) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    m.bridge(rings[0],rings[1],.23,.76)
    m.face(rings[0][::-1],[(0,0),(.25,0),(.25,.21),(0,.21)])
    m.face(rings[1],[(0,.78),(.25,.78),(.25,1),(0,1)])
    return m

def finish_boot(prefix,upper,rows,cuff,welt,wgt):
    def tag(name):return prefix+' / '+name
    P=np.array(upper.p)[np.array(rows)]
    N=upper.normal(np.array(upper.p))[np.array(rows)]
    def surface(t,x,d=0):
        j=max(0,min(int(t),len(P)-2));u=t-j
        k=int(np.floor(x));r=x-k
        k%=32;l=(k+1)%32
        def mix(g):return lerp(lerp(g[j,k],g[j,l],r),lerp(g[j+1,k],g[j+1,l],r),u)
        return mix(P)+d*unit(mix(N))
    def seam(title,path,width,axis,mat='Leather',n=4,closed=False):
        return pipe(tag(title),mat,path,width,lambda j:wgt(path[j]),n,closed,axis,group='Boots',tile=title)
    # A rounded toe overlay with a seam from the welt to the vamp.
    cap=Part(tag('Toe panel'),'Leather','Boots',.43,'Toe panel')
    caprows=[];path=[]
    for j in range(7):
        row=[]
        # Intersect with the short curved plane through the toe, not a radial arc.
        for i in range(-9,10):
            h=[6.10,6.03,5.84,5.51,5.02,4.38,3.8,3.06,2.12,.90][abs(i)]
            a=[0,1,2,3,4,5,5.39,5.69,5.84,5.91][abs(i)]*np.sign(i)
            t=.57+(h-.57)*(j/6)
            p=surface(t,a,.68)
            row.append(cap.v(p,wgt(p),.98-.115*sstep(4,6,j)))
            if j==6:path.append(surface(t,a,.72))
        caprows.append(row)
    cap.grid(caprows,ring=False)
    seam('Toe piping',path,.52,(0,0,1),n=5)
    rim=np.asarray(welt.p).reshape(-1,32,3)
    thread=.61*rim[2]+.39*rim[3]
    seam('Welt stitching',thread,.39,(0,1,0),n=4,closed=True)
    seam('Side seam',[surface(i,8.25,.12) for i in range(1,19)],.48,(1,0,0))
    seam('Counter seam',[surface(i,16,.17) for i in range(1,19)],.48,(0,0,1))
    shaft=np.array(cuff.p).reshape(-1,32,3)
    lip=.65*shaft[2]+.35*shaft[1]
    seam('Topstitch',lip,.31,(0,1,0),n=3,closed=True)
    # Inner zip track, with individual staggered teeth fitted between the two cords.
    track=Part(tag('Zip tape'),'Leather','Boots',.30,'Zip tape')
    def rail(t,ofs,d):
        j=23.81-1.45*sstep(9,1,t)
        step=np.linalg.norm(surface(t,j+.5)-surface(t,j-.5))
        p=surface(t,j+ofs/step,d)
        if t>17:p[0]-=sstep(17,18,t)*.79
        return p
    rs=[];slopes=[]
    for i in range(1,19):
        row=[]
        for x in [-4.8,-3.8,-2,2,3.8,4.8]:
            p=rail(i,x,.47)
            row.append(track.v(p,wgt(p),.81))
        rs.append(row)
        slopes.append(rail(i,0,.6))
    track.grid(rs,ring=False)
    for sign in (-1,1):
        seam('Zip cord '+str(sign),[rail(i,sign*2.02,.76) for i in range(1,19)],.56,(1,0,0),n=4)
    lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(slopes,axis=0),axis=1))]
    for i in range(48):
        s=(1 if i%2 else -1)
        t=np.interp(2+(lens[-1]-15)*i/47,lens,np.arange(1,19))
        p=rail(t,s*.5,1.03)
        y=unit(rail(t+.1,0,1.03)-rail(t-.1,0,1.03))
        x=unit(np.cross([0,0,1],y))
        z=unit(np.cross(x,y))
        box(tag('Tooth %02d'%i),'Metal',p,x*.47,y*.89,z*1.145,wgt(p),'Tooth %02d'%i)
    center=rail(17.72,0,2.1)
    box(tag('Slider'),'Metal',center,[1.6,0,0],[0,4.55,0],[0,0,2.8],wgt(center),'Slider')
    loop=[center+[-1.2,3,0],center+[-4,3,0],center+[-4.5,2,0],center+[-4.5,-2,0],center+[-4,-3,0],center+[-1.2,-3,0]]
    seam('Bridge',loop,.87,(0,0,1),mat='Metal',n=6)
    path=[center+[-3.1,1.8*sin(t)-2,2.4*cos(t)] for t in np.arange(12)*tau/12]
    seam('Pull ring',path,.64,(1,0,0),mat='Metal',n=5,closed=True)
    pull=Part(tag('Zip pull'),'Metal','Boots',.43,'Zip pull')
    rows=[]
    for h,w,d in [(0,2,.3),(.41,2.56,.85),(2.1,2.56,.85),(11.6,1.8,.8),(12.2,1.13,.48)]:
        row=[]
        for a in np.arange(8)*tau/8:
            p=center+[-4.1+.071*h+d*cos(a),h-15.55,w*sin(a)]
            row.append(pull.v(p,wgt(p)))
        rows.append(row)
    pull.grid(rows,flip=True)
