"""Three goldfish. +Y points to the mouth. Angles are in radians, length is one unit."""
import studio
from birds import Scene,Camera,at,globe,lattice,rz,rx,ry,unit,vec,ease,np,sin,cos,pi
from look import ptr
from surface_check import LIB
import ctypes as ct

FISH_STYLE='A'
STYLES={'A':('Marmalade','ff9423','f45a1c','ff6430','df3924','ffcc51','ffd165'),
        'B':('Ribbon','fffcf1','e6c9ca','ff5347','cd3044','fff3e1','ff3e35'),
        'C':('Inky','414269','282541','373356','241f40','8981ad','706498')}
def fish(s,t=0,style=FISH_STYLE,yaw=pi/2,pitch=0,roll=0,mood='',fold=0,gape=0,beat=1):
    _,base,dark,fin,shade,tip,belly=STYLES[style]
    long=style=='B'
    moor=style=='C'
    R=rz(pi+yaw)@rx(pitch)@ry(roll)
    view=R.T@vec(0,-1,0)
    body=s.mat(base,dark,1.12,71,alt=belly,altshadow=('d1273a' if long else 'ff9131' if not moor else '4d456c'))
    wing=s.mat(fin,shade,1.0,1,alt=tip,altshadow='ffaf88' if long else 'ff9832' if not moor else '685678')
    line=s.mat('ffbf81' if not moor else '8981a6',width=0,group=1,lit=1)
    ink=s.mat('29182a',width=0,group=71,lit=1)
    cream=s.mat('fff5cf',width=0,group=71,lit=1)
    pink=s.mat('ff8583' if long or moor else 'ff665b',width=0,group=71,lit=1)
    q=np.linspace(-1,1,21)
    start=len(s.verts)
    with at(s,(0,0,0),R):
        # The blunt nose, deep belly and tapered caudal peduncle share one surface.
        a,b,c=.224,.322 if not long else .296,.261 if not long else .267
        center=.14 if not long else .16
        def skin(x,y,z):
            return np.stack([a*x*(1+.20*y),center+b*y,c*z*(1+.24*y)+.023*np.minimum(y,0)**2],-1)
        g=globe(80)
        x,y,z=g.T
        p=skin(x,y,z)
        normal=unit(np.stack([x/(a*(1+.2*y)),(y-.2*x*x/(1+.2*y)-.24*z*z/(1+.24*y))/b,z/(c*(1+.24*y))],1))
        mask=-z-.55+.1*np.sin(y*4)
        if long:
            mask=np.maximum.reduce([z-.63+.17*y+.12*np.cos(6*y), .27-(y+.46)**2*2-(z-.08)**2, .075-(z-.27)**2-(y-.05)**2])
        s.mesh(p,normal,lattice(41,80),body,mask)
        # Caudal fan. The wave travels backwards with a lag across the rays.
        u,h=np.mgrid[0:1:42j,0:2*pi:61j]
        u,h=1-(1-u[:,:-1])**1.65,h[:,:-1]
        for side in ([-1,1] if long else [0]):
            def fan(u,h):
                v=np.cos(h)
                fl=1-.64*fold
                r=(.055+(.185 if not long else .091)*u**1.12)*fl
                cap=np.sqrt(1-u**6)
                w=(.438 if not long else .49)*u
                y=-.084-w*(.94+.14*(v*cap)**2+.015*np.cos(v*cap*10))+.027*side*u + .014*long
                z=.024+r*v*cap+side*.198*u*fl+.027*u*np.sin(9*t-4*u)*beat
                x=.032*np.sin(h)*cap+.143*u**1.3*np.sin(11*t-3.4*u+.31*v*cap)*beat+side*.061*u
                return np.stack([x,y,z],-1)
            s.surface(fan(u,h),wing,mask=(u-.80+.06*np.cos(4*np.cos(h))).ravel())
            for j in ([-.46,.42] if long else [-.66,-.27,.22,.62]):
                w=np.linspace(.26,.79,14)
                for sign in [-1,1]:
                    ray=fan(w,np.arccos(j)*sign)+[.002*sign,0,0]
                    s.line(ray,.0029*np.sin(np.linspace(.1,3,14))**.5,line)
        # Dorsal sail and ventral pair.
        cap=(1-u**5)**.52
        v=np.cos(h)
        s.surface(np.stack([.031*np.sin(h)*cap, .089-.13*u+(.166-.077*u)*cap*v, .142+(.215-.151*fold)*u+.042*v*u*cap],-1),wing,mask=(u-.83).ravel())
        for i in [-1,1]:
            wave=(1-fold)*(.11+.04*sin(t*10+i))
            s.surface(np.stack([i*(.165+u*wave+.024*cap*np.sin(h)),.11-.18*u+.03*v*cap,-.056-u*(.117-.105*fold)+.072*v*cap],-1),wing,mask=(u-.78).ravel())
            s.oval((i*.065,.055,-.219+.073*fold),(.03,.057,.097),wing,rx(-.65-.50*fold),24)
            def point(y,z,lift=.003):
                z=(z-.023*np.minimum(y,0)**2)/c/(1+.24*y)
                return skin(i*np.sqrt(np.maximum(0,1-y*y-z*z)),y,z)+[i*lift,0,0]
            for j,(Y,Z,r) in enumerate([(-.23,.27,.047),(-.405,.16,.029),(-.10,.39,.023)]):
                s.oval(point(Y,Z*.34),(.007,r*.85,r*.68),cream if not j else line,n=16)
            if view[1]>-.36 or i*view[0]>.3:
                # Surface blush, with a warm crescent of light over the crown.
                rr,theta=np.mgrid[0:1:5j,0:2*pi:32j]
                if view[1]<=.85: s.surface(point(.425+.151*rr*np.cos(theta),-.106+.026*rr*np.sin(theta)),pink)
                s.surface(point(.435+.125*rr*np.cos(theta),.186+.012*rr*np.sin(theta)),cream)
                if .85<view[1]:
                    X=(.134+.037*rr*np.cos(theta))*(1.10 if moor else 1)
                    Z=-.102+.018*rr*np.sin(theta)
                    Y=np.full_like(X,.78)
                    for _ in range(7):
                        Y=np.sqrt(np.maximum(0,1-(X/(a*(1+.20*Y)))**2-(Z/(c*(1+.24*Y)))**2))
                    s.surface(np.stack([X*i,center+b*Y+.003,Z],-1),pink)
            near=i*view[0]
            if near<-.73: continue
            eye=point(.625+.202*max(0,view[1]),.027,.016 if moor else .002)
            radius=(.103 if moor else .085)*(1+.094*(mood=='surprise'))
            if moor:
                s.oval(eye,(.111,.113,.118),body,n=42)
            normal=unit(vec(.72*i,.7,.085)+view*(1.65 if near>-.28 else .22))
            T=rz(-np.arctan2(normal[0],normal[1]))@rx(np.arcsin(normal[2]))
            with at(s,eye+normal*(.086 if moor else .009),T,radius):
                if moor or mood!='sleep':
                    s.oval((0,-.12,0),(1.105,.46,1.13),cream,n=44)
                if mood=='sleep':
                    s.line(np.stack([q,.36-.21*q*q,-.19*(1-q*q)],1),.064+.067*(1-q*q),ink)
                else:
                    s.oval((0,.02,0),(1,.45,1.023),s.mat('321d2c',width=0,lit=1,group=71,alt='a95433'),n=44,mask=-globe(44)[:,2]-.38)
                    s.oval((0,.13,.077),(.86,.38,.85),ink,n=36)
                    for X,Z,r in [(.29,.35,.294),(-.325,-.22,.134),(.06,-.70,.07)]:
                        s.oval((X+.057*sin(t*3),.478 if r>.1 else .37,Z+.04*cos(t*4)),(r,.081,r),s.mat('ffffff',width=0,group=71,lit=1),n=22)
                if mood in ('sad','surprise','happy'):
                    s.line(np.stack([.65*q,.44-.12*q*q,1.29+.2*(mood=='surprise')+.16*(1-q*q)-.26*i*q*(mood=='sad')],1),.046+.048*(1-q*q),ink)
        y=center+b
        gape=max(gape, .48*(mood=='surprise'),.74*(mood=='happy'))
        z=-.042
        if gape>.12:
            r=.009+.032*gape
            s.oval((0,y+.005,z),(.038,.026,r+.009),pink,n=28)
            s.oval((0,y+.019,z),(.029,.018,r),ink,n=28)
            if mood=='happy': s.oval((0,y+.031,z-.016),(.021,.007,.011),pink)
        else:
            bend=.091*view[0]
            X=.054*q+bend
            Z=z+(.024 if mood!='sad' else -.017)*q*q
            s.line(np.stack([X,y+.005-2.35*X*X-1.8*Z*Z,Z],1),.0065+.001*(1-q*q),ink,12)
    return np.concatenate([v[:,:3] for v in s.verts[start:]])

def portrait(length,**opts):
    s=Scene('study')
    pts=fish(s,**opts)
    lo,hi=pts[:,[0,2]].min(0),pts[:,[0,2]].max(0)
    w,h=np.ceil((hi-lo)*length+18).astype(int)
    cx,cz=(lo+hi)/2
    cam=Camera((cx,0,cz),(0,-1,0),w/length)
    sun=Camera(cam.o,(-.45,-1,1.36),1.7)
    v,f,m=s.arrays()
    ss=2
    buf=np.zeros((h*ss,w*ss,4),np.uint8)
    colors=np.array([[0,0,0],[0,0,0],[46,29,49],[9,0,0]],np.float32)
    cameras=np.array([cam.data(length*ss),sun.data(384/1.7)],np.float32)
    LIB.fish_layer(ptr(v),len(v),ptr(f),len(f),ptr(m),ptr(cameras),int(w*ss),int(h*ss),384,ct.c_float(ss*max(1.75,length*.0106)),ptr(colors),ptr(buf))
    return buf,cam.project([[0,0,0]],w,h)[0],pts
