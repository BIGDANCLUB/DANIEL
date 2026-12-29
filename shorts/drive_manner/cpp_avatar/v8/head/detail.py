"""Ear shell, helix, concha and the paired sapphire drops."""
from mesh import *

def ears():
    for s,side in [(1,'L'),(-1,'R')]:
        def pt(x,y,z=0):
            base=ga((y-14)/16)*smooth((-x-3)/14)
            return np.array([s*(106+.605*x+.81*z-7*y/34-16*base),264+y,-35-.888*x+.59*z+10*y/34+10*base])
        m=Mesh('Ear.'+side,'FaceSkin',flip=s<0,line=.62)
        # Front and rear share one rolled edge. The lobe softens into the jaw.
        cross=[(.12,-7),(.36,-7.8),(.56,-7),(.74,-5.5),(.9,-3.8),(.98,-2),
               (1,0),(.976,3.1),(.939,5.7),(.877,7.2),(.82,6.5),(.764,4),
               (.72,1.5),(.68,.2),(.61,.15),(.54,.22),(.47,.1),(.40,-.2),(.33,-.6),(.26,-.8),(.19,-1.),(.12,-1.),(.057,-.9)]
        n=32
        def relief(x,y):
            # Smooth distance to the fork of the antihelix and to the tragus.
            def dist(points):
                result=1.e5
                for (a,b),(c,d) in zip(points,points[1:]):
                    t=sat(((c-a)*(x-a)+(d-b)*(y-b))/((c-a)**2+(d-b)**2))
                    result=min(result,(x-mix(a,c,t))**2+(y-mix(b,d,t))**2)
                return result
            h=dist([(-8,17),(1,11),(6,6),(7,1),(5,-7),(9,-17)])
            k=dist([(-10,-16),(-6,-11),(1,-8),(5,-7)])
            spur=dist([(-13,-4),(-9,1),(-10,6),(-14,9)])
            return 5.8*exp(-min(h/17,k/12+.33,spur/14+.08))

        for i,(r,d) in enumerate(cross):
            row=[]
            for j in range(n):
                a,b=unitcircle(j,n)
                x=23*r*a*(1-.18*b)-1.5
                y=34.8*r*b
                lobe=smooth((y-11)/18)
                z=d+((lobe*(5-d)+relief(x,y)*smooth((.8-r)/.14)) if i>6 else 0)
                u=.61+.078*(i<=6)+x*.0014
                v=.87+y*.0021
                row.append(m.v(pt(x,y,z),(u,v),ao=.65+.35*smooth(z/5)))
            if i:m.span(prev,row)
            else:m.cap(row,pt(-1.5,0,-7),(.6859,.87))
            prev=row
        m.cap(prev,pt(-1.5,0,-1.1),(.6079,.87),True)
        def mount(x,y,z):
            return np.array([s*(98.2+x*.83+.56*z),296.5+y,-17.9-x*.56+.83*z])
        bone='leftPendant' if s>0 else 'rightPendant'
        ellipsoid('Stud.'+side,'Metal',mount(0,0,0),(4.6,5.7,2.6),16,8,rot=-s*.52)
        ellipsoid('Cabochon.'+side,'Gem',mount(0,0,1.8),(3.6,4.4,2.2),16,7,rot=-s*.52)
        ellipsoid('Pin.'+side,'Metal',mount(0,0,-5),(1.7,1.7,6.4),8,5,rot=-s*.52)
        # The stone is seated in a thin, raised circular flange.
        for k in range(2):
            m=Mesh('Link.seat.%s.%d'%(side,k),'Metal','head' if k==0 else bone,line=.22,flip=s<0)
            for i in range(6):
                ca,sa=unitcircle(i,6)
                row=[]
                for j in range(14):
                    a,b=unitcircle(j,14)
                    if k==0:
                        p=mount(a*(3.86+.49*ca),b*(4.77+.49*ca),1.88+.52*sa)
                    else:
                        p=mount(a*(1.12+.40*ca),12.48+.49*sa,-b*(.91+.45*ca))
                    row.append(m.v(p,(j/14,i/6)))
                if i:m.span(prev,row)
                else:first=row
                prev=row
            m.span(prev,first)
        for k in range(4):
            a,b=unitcircle(k,4)
            ellipsoid('Prong.%s.%d'%(side,k),'Metal',mount(3.46*a,4.22*b,2.54),(.62,.72,.84),6,4,rot=-s*.52,line=.18)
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
        m=Mesh('Bezel.'+side,'Metal',bone,line=.62,flip=s<0)
        outline=[(0,-18),(.79,-17.5),(9.35,-.75),(9.5,0),(9.35,.75),(.79,17.5),
                 (0,18),(-.79,17.5),(-9.35,.75),(-9.5,0),(-9.35,-.75),(-.79,-17.5)]
        for i,(w,z) in enumerate([(1,0),(.988,.82),(.954,1.21),(.911,1.09),(.876,.52),(.876,-.41),(.934,-.91),(.98,-.69)]):
            row=[m.v(mount(w*x,w*y+30,z),(j/12,i/8)) for j,(x,y) in enumerate(outline)]
            if i:m.span(prev,row)
            else:first=row
            prev=row
        m.span(prev,first)
        m=Mesh('Sapphire.'+side,'Gem',bone,line=.25,flip=s<0)
        for i,(r,z) in enumerate([(.18,-3.3),(.85,-1.3),(.92,0),(.893,.87),(.49,3.1)]):
            row=[]
            for j in range(8):
                a,b=unitcircle(j,8)
                size=r/(abs(a)+abs(b))
                row.append(m.v(mount(9.5*size*a,30+18*size*b,z),(i/4,j/8)))
            if i:m.span(prev,row)
            else:m.cap(row,mount(0,30,-3.7))
            prev=row
        m.cap(row,mount(0,30,3.5),flip=True)
        for sidepoint,at in enumerate([(0.,11.96),(9.06,30.),(-9.06,30.),(0.,47.39)]):
            ellipsoid('Setting.%s.%d'%(side,sidepoint),'Metal',mount(*at,.78),(.72,1.15,.7),6,4,bone,rot=-s*.52,line=.24)
