"""Commercial van tyres, vented six-lug rims and the four X-axis pivots."""
from math import (cos, pi, sin)
from body import (AXLES, RADIUS, SIDES, TRACK)
from geometry import (car, disc, loft, offset, part, pipe, rr, side, slab, spun, tube)

def wheel(s,k,axle):
    p=(s*TRACK,RADIUS,axle)
    front_wheel=axle>0
    name='Wheel_'+k+'_'+str(round(abs(axle)*1000))+('Front' if front_wheel else 'Rear')
    part(name,p,radius=RADIUS,front=front_wheel,side=k)
    f=offset(side(s),axle,RADIUS,TRACK)
    if car.far:
        spun('Tyre',f,0,0,[(.312,-.104),(.345,-.079),(.345,.079),(.312,.105),
                            (.215,.105)],32,True)
        spun('Alloy',f,0,0,[(.213,.105),(.206,.109),(.194,.099),(.147,.12),(.07,.116)],20,True)
        disc('Satin',f,0,0,.123,.075,.03,10)
        for i in range(12):
            a=(i+.5)*pi/6
            disc('Intake',f,.157*cos(a),.157*sin(a),.115,.023,.009,6)
        return name
    def hoop(m,profile,count=64,cap=False):
        spun(m,f,0,0,profile,count,cap)
    # Grooves cut into the rolling surface. Each tyre touches the ground at y=0.
    profile=[(.198,-.084),(.237,-.096),(.261,-.105),(.298,-.106),(.321,-.101),
             (.337,-.089),(.343,-.077),(.345,-.064)]
    for t in (-.048,-.016,.016,.048):
        profile.extend([(.345,t-.004),(.338,t-.0025),(.338,t+.0025),(.345,t+.004)])
    profile.extend([(.345,.067),(.342,.081),(.336,.09),(.329,.097),
                    (.314,.103),(.294,.107),(.268,.108),(.241,.104),(.224,.099),(.21,.098)])
    hoop('Tyre',profile,96)
    hoop('Sidewall',[(.31,.105),(.308,.107),(.304,.1075),(.302,.106)],72)
    hoop('Sidewall',[(.253,.106),(.252,.108),(.239,.106),(.236,.104)],72)
    hoop('Tread',[(.232,.103),(.229,.105),(.224,.102)],72)
    for i in range(60):
        a=2*pi*i/60
        for sign in (-1,1):
            curve=[]
            for j,(r,d) in enumerate(((.34284,.054),(.3419,.078),(.3348,.091),(.324,.0985),(.319,.1017))):
                ang=a+sign*(.008*j+.013)
                curve.append(f(r*cos(ang),r*sin(ang),sign*d))
            tube('Tread',curve,.0021,4)
        if i%2==0:
            z=.273*cos(a)
            y=.273*sin(a)
            pipe('Sidewall',f,[(z,y),(1.056*z,1.056*y)],.0015,4,.107)
    # Barrel, brake disc, concentric lip, dished cover and its twelve vent windows.
    hoop('Graphite',[(.197,-.091),(.215,-.09),(.216,.078),(.207,.085),(.197,.081)],48,True)
    disc('Rotor',f,0,0,.068,.174,.021,48,.004)
    hoop('Alloy',[(.207,.085),(.219,.099),(.219,.106),(.214,.11),(.208,.11),(.2,.092),
                  (.185,.084),(.174,.103),(.164,.112),(.145,.12),(.128,.123),(.111,.121),(.103,.107)],64,True)
    hoop('Chrome',[(.218,.106),(.216,.111),(.208,.111)],64)
    hoop('Satin',[(.201,.094),(.194,.091),(.185,.091),(.182,.093)],64)
    for i in range(12):
        a=(i+.5)*2*pi/12
        def hole(u,v,d):
            return f(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),d-.46*(u-.153))
        loops=[]
        for w,h,d in ((.052,.059,.113),(.047,.054,.119),(.035,.042,.12)):
            loops.append((rr(.151,0,w,h,.015,3),d))
        loft('Satin',hole,loops)
        slab('Intake',hole,.151,0,.117,.037,.044,.004,.017,0,3)
    hoop('Satin',[(.101,.108),(.099,.113),(.068,.115),(.065,.119)],48,True)
    disc('Alloy',f,0,0,.125,.064,.031,36,.005)
    disc('Satin',f,0,0,.142,.05,.009,32,.003)
    for i in range(6):
        a=i*pi/3
        z,y=.084*cos(a),.084*sin(a)
        disc('Graphite',f,z,y,.115,.015,.004,12)
        disc('Chrome',f,z,y,.124,.011,.018,6,.002)
    disc('Gasket',f,-.14,.136,.108,.005,.028,8)
    return name

def running_gear():
    return [wheel(s,k,z) for z in reversed(AXLES) for s,k in SIDES]
