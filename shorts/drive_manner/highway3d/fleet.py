"""Original traffic bodies and common running gear. +Z ahead, driver's side -X."""
from common import *

# Half length, half width, height, tyre radius, axles aft/fore, side glass Z endpoints
# at sill and cant rail. The wagon is a long roof, the compact a short overhang hatch.
bodies={
    'sedan': (2.371,.906,1.471,.334,-1.392,1.431,-1.749,1.074,-.986,.304,'a7b0bb'),
    'compact': (1.947,.846,1.529,.302,-1.217,1.242,-1.681,1.069,-1.304,.37,'b72631'),
    'wagon': (2.306,.901,1.567,.334,-1.366,1.412,-2.091,1.099,-1.721,.352,'17385e'),
    'patrol': (2.426,.916,1.493,.343,-1.425,1.491,-1.798,1.101,-1.034,.325,'f7f8f5')
}


def materials(color,low):
    mat('Paint',color,.249,.45,coat=.88,cr=.13,both=True)
    mat('Lacquer','111317',.22,.49,coat=.87,both=True)
    mat('Gasket','17191c',.56,both=True)
    mat('Tyre','1b1a1a',.72)
    mat('Tread grooves','0b0c0d',.73)
    mat('Alloy','b9bec1',.26,.85,both=True)
    mat('Chrome','e5e9ee',.143,.95,both=True)
    mat('Barrel','505154',.39,.78,both=True)
    mat('Intake','090a0d',.42,both=True)
    mat('Projector','d5e6f4',.18,.67,coat=.85)
    mat('Day running','e6faff',.22,.3,em='daeaff',glow=.75,both=True)
    mat('Indicator','f38a1e',.28,.43,coat=.65)
    mat('Stop','aa0613',.25,.33,em='930015',glow=.59,coat=.88,both=True)
    mat('Brake strip','ff1b16',.24,.16,em='ff0702',glow=1.35,both=True)
    mat('Plate','f4f3e7',.43,.13)
    mat('Window','263645' if low else '537483',.123,.27,coat=.54,alpha=1 if low else .34,both=True)
    mat('Tint','16212a' if low else '243944',.155,.22,coat=.47,alpha=1 if low else .65,both=True)
    mat('Leather','303134',.65,both=True)
    mat('Gauge','647f8b',.34,.45)


def wheel(x,z,R,W,style,low,truck=False):
    # Model along the outer axle normal, with centre of rotation on the axle.
    s=1 if x>0 else -1
    tag='Wheel_'+('L' if s>0 else 'R')+'_'+str(round(abs(z)*1000))+('Front' if z>0 else 'Rear')
    n=16 if low else 48
    with node(tag,(x,R,z),rz(-pi*.5*s)):
        if low:
            lathe('Tyre',0,0,0,[(.01,-W),(.92*R,-W),(R,-.76*W),(R,.76*W),(.92*R,W),(.62*R,W)],n)
            cyl('Alloy',0,W*.937,0,R*.66,W*.12,n)
            cyl('Barrel',0,W,0,R*.48,.004,n)
            cyl('Alloy',0,W+.003,0,R*.24,.008,9)
            return
        rim=.59 if truck else .666
        sections=[(.48,-.88),(.8,-1),(.94,-.975),(.983,-.89),(1,-.70)]
        for i in (-.46,-.15,.15,.46):
            sections+=[(1,i-.049),(.982,i-.035),(.982,i+.035),(1,i+.049)]
        sections+=[(1,.71),(.991,.84),(.966,.943),(.924,.993),(.848,1.015),
                   (rim+.042,.981),(rim,.94),(rim-.073,.91)]
        lathe('Tyre',0,0,0,[(a*R,b*W) for a,b in sections],n)
        for a in (.87,rim+.051):
            torus('Tyre',0,(1.006 if a>.85 else .981)*W,0,a*R,.00193,40,4)
        lathe('Barrel',0,0,0,[(0,-W),(.59*R,-W),(R*rim,.91*W),(R*(rim-.038),.94*W),
                                (R*(rim-.058),.86*W),(R*(rim-.061),.3*W),(0,.3*W)],32)
        torus('Alloy',0,W*.944,0,R*(rim-.012),.0089,n,6)
        cyl('Alloy',0,W*.45,0,.405*R,.023,32)
        spokes=[7,8,5][style%3]
        for i in range(spokes):
            with pose(r=ry(i*tau/spokes)):
                if truck:
                    cyl('Alloy',0,W*.69,.35*R,.112*R,W*.36,8)
                else:
                    for k in ([1,-1] if style!=1 else [1]):
                        a=V([k*.011,W*.88,R*.101])
                        b=V([k*.042,W*.932,R*.618])
                        beam('Barrel',a-Y*.016,b-Y*.015,.037,.029)
                        beam('Alloy',a,b,.022 if style!=1 else .035,.022)
        cyl('Alloy',0,W*.856,0,R*(.34 if truck else .226),W*.21,24)
        cyl('Barrel',0,W*.971,0,R*.108,.011,24)
        for i in range(8 if truck else 5):
            a=tau*i/(8 if truck else 5)
            cyl('Chrome',sin(a)*R*.158,W*.983,cos(a)*R*.158,.009,.015,6)


def plate(y,z,low=False):
    box('Gasket',0,y,z,.37,.186,.04,.012 if not low else 0)
    box('Plate',0,y,z+.022,.334,.167,.009,.004 if not low else 0)
    if not low:
        for x in (-.111,.111):
            tube('Alloy',[(x,y+.055,z+.026),(x,y+.055,z+.029)],.007,8)


def cockpit(w,top,a,b,low):
    if low:return
    # Opaque inner liners sit behind the glazing. Steering and instruments on the right.
    box('Leather',0,.41,-.091,2*w-.22,.37,2.73,.095)
    for s in (-1,1):
        box('Gasket',s*(w-.145),.641,-.141,.102,.55,2.14,.039)
        for j,z in enumerate([.01,max(-.981,a+.371)]):
            x=s*w*.477
            with pose((x,.736,z-.17),rx(-.197)):
                box('Leather',0,0,0,.495,.65,.17,.073)
                box('Gasket',0,.376,0,.128,.157,.061)
                box('Leather',0,.411,0,.285,.225,.157,.065)
                for k in (-1,1):
                    box('Leather',k*.199,.006,.064,.101,.535,.144,.047)
            box('Leather',x,.492,z+.11,.484,.177,.492,.075)
    box('Leather',0,.769,b-.114,w*1.77,.242,.448,.072)
    box('Gasket',0,.681,b-.248,.404,.36,.211,.041)
    box('Gauge',0,.806,b-.369,.249,.135,.04,.011)
    box('Leather',0,.572,.189,.238,.36,.838,.067)
    x=-w*.447
    box('Gasket',x,.893,b-.241,.49,.14,.249,.06)
    box('Intake',x,.885,b-.37,.394,.113,.016,.007)
    for k in (-.114,.114):
        pipe_arc('Alloy',x+k,.886,b-.381,.043,-.56,3.72,.003)
        beam('Stop',(x+k,.886,b-.382),(x+k-.029,.904,b-.382),.004)
    with pose((x,.814,b-.517),rx(1.276)):
        torus('Gasket',0,0,0,.167,.017,40,9)
        cyl('Leather',0,0,0,.072,.095,24,b=.019)
        for a1 in (0,pi,pi*.5):
            with pose(r=ry(a1)):
                beam('Gasket',(.043,0,0),(.165,0,0),.044,.04,.012)
    box('Gasket',0,top-.136,b-.577,.24,.075,.048,.02)
    box('Barrel',0,top-.135,b-.602,.218,.058,.008)
    box('Leather',0,.838,a-.012,w*1.61,.119,.41,.036)


def car(name,low=False):
    L,W,H,R,rear,front,a,b,A,B,color=bodies[name]
    police=name=='patrol'
    style={'compact':1,'wagon':2}.get(name,0)
    dark='Lacquer' if police else 'Paint'
    materials(color,low)
    def run(a,b,l,h):return np.linspace(a,b,l if low else h)
    def strip(m,p,rev=False):
        surface(m,p,rev=rev)
    def belt(z):
        t=max(0,(z-b)/(L-b))
        return .929+(.052 if style else 0)-.026*z-.167*t**1.68
    def width(z):
        return W-.029*(z/L)**2-.106*(abs(z)/L)**10
    def offset(z,t):
        return (.114 if z>0 else -.094)*(abs(z)/L)**5*(1-t*t)
    def section(z,u): # transverse coordinates along bonnet and boot
        return V([u*(width(z)-.079),belt(z)+.057*(1-u**2),z+offset(z,u)])
    def wall(z,y,d=0):
        t=(y-.166)/(belt(z)-.166)
        inset=np.interp(t,[0,.067,.25,.58,.826,.90,.956,1],[.051,.025,.018,.003,0,.016,.032,.079])
        return V([width(z)-inset+d,y,z])
    def under(z):
        k=min(abs(z-rear),abs(z-front))
        radius=R+.057
        return R+sqrt(max(0,radius**2-k**2)) if k<=radius else .166
    # The outer door skin follows the top of the wheel cut-outs. Split at the two-tone line.
    points=list(run(-L,L,19,49))+[a,b]
    for axle in (rear,front):
        for sign in (-1,1):
            points.append(axle+sign*(R+.062))
        points.extend(axle+np.sin(run(-pi/2,pi/2,11,23))*(R+.057-.000001))
    zz=sorted(set(points))
    box('Intake',0,.232,0,2*W-.572,.142,2*L-.169,.0 if low else .064)
    with node('Coachwork'):
        for s in (-1,1):
            mirror=V([s,1,1])
            for m,levels in [(dark,[0,.105,.50,1]),('Paint',[1,1.28,1.675,1.79,1.92,2])]:
                def row(z,t):
                    y0=under(z)
                    line=max(y0+.001,min(.503,belt(z)-.012))
                    y=mix(y0,line,t) if t<=1 else mix(line,belt(z),t-1)
                    return wall(z,y)*mirror
                strip(m,[[row(z,t) for z in zz] for t in levels],s>0)
            for axle in [rear,front]:
                angs=run(-.34,pi+.34,13,33)
                p=[wall(axle+(R+.057)*cos(t),R+(R+.057)*sin(t),.001)*mirror for t in angs]
                strip('Intake',[p,[v-V([s*.3,0,0]) for v in p]])
                tube('Gasket' if style==2 else dark,p,.014 if style==2 else .009,4 if low else 7)
                if not low:
                    tube('Paint',[v+Y*.023-X*s*.004 for v in p[3:-3]],.0065,5)
                with pose((s*(W-.31),R,axle),rz(-pi*.5*s)):
                    cyl('Intake',0,0,0,R+.056,.043,20)
            beam('Gasket',(s*(W-.046),.167,rear+R+.046),(s*(W-.046),.167,front-R-.047),.068,.057,.0 if low else .013)
            if not low:
                for za,zb in [(b-.109,front-R-.117),(-.154,-.146), (a+.447,rear+R+.129)]:
                    zt=np.linspace(0,1,24)
                    path=[]
                    for u in zt:
                        z=mix(zb,za,u**2)
                        y=mix(.19,belt(z),u)
                        if y>under(z)-.009:path.append(wall(z,y,.002)*mirror)
                    tube('Gasket',path,.0043,5)
                for x in [.042,-.924 if style!=1 else -.806]:
                    y=belt(x)-.147
                    v=wall(x,y,.0)*mirror
                    ell('Gasket',*v,.009,.024,.085,14,6)
                    box('Chrome' if not police else 'Paint',*(v+X*s*.015+Y*.008),.032,.029,.191,.013)
                tube('Chrome' if style==2 else dark,[wall(z,.211,.004)*mirror for z in np.linspace(rear+R+.063,front-R-.063,12)],.009,7)
            base=[z for z in zz if a<=z<=b]
            tube('Chrome' if not police else 'Gasket',[section(z,s) for z in base],.014,5 if low else 9)
        for start,end in [(-L,a),(b,L)]:
            strip('Paint',[[section(z,u) for u in run(-1,1,9,25)] for z in zz if start<=z<=end],True)
        for s in (-1,1):
            z=s*L
            for m,levels in [(dark,[0,.079,.22,.44]),('Paint',[.44,.64,.86,.957,1])]:
                def endPt(u,t):
                    q=wall(z,mix(.166,belt(z),t))
                    p=section(z,u)
                    return [q[0]*u,q[1]+.057*t**4*(1-u*u),p[2]]
                strip(m,[[endPt(u,t) for u in run(-1,1,11,27)] for t in levels],s<0)
    with node('Greenhouse'):
        # A common boundary for side glass, front/rear glass, curved roof and painted pillars.
        def edge(z0,z1,t):
            z=mix(z0,z1,t)
            return V([width(z)-.079-.176*t**1.59,mix(belt(z),H-.063,t),z])
        def cross(z0,z1,t,u,sign):
            x,y,z=edge(z0,z1,t)
            curve=(1-u**2)
            return V([x*u,y+curve*mix(.057,.063,t),z+curve*mix(offset(z0,0),.086*sign,t)])
        for z0,z1,sign in [(a,A,-1),(b,B,1)]:
            for matname,lo,hi in [('Gasket',0,.051),('Window' if sign==1 else 'Tint',.051,.936),('Lacquer',.936,1)]:
                strip(matname,[[cross(z0,z1,t,u,sign) for u in run(-1,1,11,23)]
                            for t in run(lo,hi,3,7)],sign<0)
            if not low:
                for s in (-1,1):
                    tube('Gasket',[cross(z0,z1,t,.987*s,sign) for t in run(0,1,5,11)],.018,7)
                for u in ([-.9,.088] if sign==1 else [-.23]):
                    if sign==-1 and not style:continue
                    q=cross(z0,z1,.045,u+.13,sign)+Z*sign*.008
                    v=cross(z0,z1,.123,u+.6,sign)+Z*sign*.013
                    tube('Gasket',[q,v],.011,7)
                    tube('Gasket',[cross(z0,z1,.115,w,sign)+Z*sign*.017 for w in np.linspace(u+.09,u+.779,13)],.009,6)
        roof=V([[cross(mix(a,b,t),mix(A,B,t),1,u,2*t-1) for u in run(-1,1,12,27)] for t in run(0,1,5,14)])
        strip('Paint',roof,True)
        if not low:strip('Leather',roof-Y*.023)
        for s in (-1,1):
            def side(z0,z1,t):return edge(z0,z1,t)*[s,1,1]
            for kind,c0,c1,d0,d1 in [('Paint',a,A,a+.298,A+.208),('Tint',a+.298,A+.208,-.214,-.237),
                                     ('Lacquer',-.214,-.237,-.096,-.112),('Window',-.096,-.112,b-.105,B-.064),
                                     ('Paint',b-.105,B-.064,b,B)]:
                strip(kind,[[side(mix(c0,d0,q),mix(c1,d1,q),t) for q in run(0,1,4,11)] for t in run(0,1,5,12)],s>0)
                if not low:
                    tube('Gasket',[side(c0,c1,t) for t in run(0,1,5,13)],.012,6)
            tube('Paint',[side(z,z,1) for z in run(A,B,6,18)],.025,7)
            if style and not low:
                tube('Lacquer',[side(mix(a,-.214,.46),mix(A,-.237,.4),t) for t in run(0,1,5,13)],.024,7)
            if style==2:
                tube('Alloy',[V([s*.489,H-.023+(.079 if abs(t-.5)<.47 else -.01),mix(A,B,t)]) for t in [0,.049,.11,.88,.95,1]],.022,7)
            beam('Gasket',(s*(W-.09),belt(b)+.052,b-.27),(s*(W+.057),belt(b)+.113,b-.363),.058,.045)
            with pose((s*(W+.074),belt(b)+.127,b-.38),ry(-s*.224)):
                ell('Paint',0,.0,0,.124,.068,.091,8 if low else 20,4 if low else 9)
                ell('Gasket',0,-.003,-.05,.116,.062,.058,10,5)
                if not low:
                    ell('Chrome',0,-.001,-.081,.102,.051,.031)
                    box('Day running',s*.039,-.016,.072,.126,.01,.013,.003)
        if not low:
            with pose((0,H+.028,A+.18),rx(-.37)):
                ell('Paint',0,0,0,.035,.053,.098)
    cockpit(W,H,a,b,low)
    for axle in [rear,front]:
        for s in [-1,1]:wheel(s*(W-.136),axle,R,.104,style,low)
    fascia(L,W,belt,section,style,low,dark)
    if police:patrol(H,W,b,wall)
    save(name+('_far' if low else ''),0 if low else 28,dict(size=[2*W,H,2*L+.208],radius=R,axles=[rear,front]))


def fascia(L,W,belt,section,style,low,dark):
    with node('Fascia'):
        for sign in (-1,1):
            rear=sign<0
            z=sign*L
            with pose((0,0,z),ry(pi if rear else 0)):
                def face(x,y,d=0):
                    return V([x,y,abs(section(z,x/(W-.182))[2])-L+d])
                # Staggered grille bars and shallow lens covers follow bumper curvature.
                if not rear:
                    for y,width,height in [(.529,.42,.173),(.309,.59,.137)]:
                        if style==1 and y>.5:width=.301
                        xy=[(-width*.95,y+height/2),(width*.95,y+height/2),(width,y-height*.33),(width*.93,y-height/2),
                            (-width*.93,y-height/2),(-width,y-height*.33),(-width*.95,y+height/2)]
                        tube('Chrome' if y>.4 else 'Lacquer',[face(x,v,.024) for x,v in xy],.012,5)
                        surface('Intake',[[face(x,v,.013) for x in np.linspace(-width*.96,width*.96,11)] for v in [y-height/2,y+height/2]])
                        if not low:
                            for j in range(5):
                                tube('Barrel' if j!=4 else 'Chrome',
                                    [face(x,y-height*.39+j*height*.193,.019) for x in np.linspace(-width*.948,width*.948,13)],
                                    .006 if j!=4 else .009,6)
                else:
                    tube('Chrome',[face(x,.683+.014*(x/W)**2,.024) for x in np.linspace(-.567,.567,16)],.013,6)
                    tube('Gasket',[face(x,.562,.008) for x in np.linspace(-.599,.599,16)],.004,5)
                for s in (-1,1):
                    start=(.385 if rear else (.312 if style==1 else .431))
                    def lamp(t,h,d=.027):
                        x=mix(start,W-.14,t)
                        y=(.766 if rear else .574)+h*(.152 if rear else .108)+(.064 if rear else .071)*t**2
                        if style==1:y+=.056*t
                        return face(x*s,y,d)
                    def light(m,bot,top,d):
                        surface(m,[[lamp(u,t,d) for u in np.linspace(0,1,6 if low else 15)] for t in [bot,top]],rev=s<0)
                    light('Stop' if rear else 'Intake',-.5,.56,.019)
                    if rear:
                        light('Brake strip',.22,.419,.023)
                        light('Day running',-.332,-.17,.024)
                        box('Stop',s*(W-.278),.31,.073,.18,.038,.043,.0 if low else .014)
                        if not low:
                            light('Brake strip',-.013,.084,.022)
                            for j in range(12):
                                beam('Stop',lamp(.06+j*.076,.45),lamp(.06+j*.076,-.39),.005,.006)
                    else:
                        light('Day running',.379,.529,.034)
                        light('Alloy',-.445,-.339,.03)
                        for u in (.19,.474,.748):
                            p=lamp(u,0,.032)
                            with pose(p,rx(pi/2)):
                                if not low:
                                    torus('Chrome',0,0,0,.034,.006,16,5)
                                ell('Projector',0,0,0,.03,.016,.029,7 if low else 14,4 if low else 6)
                        beam('Indicator',lamp(.935,-.27),lamp(.935,.37),.017,.031)
                        beam('Gasket',face(s*.614,.305,.004),face(s*(W-.201),.356,.004),.077,.059)
                    tube('Stop' if rear else 'Gasket',[lamp(1,-.47),lamp(.999,.468),V([s*(W-.102),lamp(.99,.59)[1],-.176])],.022,6)
                tube('Lacquer',[face(x,.191,.004) for x in np.linspace(-W+.199,W-.199,14)],.032,6)
                plate(.538 if rear else .398,.125,low)
