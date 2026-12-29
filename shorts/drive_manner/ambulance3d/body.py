"""Continuous high-roof shell, cut-out windows, moving skins and running boards."""
from math import (cos, pi, sin, sqrt)
from geometry import (bezel, box, car, disc, grid, interp, label, loft, mirrored, mix, offset, part, pipe, rr, seq, side, slab, steps, strips, top, tube)

AXLES=(-1.49,1.68)
RADIUS=.345
TRACK=.803
ARCH=.407
BELT=(.996,1.126)
LOW=.258
SILL=1.206
COWL=1.27
HEADER=2.045
SIDES=((-1,'R'),(1,'L'))
B0,B1=-.714,.965
PIVOT=2.237
TAIL=.725
BASE=[(.258,.895),(.275,.919),(.31,.931),(.36,.937),(.392,.938),(.414,.944),(.456,.947),
      (.55,.948),(.81,.949),(.91,.95),(.996,.949),(1.126,.946),(1.171,.944),(1.192,.94),
      (1.206,.936),(1.27,.931),(1.64,.905),(1.93,.876),(2.045,.861),
      (2.068,.868),(2.09,.869),(2.123,.861),(2.28,.842),(2.36,.823),(2.412,.796),
      (2.449,.752),(2.467,.698),(2.476,.617),(2.482,.528)]
NOSE=[(.258,2.648),(.277,2.73),(.328,2.763),(.447,2.772),(.528,2.77),(.557,2.758),
      (.592,2.741),(.609,2.729),(.68,2.716),(.98,2.664),(.996,2.66),(1.126,2.624),
      (1.19,2.598),(1.24,2.565),(1.27,2.538),(1.58,2.33),(1.92,2.077),(2.045,1.975),
      (2.068,1.973),(2.09,1.964),(2.123,1.976),(2.28,1.928),(2.36,1.85),
      (2.412,1.79),(2.449,1.688),(2.467,1.58),(2.476,1.50),(2.482,1.41)]
BACK=[(.258,-2.63),(.31,-2.714),(.374,-2.728),(.458,-2.728),(.483,-2.71),(.51,-2.684),
      (.67,-2.69),(.996,-2.686),(1.126,-2.683),(1.206,-2.68),(1.86,-2.625),
      (2.045,-2.599),(2.068,-2.607),(2.09,-2.615),(2.123,-2.616),(2.28,-2.611),
      (2.36,-2.594),(2.412,-2.568),(2.449,-2.52),(2.467,-2.452),(2.476,-2.38),(2.482,-2.3)]

def width(y):
    return interp(BASE,y)

def zfront(y):
    return interp(NOSE,y)

def zback(y):
    return interp(BACK,y)

def leading(y):
    return zfront(y)-.255

def trailing(y):
    return zback(y)+.168

def fw(y):
    return width(y)-.115

def rw(y):
    return width(y)-.118

def face(x,y,d=0):
    return x,y,zfront(y)-.058*(x/fw(y))**2+d

def rear(x,y,d=0):
    return x,y,zback(y)+.018*(x/rw(y))**2-d

def flank(s):
    return lambda z,y,d=0: (s*(width(y)+d),y,z)

def cab_edge(y):
    return min(PIVOT,leading(y)-.056)

def fillet(s,head):
    # Quarter-elliptical returns have the same endpoints as the adjacent sheet metal.
    if head:
        return lambda t,y,d=0:(s*(fw(y)+(.115+d)*sin(t)),y,leading(y)+(.197+d)*cos(t))
    return lambda t,y,d=0:(s*(rw(y)+(.118+d)*sin(t)),y,trailing(y)-(.15+d)*cos(t))

def sections(lo,hi):
    levels=sorted({lo,hi,*[y for y,x in BASE+NOSE+BACK if lo<y<hi]})
    if car.far:
        keep=[.31,.447,.51,.592,.81,*BELT,1.19,1.24,SILL,COWL,1.93,HEADER,2.09,2.28,2.412,2.467]
        levels=[y for y in levels if y in keep or y in (lo,hi)]
    return levels

def livery(f,us,ys,d=0):
    # Paint and reflective belt share their edges. No floating coplanar stripe planes.
    a=ys[0]
    for b in [v for v in BELT if a<v<ys[-1]]+[ys[-1]]:
        rows=[y for y in ys if a<=y<=b]
        grid('Stripe' if BELT[0]<(a+b)/2<BELT[1] else 'Paint',f,us,rows,d)
        a=b

def returns():
    part('Coachwork')
    levels=sections(LOW,2.482)
    for a,b in ((LOW,.51),(HEADER,2.482)):
        grid('Paint',lambda t,y,d:rear(t*rw(y),y,d),seq(-1,1,steps(24,8)),sections(a,b))
    for s,k in SIDES:
        for head in (False,True):
            livery(fillet(s,head),seq(0,pi/2,steps(8,3)),levels)
        # Rear shoulders, adjacent to the hinged hatch.
        livery(lambda t,y,d:rear(s*mix(TAIL,rw(y),t),y,d),seq(0,1,steps(3)),sections(.51,HEADER))
    head=lambda t,y,d:face(t*fw(y),y,d)
    livery(head,seq(-1,1,steps(36,12)),sections(LOW,COWL))
    grid('Paint',head,seq(-1,1,steps(28,8)),sections(HEADER,2.482))
    for s,k in SIDES:
        upper=lambda t,y,d:flank(s)(mix(trailing(y),leading(y),t),y,d)
        grid('Paint',upper,seq(0,1,steps(26,6)),sections(HEADER,2.482))
    # Fill the crown between the curved end returns with one lightly domed panel.
    w=width(2.482)
    def roof_edge(x,head):
        y=2.482
        u=fw(y) if head else rw(y)
        if abs(x)<=u:
            return (face if head else rear)(x,y)[2]
        t=(abs(x)-u)/(w-u)
        c=sqrt(max(0,1-t*t))
        return leading(y)+.197*c if head else trailing(y)-.15*c
    def crown(x,t,d):
        return (x,2.482+.018*(1-(x/w)**2)*sin(pi*t)+d,mix(roof_edge(x,False),roof_edge(x,True),t))
    xs=seq(-fw(2.482),fw(2.482),steps(18,6))
    for s,k in SIDES:
        xs.extend(s*(fw(2.482)+.115*sin(a)) for a in seq(0,pi/2,steps(8,3))[1:])
    grid('Paint',crown,sorted(xs),seq(0,1,steps(22,4)))
    # Overlapping underside of bumpers and belly.
    box('Well',(0,.255,-.012),(1.36,.152,5.08),.048)
    for z,l in ((2.45,.55),(-2.376,.595)):
        box('Gasket',(0,.267,z),(1.76,.06,l),.027)
    if car.far:
        slab('Paint',top,0,-1.62,2.524,.854,.728,.083,.125)
        for x in (-.48,-.24,.24,.48):
            slab('Paint',top,x,-.48,2.488,.057,3.22,.037,.027)
        return
    # Rolled rain gutters and roof stiffeners catch the light from above.
    for s,k in SIDES:
        f=flank(s)
        pipe('Seal',f,[(trailing(2.05),2.05),(leading(2.05),2.05)],.006,7,.004)
        pipe('Paint',f,[(trailing(2.067),2.067),(leading(2.067),2.067)],.013,9,.004)
        for x in (.23,.39,.55):
            slab('Paint',top,s*x,-.48,2.483,.063,3.38,.036,.031,.01)
    slab('Paint',top,0,-.56,2.488,.085,3.18,.036,.04,.01)
    # Low ventilation pod above the medical compartment.
    for mat,y,w,h,t,r in [('Seal',2.504,.84,.72,.02,.127),('Paint',2.521,.854,.729,.051,.131),
                           ('Paint',2.552,.79,.662,.051,.115)]:
        slab(mat,top,0,-1.62,y,w,h,t,r,.45*t,7)
    for s in (-1,1):
        for i in range(7):
            slab('Graphite',side(s),-1.74+.054*i,2.55,.396,.029,.018,.005,.006)
    # Low-profile radio antenna on a sealed foot.
    disc('Gasket',top,.456,.72,2.506,.057,.044,28,.007)
    tube('Seal',[(.456,2.52,.72),(.456,2.555,.68),(.456,2.598,.466)],.006,9)
    tube('Gasket',[(.456,2.523,.72),(.456,2.551,.684)],.017,10)

def opening(f,x,y,w,h,r,glass,trim=.044,nu=12,nv=6):
    """Fill an entire rectangular wall with a radiused, inset window and a solid reveal."""
    n=steps(6,2)
    nu,nv=steps(nu,3),steps(nv,2)
    def loop(i,radius):
        return rr(x,y,w-2*i,h-2*i,radius,n,nu,nv)
    outer=loop(0,.0002)
    rim=loop(trim,r)
    loft('Paint',f,[(outer,0),(rim,0)])
    if not car.far:
        loft('Paint',f,[(rim,0),(loop(trim+.008,r-.008),-.006),(loop(trim+.01,r-.01),-.043)])
        loft('Liner',f,[(loop(trim+.01,r-.01),-.043),(loop(trim+.02,r-.02),-.066)])
        loft('Liner',f,[(loop(trim+.02,r-.02),-.066),(outer,-.066)])
    border=trim+.026
    inner=loop(border,r-.026)
    seals=[(rim,.002),(inner,.007)] if car.far else [
        (rim,.001),(loop(trim+.006,r-.006),.009),(loop(trim+.013,r-.013),.011),
        (loop(trim+.019,r-.019),.005),(inner,.004)]
    loft('Gasket',f,seals)
    if not car.far:
        loft('Obsidian',f,[(inner,.004),(loop(border+.012,r-.038),.0025)])
        loft('Gasket',f,[(loop(border+.012,r-.038),.0025),(loop(border+.013,r-.039),-.016),
                         (loop(border+.01,r-.036),-.029),(loop(trim+.019,r-.019),-.049)])
    # Structured fill instead of a nonplanar ngon. The top band of the privacy pane
    # is darker, like the sliding ventilation pane above a sandblasted screen.
    b=border+(.009 if not car.far else -.002)
    x0=x-w/2+b
    x1=x+w/2-b
    y0=y-h/2+b
    y1=y+h/2-b
    radius=r-b+trim
    def pane(t,v,d):
        a=max(0,y0+radius-v,v-y1+radius)
        q=radius-sqrt(max(0,radius**2-a*a))
        return f(mix(x0+q,x1-q,t),v,d)
    split=y+h*.153
    values=sorted(set([*seq(y0+radius,y1-radius,nv),
             *[y0+radius*(1-cos(t)) for t in seq(0,pi/2,n)],
             *[y1-radius*(1-cos(t)) for t in seq(0,pi/2,n)]]))
    values=sorted(set(round(v,8) for v in values))
    if glass=='Frost':
        if not car.far:
            grid('FrostBack',pane,seq(0,1,nu),values,-.04,flip=True)
            for yp in (split-.016,split-.031,y0+.035):
                pipe('Etching',f,[(mix(x0+.016,x1-.016,j/nu),yp) for j in range(nu+1)],.00155,4,.005)
        grid('Frost',pane,seq(0,1,nu),[v for v in values if v<split]+[split],.002)
        grid('Tint',pane,seq(0,1,nu),[split]+[v for v in values if v>split],.002)
        if not car.far:
            pipe('Seal',f,[(mix(x0,x1,i/nu),split) for i in range(nu+1)],.005,6,.006)
    else:
        grid(glass,pane,seq(0,1,nu),values,.002)

def windshield():
    part('Greenhouse')
    # Only the glazing is transparent, the cowl and the A pillars are separate metal.
    f=lambda x,y,d:face(x*fw(y)/.81,y,d)
    opening(f,0,(HEADER+COWL)/2,1.62,HEADER-COWL,.087,'Windshield',.014,26,10)
    label(face,0,1.19,.009 if car.far else .004,.295,.112)
    if car.far:
        for x in (-.64,.075):
            pipe('Gasket',f,[(x,1.309),(x+.253,1.366),(x+.64,1.384)],.009,5,.023)
        return
    for x in (-.64,.075):
        a=x+.098
        start=(x,1.308)
        end=(a+.226,1.378)
        disc('Gasket',f,*start,.018,.021,.04,16)
        pipe('Seal',f,[start,(x+.039,1.342),end],.011,8,.037)
        blade=[(u,1.352+.071*(u-a)+.008*cos((u-a)*5)) for u in seq(a-.119,a+.53,13)]
        pipe('Gasket',f,blade,.011,8,.021)
        pipe('Graphite',f,blade,.005,6,.031)
        slab('Seal',f,*end,.036,.06,.019,.031,.006)
    for s,k in SIDES:
        pipe('Seal',face,[(s*fw(y)*.99,y) for y in seq(COWL,HEADER,12)],.005,7,.003)
        pipe('Paint',face,[(s*fw(y)*.964,y) for y in seq(COWL,HEADER,12)],.014,9,.003)
    pipe('Gasket',face,[(x,1.256) for x in seq(-.828,.828,20)],.004,6,.001)
    # Shallow press lines either side of the bonnet.
    for s,k in SIDES:
        pipe('Seal',face,[(s*(.622+.13*(y-.97)),y) for y in sections(.99,1.256)],.003,6)

def archline(z0,z1):
    """Bottom edge of the stamped panel. Wheel openings are real cutouts."""
    line=[(z0,LOW)]
    a=z0
    for axle in AXLES:
        if not z0<axle<z1:
            continue
        left=axle-ARCH
        right=axle+ARCH
        line.extend((z,LOW) for z in seq(a,left,steps(4))[1:])
        line.extend((axle-ARCH*cos(t),RADIUS+ARCH*sin(t)) for t in seq(0,pi,steps(34,12)))
        line.append((right,LOW))
        a=right
    line.extend((z,LOW) for z in seq(a,z1,steps(8,2))[1:])
    return line

def bottom_skin(f,z0,z1):
    line=archline(z0,z1)
    groups=[[]]
    for z,y in line:
        if groups[-1] and abs(groups[-1][-1][0]-z)<.00001:
            groups.append([])
        groups[-1].append((z,y))
    for us in groups:
        if len(us)<2:
            continue
        # Adjacent plates sample the same cross sections, including the spring
        # line of the wheel arch. This keeps the seam closed at either LOD.
        base=LOW if us[0][1]==LOW else RADIUS
        levels=sorted({base,.81,RADIUS,*[y for y,w in BASE if base<y<.81],*([.447,.51,.592] if car.far else [])})
        if car.far:
            levels=[y for y in levels if y in (base,.31,RADIUS,.447,.51,.592,.81)]
        for depth,mat in ([(0,'Paint')] if car.far else [(0,'Paint'),(-.035,'Liner')]):
            v=[f(z,mix(y,.81,(h-base)/(.81-base)),depth) for h in levels for z,y in us]
            car.add(mat,v,strips(len(us),len(levels)),mirrored(f,0,.7,0)^(depth<0))
        if not car.far and us[0][1]==LOW:
            grid('Paint',lambda z,d,y:f(z,LOW-y,d),[a for a,b in us],[-.052,0])
    for axle in AXLES:
        if not z0<axle<z1:
            continue
        arc=seq(0,pi,steps(34,12))
        def radial(t,q,d):
            return f(axle-(ARCH+q)*cos(t),RADIUS+(ARCH+q)*sin(t),d)
        grid('Paint',lambda t,d,q:radial(t,-q,d),arc,[-.036,.003])
        skin=car.active
        part('Coachwork')
        grid('Well',lambda t,d,q:radial(t,-q,d),arc,[-.278,-.037])
        grid('Seal',lambda t,q,d:radial(t,q,d),arc,[.002,.024],-.037)
        if not car.far:
            grid('Well',lambda t,d,q:radial(t,.024+q,d),arc,[-.271,-.037])
        grid('Well',lambda t,y,d:f(axle-(ARCH+y)*cos(t),RADIUS+(ARCH+y)*sin(t),d),
             arc,[-.399,0],-.264)
        for a in (-1,1):
            grid('Well',lambda d,y,b:f(axle+a*(ARCH-b),y,d),[-.27,-.037],[LOW,RADIUS])
        part(skin)
        if car.far:
            grid('Paint',lambda t,q,d:radial(t,q,d),arc,[0,.029],.008)
        if not car.far:
            for a in (-1,1):
                grid('Paint',lambda d,y,b:f(axle+a*(ARCH-b),y,d),[-.037,.001],[LOW,RADIUS])
            # Rolled lip and inner liner, surrounding the tire.
            vals=[(0,.003),(.007,.011),(.019,.012),(.033,.004),(.041,.0009)]
            for (q0,h0),(q1,h1) in zip(vals,vals[1:]):
                grid('Paint',lambda t,a,d:radial(t,mix(q0,q1,a),mix(h0,h1,a)+d),arc,[0,1])
            pipe('Well',f,[(axle-ARCH*cos(t),RADIUS+ARCH*sin(t)) for t in arc],.006,6,-.021)
            part('Coachwork')
            slab('Well',f,axle-.404,.262,-.094,.025,.208,.194,.01,.008)
            part(skin)
    grid('Paint',f,sorted(set(z for z,y in line)),sections(.81,.996))
    grid('Stripe',f,seq(z0,z1,steps(10,2)),list(BELT))
    grid('Paint',f,seq(z0,z1,steps(10,2)),sections(BELT[1],SILL))

def car_side(s,k):
    f=flank(s)
    for index,(z0,z1) in enumerate(((-2.414,B0),(B0,B1),(B1,PIVOT))):
        if index==0:
            part('Coachwork')
        if index==1:
            part('Slide_'+k,(s*.93,.305,B0),travel=-1.43)
        if index==2:
            part('Door_'+k,(s*.922,.31,PIVOT),degreesOpen=-s*58)
        bottom_skin(f,z0,z1)
        def panel_frame(z,y,d=0):
            back=trailing(y) if index==0 else z0
            head=cab_edge(y) if index==2 else z1
            return f(mix(back,head,(z-z0)/(z1-z0)),y,d)
        opening(panel_frame,(z0+z1)/2,(SILL+HEADER)/2,z1-z0,HEADER-SILL,
                .083 if index!=2 else .073,'Window' if index==2 else 'Frost',
                .041 if index==2 else .053,16,9)
        if car.far and index>0:
            for b in ([z0,z1] if index==2 else [z0]):
                pipe('Seal',panel_frame,[(b,y) for y in sections(LOW,HEADER)],.006,4,.006)
        if not car.far:
            for b in (z0,z1):
                # Door jambs and trim. A rolled edge extends inward at each joint.
                if index==0 and b==z0:
                    continue
                lo=LOW
                ys=sections(lo,HEADER)
                jamb=lambda x,y,d:panel_frame(b+d,y,x)
                grid('Paint',jamb,[-.068,0],ys,flip=b==z0)
                if b==z0 or index==2:
                    pipe('Gasket',panel_frame,[(b,y) for y in ys],.0051,7,.0022)
            pipe('Gasket',panel_frame,[(z0,2.038),(z1,2.038)],.005,6,0)
            if index:
                pipe('Seal',panel_frame,[(z0+.039,1.245),(z1-.04,1.245)],.009,6,.006)
        if index==0 and car.far:
            slab('Seal',f,-1.534,1.169,.004,1.595,.024,.013)
        if index==1:
            # u points toward the reader's right, on both sides.
            label(offset(f,.025,sx=-s),0,.751,.003,.686,.274)
        if index>0:
            z=1.118 if index==2 else .796
            y=1.053
            slab('Garnet',f,z,y,.002,.207,.073,.009,.036,.002)
            slab('Gasket',f,z,y,.011,.161,.05,.02,.021,.004)
            slab('Alloy',f,z,y+.011,.032,.186,.033,.041,.016,.011)
            if not car.far:
                slab('Chrome',f,z,y+.019,.051,.153,.009,.005,.004)
                disc('Graphite',f,z-.065,y+.011,.054,.009,.004,14)
        elif not car.far:
            # Covered sliding-door runner, service access flap, sill reflector.
            slab('Seal',f,-1.534,1.169,.004,1.595,.032,.014,.012,.004)
            slab('Paint',f,-1.534,1.181,.013,1.592,.017,.017,.008,.006)
            if s<0:
                bezel('Seal',f,-2.148,.771,.003,.245,.197,.036,.004)
                slab('Paint',f,-2.148,.771,.002,.235,.187,.031,.031,.006)
            slab('Reflector',f,-2.245,.483,.007,.155,.034,.013,.012,.004)
        if index!=2 and not car.far:
            z=mix(z0,z1,.61 if index else .5)
            slab('Seal',f,z,1.86,.008,.027,.22,.013,.006)
            slab('Graphite',f,z+.039,1.765,.021,.081,.022,.019,.009,.005)
    part('Coachwork')
    # End closure strips and the B pillar are fixed when doors open.
    for head in (False,True):
        fz=PIVOT if head else -2.414
        t=lambda u,y,d:f(mix(cab_edge(y) if head else fz,leading(y) if head else trailing(y),u),y,d)
        livery(t,seq(0,1,steps(3)),sections(LOW,HEADER if head else SILL))
        if head or not car.far:
            grid('Liner',t,[0,1],sections(LOW,HEADER if head else SILL),-.031,flip=True)
            grid('Liner',fillet(s,head),seq(0,pi/2,steps(8,3)),sections(LOW,2.4),-.026,flip=True)
    if not car.far:
        grid('Liner',lambda t,y,d:rear(s*mix(TAIL-.01,rw(y)+.024,t),y,d),seq(0,1,4),
             sections(.48,HEADER),-.037,flip=True)
        for t,h in ((B1,.55),(-1.34,.551)):
            slab('Seal',f,t,h,-.055,.057,.032,.057,.009)
        # A flat entry step between the wheel arch and the door post.
        box('Seal',(s*.796,.406,1.115),(.221,.14,.296),.026)
        slab('Satin',top,s*.803,1.114,.483,.19,.269,.017,.022,.007)
        for i in range(5):
            slab('Graphite',top,s*(.739+.032*i),1.112,.497,.01,.252,.008,.004)
    # Lowered step under the sliding door and a rubber sill.
    slab('Seal',f,.079,.25,-.006,1.89,.083,.111,.018,.012)
    slab('Alloy',f,.079,.258,.054,1.85,.036,.018,.012,.007)
    if not car.far:
        for i in range(7):
            slab('Graphite',top,s*(.846+i*.018),.085,.292,.01,1.777,.008,.003)
        for z in (B0,B1):
            slab('Paint',f,z,1.333,-.091,.067,1.408,.067,.016,.012,nv=8)
            slab('Gasket',f,z,1.141,-.041,.068,1.766,.027,.019,.009,nv=5)
        for z in (-.794,.931):
            slab('Prism',f,z,.411,.007,.085,.023,.012,.008,.003)
        # Low horizontal press line on each of the long rear sections.
        for z0,z1 in ((-2.373,-1.887),(-1.093,B0-.014),(B0+.014,B1-.014)):
            slab('Paint',f,(z0+z1)/2,.442,.002,z1-z0,.058,.016,.027,.007)

def tailgate():
    part('Liftgate',(0,2.03,-2.598),degreesOpen=86)
    # Door back-face normals point toward -Z. Lettering is reversed in local X
    # so it reads naturally looking toward the front of the vehicle.
    livery(rear,seq(-TAIL,TAIL,steps(26,6)),sections(.51,SILL))
    opening(rear,0,(HEADER+SILL)/2,2*TAIL,HEADER-SILL,.106,'Frost',.066,22,10)
    label(offset(rear,sx=-1),0,1.54,.008,.486,.185)
    if car.far:
        for s,k in SIDES:
            pipe('Gasket',rear,[(s*TAIL,.51),(s*TAIL,1.18),(s*TAIL,2.015)],.007,4,.005)
        pipe('Gasket',rear,[(.093,1.284),(.142,1.338),(.589,1.398)],.014,4,.036)
        return
    for s,k in SIDES:
        pipe('Gasket',rear,[(s*TAIL,y) for y in sections(.51,HEADER)],.0053,7,.004)
        grid('Paint',lambda a,y,d:rear(s*(TAIL+d),y,a),[-.08,0],sections(.51,HEADER))
    for y in (.51,2.035):
        pipe('Gasket',rear,[(x,y) for x in seq(-TAIL,TAIL,20)],.006,7,.004)
        grid('Paint',lambda x,a,d:rear(x,y+d,a),seq(-TAIL,TAIL,20),[-.08,0])
    # Glass wiper, washer nozzle and high level camera.
    disc('Gasket',rear,.092,1.285,.022,.028,.049,24,.004)
    pipe('Seal',rear,[(.093,1.284),(.142,1.338),(.311,1.39)],.014,8,.045)
    pipe('Gasket',rear,[(x,1.356+.082*x) for x in seq(.074,.604,12)],.011,8,.027)
    slab('Paint',rear,0,1.98,.021,.32,.055,.054,.022,.012)
    slab('Gasket',rear,0,1.967,.051,.082,.041,.031,.009,.006)
    disc('Screen',rear,0,1.966,.069,.014,.011,24,.003)
    for s in (-1,1):
        slab('Paint',rear,s*.49,2.021,.023,.12,.044,.044,.013,.009)
    # Lift handle, inset for licence plate and downward-facing plate lamps.
    slab('Gasket',rear,0,.923,.01,.38,.071,.032,.029,.008,nu=5)
    slab('Chrome',rear,0,.944,.036,.446,.041,.068,.015,.012,nu=5)
    for x in (-.132,.132):
        slab('Prism',rear,x,.925,.049,.068,.013,.026,.004)
    bezel('Satin',rear,0,.708,.003,.531,.291,.039,.006)

def shell():
    returns()
    windshield()
    for s,k in SIDES:
        car_side(s,k)
    tailgate()
