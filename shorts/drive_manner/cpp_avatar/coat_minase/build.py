"""DM-025. Keep v8 node IDs, skins, spring joints and expression binds in place."""
import sys
sys.path.insert(0,'../shrine')
from model import Actor,read,array,write
from textile import material
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
tau=2*pi

def vec(*v):return np.stack(np.broadcast_arrays(*v),axis=-1)
def unit(p):return p/np.maximum(1e-9,np.linalg.norm(p,axis=-1,keepdims=True))
def grid(n,m):return np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1))
def smooth(a,b,t):
    r=np.clip((t-a)/(b-a),0,1)
    return r*r*(3-2*r)
def bell(x):return exp(-x*x)
def power(x,e):return np.sign(x)*abs(x)**e
def profile(x,rows):
    # Cubic Hermite sections with a flat tangent at each local extremum.
    t,*vals=np.array(rows,float).T
    i=np.searchsorted(t,x).clip(1,len(t)-1)-1
    dt=t[i+1]-t[i]
    u=((x-t[i])/dt).clip(0,1)
    result=[]
    for y in vals:
        r=np.diff(y)/np.diff(t)
        slopes=np.r_[r[0],np.where(r[1:]*r[:-1]>0,(r[1:]+r[:-1])*.5,0),r[-1]]
        result.append(y[i]+(y[i+1]-y[i])*u*u*(3-2*u)+dt*u*(1-u)*((1-u)*slopes[i]-u*slopes[i+1]))
    return result
def torso(p):
    y=p[...,1]
    t=smooth(990,1130,y)+smooth(1130,1230,y)+smooth(1230,1320,y)
    k=np.minimum(t.astype(int),2)
    return k,k+1,t-k
def directions(p,wrap):
    du=np.gradient(p,axis=1)
    if wrap:du[:,0]=du[:,-1]=p[:,1]-p[:,-2]
    return unit(np.cross(du,np.gradient(p,axis=0)))

class Piece:
    def __init__(self,actor,node,name,mat,rig=torso,seat=None):
        self.a=actor
        self.node=node
        self.name=name
        self.mat=mat
        self.rig=rig
        self.seat=seat
        self.chunks=[]
        self.count=0
        actor.pieces.append(self)
    def add(self,p,u,v,ao=1,flip=False,wrap=False,rig=None):
        m,n=p.shape[:2]
        j=np.arange(n*m).reshape(m,n)[:-1,:-1].ravel()[:,None]+self.count
        f=j+np.array([0,1,n,1,n+1,n])
        s=-1 if flip else 1
        if flip:f=f.reshape(-1,3)[:,::-1]
        N=directions(p,wrap)*s
        k,l,w=(rig or self.rig)(p)
        zero=np.zeros_like(u)
        js=vec(k,l,zero,zero)
        wt=vec(1-w,w,zero,zero)
        chunk=[p,N,vec(u,v),vec(np.clip(ao,.12,1)+zero,1,.5,1),np.where(wt>0,js,0),wt]
        if self.seat:
            q=self.seat(p)
            chunk.extend([q-p,directions(q,wrap)*s-N])
        du,dv=np.gradient(u),np.gradient(v)
        dp,dq=np.gradient(p,axis=(0,1))
        sign=np.sign(du[1]*dv[0]-du[0]*dv[1])
        tan=unit((dq*dv[0][...,None]-dp*dv[1][...,None])*sign[...,None])
        chunk.append(np.concatenate((tan,(s*sign)[...,None]),axis=-1))
        self.chunks.append(([x.reshape(-1,x.shape[-1]) for x in chunk],f.reshape(-1,1)))
        self.count+=p.size//3
    def tube(self,path,r,ao=1,n=7,ref=(0,0,1),pitch=32):
        p=np.asarray(path)
        t=unit(np.gradient(p,axis=0))
        h=unit(np.cross(t,ref))
        b=np.cross(t,h)
        u,v=grid(n,len(p)-1)
        q=p[:,None]+(cos(tau*u)[...,None]*h[:,None]+sin(tau*u)[...,None]*b[:,None])*np.broadcast_to(r,(len(p),))[:,None,None]
        self.add(q,v*np.linalg.norm(np.diff(p,axis=0),axis=1).sum()/pitch,u,ao,wrap=True)
    def finish(self):
        a=self.a
        d=a.doc
        P,N,U,C,J,W,*delta,T=[np.concatenate(t) for t in zip(*(ch[0] for ch in self.chunks))]
        assert self.count<65536 and np.linalg.norm(N,axis=1).min()>.999, self.name
        # Orthogonal tangent frame, including UV patches cut on the bias.
        A=a.attribute
        pr=dict(attributes=dict(POSITION=A(P*.001,position=True),NORMAL=A(N),TEXCOORD_0=A(U),COLOR_0=A(np.round(C*255),5121,normalized=True),TANGENT=A(T),JOINTS_0=A(J,5121),WEIGHTS_0=A(W)),indices=A(np.concatenate([ch[1] for ch in self.chunks]),5123),material=a.materials[self.mat])
        node=d['nodes'][self.node]
        node.update(name=self.name,skin=1)
        m=d['meshes'][node['mesh']]=dict(name=self.name,primitives=[pr])
        if delta:
            pr['targets']=[dict(POSITION=A(delta[0]*.001,position=True),NORMAL=A(delta[1]))]
            m.update(weights=[0],extras=dict(targetNames=['seatDrape']))

class Coat(Actor):
    def __init__(self):
        self.name='coat_minase'
        d,data=read('../out/minase_v8.vrm')
        self.doc,self.buf=d,bytearray(data)
        self.vrm=d['extensions']['VRMC_vrm']
        self.vrm['meta'].update(name='水無瀬・雪の朝',version='1.0')
        d['asset']['generator']='DM-025 / Minase'
        # Hide the original bare arms under the sleeves. Leave every hand
        # accessor and each of the three original shape keys byte-identical.
        p=d['meshes'][d['nodes'][98]['mesh']]['primitives'][0]
        f=array(d,data,p['indices']).reshape(-1,3)
        x=abs(array(d,data,p['attributes']['POSITION'])[:,0])
        p['indices']=self.attribute(f[(x[f]>.48).all(1)].reshape(-1,1),5123)
        self.pieces=[]
        self.materials={k:material(self,k) for k in ['Melton','Check','Rib','Selvedge','Hide','Walnut','Cord']}
    def export(self):
        for m in self.pieces:m.finish()
        # Extend shrine/model.py's packing step to all three original skins.
        d=self.doc
        def pack(key,refs):
            values=sorted(set(o[k] for o,k in refs))
            d[key]=[d[key][i] for i in values]
            lookup={v:i for i,v in enumerate(values)}
            for o,k in refs:o[k]=lookup[o[k]]
        prim=[p for m in d['meshes'] for p in m['primitives']]
        pack('materials',[(p,'material') for p in prim])
        pack('textures',[(t,'index') for m in d['materials'] for obj in (m,m['pbrMetallicRoughness']) for k,t in obj.items() if k.endswith('Texture')])
        pack('images',[(t,'source') for t in d['textures']])
        refs=[(skin,'inverseBindMatrices') for skin in d['skins']]
        for p in prim:
            refs.append((p,'indices'))
            refs.extend((attr,k) for attr in [p['attributes']]+p.get('targets',[]) for k in attr)
        pack('accessors',refs)
        views=d['accessors']+d['images']
        for a in d['accessors']:
            if 'sparse' in a:views.extend([a['sparse'][k] for k in ('indices','values')])
        pack('bufferViews',[(a,'bufferView') for a in views if 'bufferView' in a])
        data=bytearray()
        for v in d['bufferViews']:
            start=v.get('byteOffset',0)
            v['byteOffset']=len(data)
            data.extend(self.buf[start:start+v['byteLength']])
            data.extend(b'\0'*(-len(data)%4))
        write('out/coat_minase_v1.vrm',d,data)
        print(len(data),'binary bytes',sum(m.count for m in self.pieces),'garment vertices')

# Millimetres. Each transverse section has separate front and back depths.
block=[(610,205,164,-146),(720,194,154,-136),(865,177,144,-116),(940,164,140,-99),(1040,139,134,-77),(1100,132,139,-75),(1205,141,163,-73),(1260,143,134,-74),(1310,146,84,-69),(1337,135,58,-60),(1357,97,40,-48),(1369,50,30,-37),(1374,20,18,-20)]
def shell(a,y,lift=0):
    r,f,b=profile(y,block)
    sa,ca=sin(a),cos(a)
    low=smooth(1120,630,y)
    d=(.55+low*2.9)*(sin(10*a+.006*y)+.63*sin(16*a-.003*y)+.39*sin(21*a+.008*y))
    d+=bell((y-1060)/89)*sin(9*a+y*.043)*2.3*sa**2
    d+=bell((y-1230)/65)*sin(7*a+y*.068)*1.8*sa**2
    d+=lift
    z=(f+b)/2+((f-b)/2+d)*power(ca,.88)
    x=(r+d)*power(sa,.88)
    y=y+low*(3*sin(5*a)+2*sin(7*a+1))
    return vec(x,y,z)

def lap(p):
    x,y,z=np.moveaxis(p,-1,0)
    r,f,b=profile(y,block)
    # Rotate the descending rings into an oval around the two thighs.
    # The placket and the pockets use exactly this same material space.
    front=(z-(f+b)*.5)/((f-b)*.5)
    Y,Z,B,D=profile(y,[
        (605,1067,356,881,300),(740,1060,290,876,169),
        (875,1061,213,874,20),(950,1068,175,902,-83),
        (1000,1066,151,965,-94),(1045,1056,138,1040,-77),
        (1070,1070,135,1070,-75)])
    u=smooth(1070,1030,y)
    v=smooth(1045,867,y)
    h=B+(Y-B)*(front+1)/2
    top=smooth(-.5,1,front)
    h+=v*(3*sin(x*.038+y*.037)+3*sin(y*.065)+top*(10*bell((abs(x)-83)/55)-5*bell(x/39)))
    # Retain thickness on the lap even for the turned-in lower edge.
    forward=D+(Z-D)*(front+1)/2
    return vec(x*(1-.085*v),y+(h-y)*u,z+(forward-z)*u)

def main_coat(a):
    coat=Piece(a,108,'BodiceMelton','Melton',seat=lap)
    details=Piece(a,109,'BodiceFacing','Melton',seat=lap)
    u,v=grid(124,98)
    t=(u-.5)*tau
    y=610+764*v
    p=shell(t,y)
    x,_,z=np.moveaxis(p,-1,0)
    ao=1-.27*bell((abs(t)-1.47)/.35)*bell((y-1180)/145)-.19*bell((y-621)/7)
    ao-=.32*bell((abs(x)-22)/6)*(z>55)
    ao-=.42*bell((y-1316)/55)*(z>5)
    ao-=.31*bell((abs(t)-.82)/.45)*smooth(732,753,y)*smooth(926,885,y)
    for Y in rows:
        ao-=.36*bell((y-Y+7)/16)*bell(x/79)*(z>80)
    coat.add(p,10*u,y/91,ao,wrap=True)
    u,v=grid(124,6)
    coat.add(shell((u-.5)*tau,610+v*15,-7*smooth(0,.23,v)),10*u,v*.22,.57,flip=True,wrap=True)
    # Folded centre overlap and inset piping.
    u,v=grid(14,99)
    y=610+715*v
    r=profile(y,block)[0]
    t=np.arcsin(power((u-.5)*43/r,1/.88))
    lift=5*smooth(0,.16,np.minimum(u,1-u))+.45
    details.add(shell(t,y,lift),u*.5,y/91,.67+.33*smooth(0,.2,np.minimum(u,1-u)))
    for s in [-1,1]:
        h=np.linspace(615,1315,112)
        details.tube(shell(s*np.arcsin((16/profile(h,block)[0])**(1/.88)),h,5.6),.83,.73,5)
        for L in [0,1]:
            u,v=grid(36,18 if L else 28)
            t=s*(.815+(u-.5)*(.846 if L else .81))
            e=np.minimum(u,1-u)
            y=(861 if L else 751)+(53 if L else 150)*v+8*(u-.5)+(1-v)*((8 if L else 17)*bell(e/.09)-(12 if L else 4)*sin(pi*u)**2)
            lift=(16 if L else 10)*smooth(0,.067,e)*smooth(1,.86,v)*(1-.26*bell(v/.08))+1.2
            ao=.98-.29*bell(e/.048)-.27*bell(v/.06)-(.19 if L else .5)*bell((v-.78)/.13)
            details.add(shell(t,y,lift),u*1.52,v*(.56 if L else 1.7),ao,flip=s<0)
            h=np.linspace(.07,.93,55)
            y=(867 if L else 758)+8*(h-.5)-(12 if L else 4)*sin(pi*h)**2
            details.tube(shell(s*(.815+(h-.5)*(.846 if L else .81)),y,17.3 if L else 11.3),.94,.7,5,ref=(0,1,0))
        h=np.linspace(614,1275,97)
        details.tube(shell(1.59*s+0*h,h,0),1.5,.7,7)
    t=np.linspace(-pi,pi,180)
    details.tube(shell(t,624+0*t,.45),1,.72,6,ref=(0,1,0))

rows=[1208,1136,1064]
def closures(a):
    wood=Piece(a,110,'BodiceToggles','Walnut')
    cord=Piece(a,111,'BodiceLacing','Cord')
    tabs=Piece(a,97,'BodiceTabs','Hide')
    for i,Y in enumerate(rows):
        def front(x,y,d):
            t=np.arcsin(power(x/profile(y,block)[0],1/.88))
            p=shell(t,y)
            return p+vec(0,0,d)
        for s in [-1,1]:
            u,v=grid(13,12)
            x=s*(41+u*43)
            w=(7+12*u)*(.52+.48*smooth(0,.19,np.minimum(u,1-u)))
            y=Y+w*(2*v-1)
            tabs.add(front(x,y,3.5*sin(pi*v)**.26*sin(pi*u)**.22+.4),u,v,.75+.25*sin(pi*v),flip=s<0)
            for sign in (-1,1):
                h=np.linspace(0,1,26)
                cord.tube(front(s*(54-52*h),Y+sign*(4+4*h),5+6*h+3*sin(pi*h)),2.25,.93,9)
                h=np.linspace(.15,.88,15)
                tabs.tube(front(s*(41+h*43),Y+sign*(5+12*h),3),.7,1,5)
        u,v=grid(18,29)
        x=(v-.5)*49
        ang=u*tau
        radius=(6.7+1.75*sin(3*pi*v)-.6*cos(6*pi*v))*smooth(-.042,.086,np.minimum(v,1-v))**.55
        y=Y+x*(.23-.038*i)+1.4*cos(v*tau)+radius*cos(ang)
        wood.add(front(x+3,y,17+radius*sin(ang)),v,u,.8+.2*cos(ang),wrap=True)
        h=np.linspace(0,1,36)
        cord.tube(front(2+3*sin(pi*h),Y-8*cos(pi*h),11+13.6*sin(pi*h)),2.2,1,9,ref=(1,0,0))

def sleeves(a):
    sleeve=Piece(a,104,'Sleeves','Melton')
    for s,k in [(1,7),(-1,31)]:
        def rig(p):
            return k,k+1,smooth(280,365,abs(p[...,0]))
        def arm(t,x,d=0):
            r=profile(x,[(65,4),(79,37),(101,53),(125,59),(162,58),(245,53),(325,50),(366,52),(436,48),(492,44),(524,45),(540,43),(548,38)])[0]
            r+=d+1.35*sin(6*t+.024*x)+.65*sin(9*t-.022*x)
            r+=bell((x-336)/56)*(2.65*sin(.132*x+3*sin(t))+.95*cos(x*.22+3*t))
            r+=bell((x-485)/38)*2*sin(x*.164-1.9*cos(t))
            return vec(x*s,1317+r*cos(t),-16.7+r*sin(t))
        u,v=grid(46,75)
        x=65+479*v
        ao=1-.19*bell((x-516)/5)-.15*bell((x-340)/37)-.21*bell((x-94)/31)
        sleeve.add(arm(u*tau,x),u*3.58,x/91,ao,flip=s<0,wrap=True,rig=rig)
        u,v=grid(52,12)
        sleeve.add(arm(tau*u,514+30*v,3.3*sin(pi*v)**.44),u*3.58,v*.34,.97-.22*bell((v-.15)/.067),flip=s<0,wrap=True,rig=rig)
        u,v=grid(52,5)
        sleeve.add(arm(tau*u,544-9*v,-24*v),u*3.58,v*.31,1-.7*v,flip=s<0,wrap=True,rig=rig)

def denim(a):
    m=Piece(a,100,'Denim','Selvedge',seat=lambda p:p+vec(0,0,-4*bell((p[...,1]-492)/44)))
    for s,k in [(1,25),(-1,49)]:
        def leg(p):
            y=p[...,1]
            t=smooth(553,449,y)+smooth(239,190,y)
            j=np.minimum(t.astype(int),1)
            return k+j,k+j+1,t-j
        u,v=grid(40,82)
        t=tau*u
        y=155+663*v
        r,z=profile(y,[(155,22,-5),(186,22,-4),(206,31,-3),(245,29,-1),(340,44,1),(395,45,4),(481,41,10),(510,43,10),(616,54,9),(818,64,9)])
        r+=1.6*bell((y-217)/36)*sin(y*.25+2*sin(t))+2.4*bell((y-496)/33)*sin(y*.16+2.6*cos(t))
        r+=.88*sin(7*t+.013*y)+1.13*bell(cos(t)/.08)
        x=np.interp(y,[155,497,956],[97,90,57])+r*sin(t)
        p=vec(s*x,y,z+r*cos(t)*1.13)
        m.add(p,u*4.5,y/55,.93-.32*bell(cos(t)/.053)-.4*bell((y-181)/27)-.34*smooth(527,633,y),flip=s<0,wrap=True,rig=leg)

def neckwear(a):
    collar=Piece(a,96,'BodiceRib','Rib')
    scarf=Piece(a,106,'BodiceCheck','Check')
    ends=Piece(a,107,'BodiceTassels','Check')
    hood=Piece(a,105,'Hood','Melton')
    u,v=grid(96,13)
    t=u*tau
    r=41+1.6*cos(42*t)+3*bell((v-.9)/.08)
    collar.add(vec(r*sin(t),1354+47*v,1+(r+12)*cos(t)),u*3,v,.84+.16*cos(42*t),wrap=True)
    u,v=grid(96,28)
    t=(u-.5)*tau
    fall=13*cos(t)+7*sin(2*t+.8)+7*sin(t+.2)
    y=1325+72*v-fall
    r=47+5*sin(pi*v)+2.7*sin(10*v+2*sin(t)+.8)+2*sin(4*t+v*3)
    x=(r-6+27*smooth(.34,.8,cos(t)))*sin(t)
    z=15+(r+39)*cos(t)
    scarf.add(vec(x,y,z),u*5.5,v*.96,.89-.16*cos(v*11+2*sin(t)),wrap=True)
    for s in [-1,1]:
        def tail(u,v):
            x=s*(12+(41 if s>0 else 56)*v+(u-.5)*(60+13*v))
            y=1360-(134 if s>0 else 108)*v+10*(u-.5)+3*sin(4*u)
            z=profile(v,[(0,101),(.21,117),(.38,124),(.67,150 if s>0 else 138),(1,168 if s>0 else 154)])[0]
            z+=4*sin(u*10+v*2)+4*sin(u*5-v)-30*u*v+(11 if s>0 else 5)
            return vec(x,y,z)
        u,v=grid(29,38)
        ends.add(tail(u,v),u*.88+.1,2.11*v if s>0 else 1.64*v,.94-.2*bell((u-.95)/.05),flip=s>0)
        for j in range(18):
            h=np.linspace(0,1,8)
            end=tail(j/17,1)
            path=end+vec(s*h*(5+1.8*sin(j))+sin(h*6+j),-h*(14+2*sin(2*j)),h*5+sin(h*4+j))
            ends.tube(path,1.55-.68*h,.85 if j%2 else 1,5)
    # Rolled hood around the outside of the curtain of long hair.
    u,v=grid(82,30)
    def hood_at(u,v):
        t=(u-.5)*pi
        k=cos(t)
        roll=6*sin(v*12+1.7*k)+6*bell((v-.91)/.07)
        x=sin(t)*(170+roll-84*abs(sin(t))**12)
        z=48-243*k**.92-roll
        y=1285+73*v-(156-94*v)*k**1.4+6*sin(t*3+v)
        return vec(x,y,z)
    hood.add(hood_at(u,v),u*7,v*1.45,.83+.14*cos(v*11),flip=True)
    t=np.linspace(0,1,121)
    hood.tube(hood_at(t,1),5*smooth(-.01,.045,np.minimum(t,1-t))+.15,.9,10,ref=(0,1,0))
    hood.tube(hood_at(t,.07),3,.64,8,ref=(0,1,0))

if __name__=='__main__':
    a=Coat()
    main_coat(a)
    closures(a)
    sleeves(a)
    denim(a)
    neckwear(a)
    a.export()
