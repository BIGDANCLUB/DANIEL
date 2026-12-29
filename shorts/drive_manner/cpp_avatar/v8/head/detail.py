"""Ear shell, helix, concha and the paired sapphire drops."""
from mesh import *

def ears():
    for s,side in [(1,'L'),(-1,'R')]:
        def pt(x,y,z=0):
            return np.array([s*(108+.576*x+.847*z-8.5*y/35),265+y,-13-.971*x+.56*z+10*y/35])
        m=Mesh('Ear.'+side,'FaceSkin',flip=s<0,line=.62)
        # Front and rear share one rolled edge
        cross=[(.06,-7),(.24,-7.8),(.42,-7.3),(.59,-6.5),(.77,-5.4),(.91,-3.7),(.99,-1.5),
               (1,0),(.993,2.5),(.964,4.9),(.912,6.5),(.854,7.3),(.791,7),(.741,5.2),
               (.71,2.4),(.673,.8),(.59,.7),(.51,1.9),(.436,2.2),(.358,1.3),(.28,-.2),(.20,-1.1),(.101,-1.3)]
        n=36
        for i,(r,d) in enumerate(cross):
            row=[]
            for j in range(n):
                a,b=unitcircle(j,n)
                x=24*r*a*(1-.17*b)
                y=36.5*r*b-1
                lobe=smooth((y-9)/20)
                z=d+(lobe*(5-d)+1.3*ga((x+9)/6)*ga(y/14) if i>8 else 0)
                u=.61+.078*(i<=7)+x*.00135
                v=.871+y*.002
                row.append(m.v(pt(x,y,z),(u,v),ao=.8+.2*smooth(z/5)))
            if i:m.span(prev,row)
            else:m.cap(row,pt(0,-1,-7),(.688,.871))
            prev=row
        m.cap(prev,pt(0,-1,-1.3),(.61,.871),True)
        def mount(x,y,z):
            return np.array([s*(97.2+x*.87+.49*z),297.4+y,10-x*.49+.87*z])
        bone='leftPendant' if s>0 else 'rightPendant'
        ellipsoid('Stud.'+side,'Metal',mount(0,0,0),(4.6,5.7,2.6),16,8,rot=-s*.52)
        ellipsoid('Cabochon.'+side,'Gem',mount(0,0,1.8),(3.6,4.4,2.2),16,7,rot=-s*.52)
        ellipsoid('Pin.'+side,'Metal',mount(0,0,-5),(1.7,1.7,6.4),8,5,rot=-s*.52)
        for k in range(2):
            m=Mesh('Link.%s.%d'%(side,k),'Metal',bone if k else 'head',line=.42,flip=s<0)
            for i in range(8):
                ca,sa=unitcircle(i,8)
                row=[]
                for j in range(12):
                    a,b=unitcircle(j,12)
                    x=a*(1.45+.50*ca)
                    y=b*(2.33+.50*ca)
                    z=.50*sa
                    if k:x,z=-z,x
                    row.append(m.v(mount(x,6.85+3.5*k+y,z),(j/12,i/8)))
                if i:m.span(prev,row)
                else:first=row
                prev=row
            m.span(prev,first)
        m=Mesh('Bezel.'+side,'Metal',bone,line=.62,flip=s>0)
        outline=[(0,-18),(.79,-17.5),(9.35,-.75),(9.5,0),(9.35,.75),(.79,17.5),
                 (0,18),(-.79,17.5),(-9.35,.75),(-9.5,0),(-9.35,-.75),(-.79,-17.5)]
        for i,(w,z) in enumerate([(1,0),(.988,.82),(.942,1.21),(.876,1.09),(.832,.52),(.832,-.41),(.891,-.91),(.98,-.69)]):
            row=[m.v(mount(w*x,w*y+30,z),(j/12,i/8)) for j,(x,y) in enumerate(outline)]
            if i:m.span(prev,row)
            else:first=row
            prev=row
        m.span(prev,first)
        m=Mesh('Sapphire.'+side,'Gem',bone,line=.25,flip=s<0)
        for i,(r,z) in enumerate([(.18,-3.3),(.81,-1.3),(.884,0),(.85,.87),(.47,3.1)]):
            row=[]
            for j in range(8):
                a,b=unitcircle(j,8)
                size=r/(abs(a)+abs(b))
                row.append(m.v(mount(9.5*size*a,30+18*size*b,z),(.5+.5*size*a,.5+.5*size*b)))
            if i:m.span(prev,row)
            else:m.cap(row,mount(0,30,-3.7))
            prev=row
        m.cap(row,mount(0,30,3.5),flip=True)
