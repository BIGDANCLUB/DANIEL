"""Ear shell, helix, concha and the paired sapphire drops."""
from mesh import *

def ears():
    for s,side in [(1,'L'),(-1,'R')]:
        def pt(x,y,z=0):
            base=ga((y-12)/19)*smooth((-x-4)/15)
            # Bury the medial root of the rim in the temple. Retain the
            # original frame for the ear and the stud on the lobe.
            root=ga((y+12)/10.5)*smooth((-x-6)/12)
            z*=1.-.62*root
            return np.array([s*(106+.605*x+.81*z-7*y/34-14.2*base-3.9*root),
                             264+y,-35-.888*x+.59*z+10*y/34+10*base])
        m=Mesh('Ear.'+side,'FaceSkin',flip=s<0,line=.62)
        # Front and rear share one rolled edge. The lobe softens into the jaw.
        cross=[(.12,-7),(.36,-7.8),(.56,-7),(.74,-5.5),(.88,-4.1),(.959,-2.83),
               (.99,-1.55),(1,0),(.994,1.62),(.979,3.31),(.952,4.98),(.922,6.28),
               (.89,7.06),(.858,7.25),(.825,6.82),(.796,5.77),(.769,4.13),
               (.744,2.21),(.71,.91),(.67,.35),(.619,.09),(.558,.04),
               (.496,.01),(.434,-.16),(.372,-.43),(.31,-.73),(.248,-.94),
               (.186,-1.07),(.124,-1.12),(.078,-1.1),(.039,-1.1)]
        n=56
        ridge=7
        # Let the two crura blend into each other at their junction.
        def path(points):
            spline=Curve([(j,*p) for j,p in enumerate(points)])
            return [spline(t/4) for t in range(4*(len(points)-1)+1)]
        helix=path([(-7,16),(.8,11),(6,5),(7,-1),(5,-7),(8,-16)])
        fork=path([(-10,-16),(-5.5,-11),(1,-8),(5,-7)])
        tragus=path([(-13,-4),(-9,1),(-10,6),(-14,9)])
        def relief(x,y):
            # Smooth distance to the fork of the antihelix and to the tragus.
            def dist(points):
                result=1.e5
                for (a,b),(c,d) in zip(points,points[1:]):
                    t=sat(((c-a)*(x-a)+(d-b)*(y-b))/((c-a)**2+(d-b)**2))
                    result=min(result,(x-mix(a,c,t))**2+(y-mix(b,d,t))**2)
                return result
            a=exp(-dist(helix)/18)
            b=.72*exp(-dist(fork)/12)
            c=.86*exp(-dist(tragus)/15)
            return 5.8*(1.-(1.-a)*(1.-b)*(1.-c))-1.74*ga((x+2)/6)*ga((y-3.6)/6)

        for i,(r,d) in enumerate(cross):
            row=[]
            for j in range(n):
                a,b=unitcircle(j,n)
                x=23*r*a*(1-.18*b)-1.5
                y=34.8*r*b
                lobe=smooth((y-12)/16)
                z=d
                if i>ridge:
                    fullness=(5.18-.009*(x+1.5)**2)*(1-exp(-24*(1-r)))**.65
                    rim=mix(d,fullness,lobe)
                    z=rim+relief(x,y)*smooth((.797-r)/.17)*(1-lobe)*smooth((21-y)/10)
                u=.61+.078*(i<=ridge)+x*.0014
                v=.87+y*.0021
                row.append(m.v(pt(x,y,z),(u,v),ao=.60+.4*smooth((z+2.7)/8)))
            if i:m.span(prev,row)
            else:m.cap(row,pt(-1.5,0,-7),(.6859,.87))
            prev=row
        z=-1.1+relief(-1.5,0)
        centre=m.v(pt(-1.5,0,z),(.6079,.87),ao=.60+.4*smooth((z+2.7)/8))
        for j in range(n):m.face(prev[j-1],centre,prev[j])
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
