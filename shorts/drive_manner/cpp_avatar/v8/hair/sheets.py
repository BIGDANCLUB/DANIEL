"""Shared drawing edges -> rounded, interleaved sheets -> editable quad strips."""
import numpy as np
from dataclasses import dataclass
import lines as L
from curves import (np, smooth, sat, arc, unit, length, mix, vec, ink, depth, parse, read,
                    ray, free, top, screen, shell, normal, simplify, Pchip, Fair)

@dataclass
class Strip:
    name:str
    mat:str
    p:np.ndarray
    n:np.ndarray
    uv:np.ndarray
    col:np.ndarray
    flip:bool
    nu:int
    @property
    def counts(self):
        return (len(self.p)-1)*self.p.shape[1]
    def faces(self):
        n=self.p.shape[1]
        i=np.arange(self.counts)
        j=(i//n)*n+(i+1)%n
        f=np.column_stack([i,i+n,j+n,j])
        return f[:,::-1] if self.flip else f
    def edge(self,k):
        return self.p[:,self.nu if k else 0]
    def get(self,t,u):
        # Follow actual surface points. Outside the width keep the edge tangent.
        f=np.interp(t,self.uv[:,0,1],np.arange(len(self.p)))
        i=np.minimum(f.astype(int),len(self.p)-2)
        g=u*self.nu
        j=np.clip(np.floor(g).astype(int),0,self.nu-1)
        def at(array):
            def row(k):
                return mix(array[k,j],array[k,j+1],(g-j)[:,None])
            return mix(row(i),row(i+1),(f-i)[:,None])
        return at(self.p),unit(at(self.n))

PARTS={}
TOL=.35
STROKES=[]
def lin(a,b,n=121):
    return np.linspace(a,b,n)
def soften(n):
    n=n.copy()
    n[1:-1]=.23*(n[2:]+n[:-2])+.54*n[1:-1]
    return unit(n)
def save(name,p,n,nu,reverse,shade,line,inner=False):
    # UV coordinates on both sides are 0..1 across, 0..1 along mean arc length.
    ids=simplify(p,TOL)
    p,n,shade=p[ids],n[ids],shade[ids]
    v=arc((p[:,0]+p[:,nu])*.5)
    v=v/v[-1]
    m=p.shape[1]-nu
    u=np.r_[lin(0,1,nu+1),lin(1,0,m+1)[1:-1]]
    uv=np.stack(np.meshgrid(u,v),-1)
    c=np.zeros_like(p)
    c[...,0]=np.clip(shade,.14,1)
    c[...,1]=line
    c[...,2]=round(((len(PARTS)+1)*.61803398875%1)*255)/255
    assert name not in PARTS
    obj=Strip(name,'HairInner' if inner else 'Hair',p,n,uv,c,reverse,nu)
    PARTS[name]=obj
    return obj

def panel(name,A,B,na,nb,edge1,edge2,N,*,support=None,level=0.,ao=1.,line=.44,inner=False,
          roll=.026,thick=2.,coverage=1.,ref=None,rounding=1.):
    """Each row is a cubic patch from A to B, tangent to the guide shell.
    The covering lip is thin, the opposite edge rolls underneath in the valley.
    Curvature depth and overlap fade independently towards a free end."""
    na,nb=unit(na),unit(nb)
    w=B-A
    W=length(w)
    # A finite cross-section even at the very tip.
    tangent=unit(np.gradient(A+B,axis=0))
    d=unit(w)
    raw=unit(np.cross(d,tangent))
    reverse=np.median(np.sum(raw*(na+nb),axis=1))<0
    if reverse:raw=-raw
    def bend(v):
        return unit(v-tangent*(v*tangent).sum(-1,keepdims=True))
    na,nb=bend(na),bend(nb)
    h=smooth(W/7)
    left,right=edge1,edge2
    def lip(e):
        s,peak,under=e
        s=vec(s)+W*0
        overlap=(1.6 if under else .9)*smooth(W/6)*coverage
        valley=s*peak*h
        return overlap,valley*(1. if under else .42),s
    ol,vl,sl=lip(left)
    oh,vh,sr=lip(right)
    full=W+ol+oh
    A=A-d*ol[:,None]
    B=B+d*oh[:,None]
    span=B-A
    def slope(n):
        return (span*n).sum(axis=-1,keepdims=True)*n
    def evalrow(u,back):
        x=u[None,:,None]
        nn=unit(mix(na[:,None],nb[:,None],x))
        crest=4*x*(1-x)
        pos=mix(A[:,None],B[:,None],x)
        if support is None:
            pos+=rounding*x*(1-x)*(x*slope(nb)[:,None]-(1-x)*slope(na)[:,None])
        else:pos+=support(x)
        depth=(1-x)**4*vl[:,None,None]+x**4*vh[:,None,None]
        lift=(vec(level)+np.zeros(len(A)))[:,None,None]
        shape=crest*np.minimum(full*roll,1.45)[:,None,None]
        pos+=nn*(shape-depth+lift)
        if back:
            t=np.minimum(full*.165,thick)[:,None,None]*crest**.74
            pos-=nn*(t+shape)
        return pos,nn
    main,ns=evalrow(lin(0,1,N+1),False)
    # Inside follows the same surface with fewer columns. Side edges meet at
    # a knife-thin fold. No broad cylindrical roll along the overlap.
    m=max(2,(N+1)//2)
    bottom,bs=evalrow(lin(1,0,m+1)[1:-1],True)
    p=np.concatenate([main,bottom],1)
    u=lin(0,1,N+1)[None,:]
    valley=sl[:,None]*(1-u)**5+sr[:,None]*u**5
    a=ao*(1-.24*valley)*(.91+.09*smooth(arc((A+B)*.5)[:,None]/36))
    shade=np.c_[a,np.full((len(A),m-1),ao*.66)]
    # Normals follow the broad patch. Some local curvature remains at a deep cut.
    dn=unit(np.cross(np.gradient(main,axis=1),np.gradient(main,axis=0)))
    if reverse:dn=-dn
    n=unit(mix(ns,dn,(.24+.18*valley)[:,:,None]))
    n=soften(n)
    nor=np.concatenate([n,-bs],1)
    obj=save(name,p,nor,N,reverse,shade,line,inner)
    if ref:
        for k,e in enumerate(ref):
            if e:
                for view,txt in e:STROKES.append((view,txt,obj.edge(k),name))
    return obj

def strand(name,path,ns,width,*,N=3,ao=.88,line=.17,normal_mix=1.):
    """Small free strokes and lifted filaments, with a tapered flat section."""
    tangent=unit(np.gradient(path,axis=0))
    ns=ns-tangent*(tangent*ns).sum(-1,keepdims=True)
    side=unit(np.cross(tangent,ns))
    ns=unit(np.cross(side,tangent))
    e=side*np.maximum(.032,width[:,None])*.5
    return panel(name,path-e,path+e,ns,ns,(0,0,0),(0,0,0),N,roll=.044,
                 ao=ao,line=line,thick=.49,coverage=0,rounding=0)
def edge(key,Y,first):
    _,txt,d,up=L.FRONT[key]
    return ink(txt,Y),d,up if first else 1-up
def atheight(p,y):
    # The fair curve is parameterised by length. Invert the monotone part
    # for the common horizontal rows used on the fringe.
    t=lin(0,1,481)
    q=p(t)
    return p(np.interp(y,q[:,1],t))

def fringe():
    for name,left,right,lend,rend,level,N in L.FRINGE:
        t1=L.FRONT[left][0]+' '+lend
        t2=L.FRONT[right][0]+' '+rend
        a,b=Fair(read(t1),.78),Fair(read(t2),.78)
        Y=lin(min(a.raw[0,1],b.raw[0,1]),a.raw[-1,1])
        A,B=atheight(a,Y),atheight(b,Y)
        y=screen(A,'F')[:,1]
        f=smooth((y-47)/65)
        cov=1-smooth((y-parse(L.FRONT[left][0])[-1][1]+7)/25)
        cov2=1-smooth((y-parse(L.FRONT[right][0])[-1][1]+7)/25)
        # Let the drawn windows open gradually and keep the unparted edge covered.
        panel(name,A,B,normal(A),normal(B),edge(left,y,1),edge(right,y,0),N,
              level=level*f,roll=.041,thick=1.95,coverage=np.maximum(cov,cov2),
              ref=([('F',t1)],[('F',t2)]))
    for side,sgn in [('Left',-1),('Right',1)]:
        key,end,txt,s=L.CHEEK[side]
        base=L.FRONT[key][0]
        guide=vec(L.FRAME_DEPTH[side])
        profile=Pchip(guide[:,0],guide[:,1:])
        def lower(txt,k):
            p=vec([v[:2] for v in parse(txt)])
            y=p[:,1]
            q=read(txt,'F',sgn)
            # A second support patch hugs the cheek where it leaves the full cap.
            face_z=(L.CAM['S'][0]-profile(y)[:,k])*L.CAM['S'][2]
            front=np.column_stack([.68*(p[:,0]-317),q[:,1],face_z])
            f=smooth((y-74)/70) if k==0 else smooth((y-121)/94)
            return mix(q,front,f[:,None])
        inside=lower(base+' '+end,1)
        outside=lower(txt,0)
        a,b=Fair(inside,.87),Fair(outside,.87)
        t=lin(0,1)
        A,B=a(t),b(t)
        # Ensure the fine point is common even where the side view omits it.
        endAdjust=A[-1]-B[-1]+vec([.12*sgn,0,-.11])
        B+=smooth((t-.65)/.35)[:,None]*endAdjust
        y=screen(A,'F')[:,1]
        z=screen(B,'F')[:,1]
        panel('Cheek.'+side,A,B,normal(A),normal(B),edge(key,y,side=='Right'),
              (ink(s,z),2.42,0),8,level=.76*smooth(t*6),roll=.035,thick=2.5,
              coverage=1-smooth((t-.69)/.14),ref=([('F',base+' '+end)],[('F',txt)]))

def side_of_head(p):
    # The temple follows the skull more closely than the outer curtain.
    x,y,z=p.T
    return unit(np.stack([x,(y-111)*.69,(z+8)*.78],-1))
def temple(txt,sign):
    u,v=vec(parse(txt)).T
    z=(L.CAM['S'][0]-u)*L.CAM['S'][2]
    y=depth(v,'S')
    # The contour at the ear falls from the full shell towards the hairline.
    cx,cz,r,f,b=shell(y)
    r0=vec([29,53,67,77,80,78,74,69,58,48])
    radius=np.interp(y,[17,40,56,81,110,129,148,169,194,211],r0)
    skull=radius*np.sqrt(np.maximum(.12,1.-((z+1)/105)**2))+3.9+3.85*smooth((z-2)/25)
    outer=cx*sign+r*np.sqrt(np.maximum(.03,1.-((z-cz)/np.where(z>cz,f,b))**2))
    x=mix(skull,outer-3,smooth((-z-14)/37))
    return np.stack([x*sign,y,z],-1)

def temple_panels(side,sgn,guide):
    strokes=L.TEMPLES[side]
    t=lin(0,1)
    # The projection on the side drawing is monotone until the ear. Match
    # rows by depth here, not by relative arc length of the four boundaries.
    u=lin(parse(L.ARCH[side][0])[0][0],788)
    tt=lin(0,.62,801)
    q=guide(tt)
    x=screen(q,'S')[:,0]
    upper=guide(np.interp(u,x,tt))
    rails=[]
    for i,trace in enumerate(L.ARCH[side]):
        raw=temple(trace,sgn)
        f=Fair(raw,.52)
        p=f(np.interp(u,screen(f(t),'S')[:,0],t))
        p[:,2]=upper[:,2]
        if not rails:
            low=p.copy()
            low[:,1]=np.maximum(low[:,1],upper[:,1]+4)
            low[:,0]=mix(low[:,0],upper[:,0]-.8*sgn,smooth((u-779)/10))
            p=low
        else:
            q=(low[:,1]-p[:,1])/(low[:,1]-upper[:,1])
            q=mix(i/3,sat(q),.48*(1-smooth((u-764)/21)))
            p=mix(low,upper,q[:,None])
            p[:,0]-=sgn*.84*np.sin(np.pi*q)
        rails.append(p)
    rails.append(upper)
    for i,(txt,s) in enumerate(strokes):
        a,b=rails[i:i+2]
        sa=ink(s,screen(a,'S')[:,1])
        sb=ink(strokes[i+1][1],screen(b,'S')[:,1]) if i<2 else ink(L.FALL[side][0][2],screen(b,'B')[:,1])
        panel('Temple.'+side+str(i),a,b,side_of_head(a),side_of_head(b),
              (sa,1.9,0),(sb,2.28,1),4 if i<2 else 6,level=-.24,ao=.72+.048*i,line=.22,coverage=1-.83*smooth((u-770)/16),rounding=.5,
              ref=([('S',txt)] if sgn>0 else [],None))
    for i,(txt,w) in enumerate(L.BABY[side]):
        p=Fair(temple(txt,sgn),.22)(t)
        strand('Wisplet.'+side+str(i),p,side_of_head(p),w*(1-t**1.53),N=2,line=.09)

def crown(data,sgn,i):
    face,rear,_,_,_=data
    p=read(face,'F',sgn)
    # Resolve the grazing rays on the crown using the plan view as they
    # rotate past the parting. Each side has its own traced control polygon.
    for j,(x,y,w) in enumerate(parse(face)):
        q=top(x,w)
        f=smooth((27-p[j,1])/22)
        p[j]=mix(p[j],q,f)
    p[0]=top(*L.PART[i])
    p[0,0]+=sgn*.08
    p[0,1]+=1.45
    b=read(rear,'B',sgn,True)
    return Fair(np.vstack([p,b]))
def ending(tip):
    u,v,w=tip
    return vec([(L.CAM['B'][0]-u)*L.CAM['B'][2],depth(v,'B'),(L.CAM['S'][0]-w)*L.CAM['S'][2]])
def descend(curve,y):
    t=lin(0,1,601)
    p=curve(t)
    i=np.argmax(p[:,1]>100)
    join=np.interp(175,p[i:,1],t[i:])
    return curve(np.where(y<175,join*y/175,np.interp(y,p[i:,1],t[i:])))

def drape(side,sgn,middle):
    data=L.FALL[side]+[L.FALL['Middle']]
    rails=[crown(d,sgn,i) for i,d in enumerate(data[:-1])]+[middle]
    temple_panels(side,sgn,rails[0])
    Y=np.r_[lin(0,190,118),lin(190,depth(327,'B'),79)[1:]]
    rows=[descend(q,Y) for q in rails]
    for i,(tip,forks,ncols) in enumerate(L.ENDS[side]):
        name='Drape.'+side+str(i)
        a,b=rows[i:i+2]
        na,nb=normal(a),normal(b)
        tail=ending(tip)
        last=depth(327,'B')
        # Terminal Hermite arc with a forward turn. Every main ribbon
        # and each separate point has a different target in both drawings.
        t=lin(0,1,65)[1:]
        def terminal(p,goal,idx):
            vel=(p[-1]-p[-6])/(p[-1,1]-p[-6,1])
            h=(goal[1]-p[-1,1])*t
            m=p[-1]+vel*h[:,None]
            shift=goal-(p[-1]+vel*(goal[1]-p[-1,1]))
            m+=t[:,None]**2.73*shift
            return np.vstack([p,m])
        off=unit(b[-1]-a[-1])*.072
        A=terminal(a,tail-off,0)
        B=terminal(b,tail+off,1)
        NA=np.vstack([na,mix(na[-1],unit(na[-1]+nb[-1]),t[:,None])])
        NB=np.vstack([nb,mix(nb[-1],unit(na[-1]+nb[-1]),t[:,None])])
        e=[]
        ref=[]
        for k,q in enumerate([A,B]):
            front,rear,s,peak,under=data[i+k]
            val=ink(s,screen(q,'B')[:,1])
            if i+k==6:under=sgn>0
            e.append((val,peak,under if k==0 else 1-under))
            f=[('B',rear)]
            if i+k<3 and sgn>0:f.append(('S',rear))
            if i+k<2:f.append(('F',front))
            ref.append(f)
        level=.32*np.sin((i+1)*4.39)*smooth(A[:,1]/40)
        coverage=1.-smooth((A[:,1]-last-22)/52)
        obj=panel(name,A,B,NA,NB,*e,ncols-2,level=level,roll=.023,
                  thick=3.2,ao=.96,coverage=coverage,ref=ref)
        for j,(u,v,w,dv) in enumerate(forks):
            goal=ending((u,v,w))
            # Draw the roots on the parent before the release, then continue
            # its tangent. These branches have their own length and width.
            f=(j+.72)/(len(forks)+.38)
            y0=depth(v-dv,'B')
            V=obj.uv[:,0,1]
            root=np.interp(y0,obj.p[:,0,1],V)
            t=lin(0,1)
            c,cn=obj.get(np.minimum(.998,root+(1-root)*t),np.full_like(t,f))
            u0=c[0]
            vel=(c[10]-c[0])/(c[10,1]-c[0,1])
            delta=goal-u0
            p=u0+vel*t[:,None]*delta[1]+(delta-vel*delta[1])*t[:,None]**2.39
            p+=cn*(1.1*np.sin(t*np.pi)-1.14*(1-t)**6)[:,None]
            width=length(a[-1]-b[-1])*(.23+.06*((j+i)%2))
            width=np.clip(width,2.9,9.3)
            strand('End.'+side+str(i)+'.'+str(j),p,cn,
                   width*(.035+smooth(t*3.1))*(1-t**2.25),N=4,ao=.85+.08*(j%2),line=.27)

def loose():
    t=lin(0,1)
    for name,txt,width in L.FREE:
        p=Fair(free(txt),.71)(t)
        ns=side_of_head(p)
        w=width*(.025+smooth(t*3))*(1-t**2.06)
        obj=strand(name,p,ns,w,N=3 if width>1 else 2,line=.18)
        STROKES.append(('F',txt,obj.edge(0),name))
    for side,sgn in [('Left',-1),('Right',1)]:
        for i,(a,b,s) in enumerate(L.SHOULDERS[side]):
            A,B=Fair(free(a),.92)(t),Fair(free(b),.92)(t)
            ns=unit(np.tile(vec([sgn*.27,0,1]),(len(t),1)))
            val=ink(s,screen(A,'F')[:,1])
            panel('Shoulder.'+side+str(i),A,B,ns,ns,(val,1.81,i),(val,2.1,1-i),6,
                  level=(1.-i*2)*.57,roll=.052,thick=1.76,coverage=.27*(1-smooth((t-.67)*4)))
    for j,(parent,start,end,a,b,c,width,lift) in enumerate(L.FLOAT):
        obj=PARTS[parent]
        pos=mix(start,end,t)
        u=mix(mix(a,b,t),mix(b,c,t),t)
        p,ns=obj.get(pos,u)
        p+=ns*(np.sin(t*np.pi)*lift-.64*(1-t)**7+.19*t)[:,None]
        # Constrain the offsets to the same 1.1 mm limit as the main strokes.
        g=Fair(p[::10],.47)
        p=g(t)
        w=width*(.12+smooth(t*3))*(1-t**1.77)
        strand('Silk.%02d.%s'%(j,parent),p,ns,w,N=3 if width>.94 else 2,ao=.92,line=.095)

def under():
    # One continuous visible inner surface over the nape and shoulder blades.
    t=lin(0,1,162)
    arr=vec(L.LINING)
    y=mix(arr[0,0],arr[-1,0],t)
    width,edge,back=Pchip(arr[:,0],arr[:,1:])(y).T
    a=lin(-1,1,21)[None,:]
    w=width[:,None]
    x=w*np.sin(a*1.46)
    z=mix(edge[:,None],back[:,None],np.cos(a*1.46))
    y=y[:,None]-smooth((t[:,None]-.66)*3)*32*a**2
    p=np.stack([x,y,z],-1)
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    b=p[:,1:-1][:,::-1]-n[:,1:-1][:,::-1]*2.1
    p=np.concatenate([p,b],1)
    ns=np.concatenate([n,-n[:,1:-1][:,::-1]],1)
    save('Nape',p,ns,20,False,np.full(p.shape[:2],.69),.24,True)
    # Subsurface at the crown and the two temple transitions. Radially
    # shrink the *continuous* shell, so openings never expose the scalp.
    a=lin(-np.pi,np.pi,37)[None,:]
    end=59+77*smooth((np.abs(a)-.52)/.89)+72*smooth((np.abs(a)-1.92)/.76)
    y=4+end*(1.-np.cos(t[:,None]*np.pi/2))
    cx,cz,r,f,b=shell(y)
    x=cx+r*np.sin(a)
    z=cz+np.where(np.cos(a)>0,f,b)*np.cos(a)
    p=np.stack([x,y,z],-1)
    ns=normal(p)
    p-=ns*(3.35+12*smooth((y-35)/72)*smooth((abs(a)-.62)/.55)*(1-smooth((abs(a)-1.65)/.54)))[:,:,None]
    # A closed 360-degree band with the texture seam on the back.
    p=p[:,:-1]
    ns=ns[:,:-1]
    save('Foundation',p,ns,18,False,np.full(p.shape[:2],.6),.12,True)

def make():
    PARTS.clear()
    STROKES.clear()
    Fair.maximum=0.
    fringe()
    middle=crown(L.FALL['Middle'],1,6)
    drape('Left',-1,middle)
    drape('Right',1,middle)
    loose()
    under()
    return PARTS
if __name__=='__main__':
    import collections
    g=collections.defaultdict(list)
    for p in make().values():
        g[p.name.split('.')[0]].append(p.counts)
        if length(p.p).max()>850:print('overshoot',p.name)
    print('max',Fair.maximum)
    for name,ns in g.items():print(name,len(ns),sum(ns),min(ns),max(ns))
    print('Total',len(PARTS),sum(z.counts for z in PARTS.values()))
