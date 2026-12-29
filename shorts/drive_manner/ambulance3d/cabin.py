"""Right-hand-drive cab, occupant coordinates, door cards and a closed ambulance bay."""
from math import (cos, pi, sin)
from body import (AXLES, PIVOT, RADIUS, SIDES, TRACK, flank, rear)
from geometry import (axes, box, car, disc, front, part, pipe, rr, seq, side, slab, top, tube)

SX=.454
SEAT_Y=.981
SEAT_Z=1.338
DASHZ=1.824
FLOOR=.547
STEER=(-SX,1.335,DASHZ)
ANGLE=.442
WHEEL=.187

def seats_data(wheels):
    return dict(size_m=[1.9,2.5,5.6],body_width_excludes_mirrors=True,floor_y=FLOOR,
        driver_hip=[-SX,SEAT_Y,SEAT_Z],passenger_hip=[SX,SEAT_Y,SEAT_Z],
        seats=[dict(row=1,node='Seat_'+k,position='driver' if s<0 else 'passenger',
                    hip=[s*SX,SEAT_Y,SEAT_Z],cushion_top=[s*SX,.89,1.398]) for s,k in SIDES],
        steering_center=list(STEER),steering_axis=[0,-sin(ANGLE),cos(ANGLE)],
        steering_node='SteeringWheel',steering_radius=WHEEL,
        driver_door=dict(node='Door_R',axis=[0,1,0],pivot=[-.922,.31,PIVOT],open_degrees=58),
        wheels=dict(radius=RADIUS,spin_nodes=wheels,axles=list(AXLES),track=2*TRACK,
                    centers={('F' if a>0 else 'R')+k:[s*TRACK,RADIUS,a] for s,k in SIDES for a in AXLES}))

def seat(s,k):
    x=s*SX
    part('Seat_'+k,(x,SEAT_Y,SEAT_Z))
    # Sculpted pad over the engine cover.
    box('Seal',(x,.746,1.419),(.512,.155,.487),.045)
    box('Leather',(x,.811,1.429),(.525,.121,.526),.046,4)
    box('Fabric',(x,.865,1.429),(.367,.05,.461),.021)
    back=axes((x,1.193,1.176),v=(0,1,-.155),d=(0,.155,1))
    slab('Leather',back,0,0,0,.512,.649,.138,.078,.054,5)
    slab('Fabric',back,0,.001,.065,.367,.492,.044,.053,.021)
    for i in range(4):
        t=-.163+i*.107
        pipe('Leather',back,[(-.16,t),(-.1,t-.01),(.1,t-.01),(.16,t)],.0027,5,.087)
    for a in (-1,1):
        slab('Leather',back,a*.205,-.017,.049,.091,.513,.119,.042,.039)
        pipe('Stitch',back,[(a*.183,v) for v in (-.218,-.125,.132,.192)],.0021,5,.105)
        slab('Leather',top,x+a*.215,1.417,.875,.079,.45,.079,.036,.029)
        tube('Chrome',[(x+a*.072,1.478,1.123),(x+a*.072,1.613,1.123)],.01,9)
    slab('Leather',back,0,.479,.014,.297,.247,.165,.064,.051,6)
    slab('Fabric',back,0,.479,.086,.243,.203,.041,.058,.019,5)
    pipe('Stitch',back,rr(0,.479,.267,.216,.057,5),.0021,5,.09,True)
    # Parked seat belt, D ring and catch.
    xf=s*.791
    tube('Seal',[(xf,.764,1.064),(xf,1.706,1.025)],.022,6)
    box('Gasket',(xf,1.655,1.045),(.064,.113,.048),.018)
    box('Alloy',(xf,1.645,1.075),(.048,.013,.019),.004)
    box('Gasket',(s*.168,.921,1.354),(.049,.097,.074),.013)
    box('Stripe',(s*.168,.97,1.354),(.035,.017,.049),.006)

def cockpit():
    part('Cockpit')
    box('Dashboard',(0,.47,1.52),(1.73,.152,1.625),.043)
    box('Seal',(0,.607,1.457),(1.673,.172,.751),.041)
    box('Dashboard',(0,.967,2.213),(1.672,.531,.47),.078)
    box('Leather',(0,1.18,2.213),(1.71,.201,.472),.078)
    box('Seal',(-SX,1.282,2.091),(.542,.181,.311),.079)
    dash=axes((0,1.122,1.959),u=(-1,0,0),d=(0,0,-1))
    slab('Graphite',dash,-.449,-.027,.008,.529,.216,.03,.042,.014)
    slab('Dashboard',dash,-.449,-.026,.025,.508,.182,.02,.035,.006)
    slab('Seal',dash,-.449,.002,.039,.159,.028,.019,.012,.006)
    for a in (-.748,.748):
        slab('Gasket',dash,a,.052,.023,.112,.102,.041,.021,.009)
        for j in range(4):
            slab('Satin',dash,a,.024+.018*j,.047,.095,.006,.008)
    # Navigation display, dispatch radio, rotary controls, handset and gooseneck mic.
    slab('Obsidian',dash,0,-.008,.03,.312,.365,.083,.03,.014)
    slab('Screen',dash,0,.061,.076,.238,.136,.01,.008,.004)
    for i in range(5):
        disc('Satin',dash,(i-2)*.053,-.126,.088,.02,.037,16,.004)
        disc('Gasket',dash,(i-2)*.053,-.126,.107,.015,.009,16)
    for x in (-.096,-.047,.002,.051,.1):
        box('Gauge',(-x,1.076,1.883),(.019,.009,.012))
    slab('Graphite',dash,-.066,.226,.013,.254,.084,.154,.017,.011)
    slab('Screen',dash,-.08,.228,.095,.148,.047,.011,.007)
    disc('Seal',dash,.027,.229,.101,.022,.034,16,.006)
    pipe('Seal',dash,[(-.187,.177),(-.232,.237),(-.231,.308),(-.205,.359)],.008,8,.063)
    slab('Gasket',dash,-.2,.364,.065,.045,.075,.038,.018,.012)
    for j in range(5):
        slab('Satin',dash,-.2,.349+.008*j,.086,.029,.002,.005)
    # Two dials, with physical tick marks only.
    for x in (SX-.092,SX+.092):
        disc('Alloy',dash,x,.152,.042,.079,.049,36,.007)
        disc('Intake',dash,x,.152,.068,.072,.01,36)
        for a in seq(-.24*pi,1.24*pi,18):
            pipe('Gauge',dash,[(x+r*cos(a),.152+r*sin(a)) for r in (.057,.065)],.0018,4,.075)
        pipe('Reflector',dash,[(x,.152),(x-.043,.184)],.0027,5,.078)
    for x in (-.347,-.499):
        box('Gasket',(x,.652,2.076),(.084,.115,.041),.016)
    part('SteeringWheel',STEER)
    wheel=axes(STEER,v=(0,cos(ANGLE),sin(ANGLE)),d=(0,-sin(ANGLE),cos(ANGLE)))
    tube('Leather',[wheel(WHEEL*cos(t),WHEEL*sin(t),0) for t in seq(0,2*pi,56)],.019,10,True)
    disc('Seal',wheel,0,0,.103,.048,.217,24)
    slab('Gasket',wheel,0,0,-.004,.148,.132,.087,.044,.024)
    slab('Leather',wheel,0,0,-.046,.135,.112,.018,.039,.007)
    for a in (-1,1):
        pipe('Gasket',wheel,[(0,0),(.124*a,.007),(.18*a,.032)],.023,8)
        pipe('Alloy',wheel,[(.067*a,-.013),(.16*a,.003)],.006,6,-.015)
    pipe('Graphite',wheel,[(0,-.038),(0,-.178)],.023,9)
    # Centre mirror and short sun visors.
    part('Cabin')
    tube('Gasket',[(0,1.966,2.003),(0,1.884,1.928)],.018,9)
    box('Seal',(0,1.859,1.904),(.279,.089,.046),.022)
    box('Mirror',(0,1.859,1.879),(.252,.072,.012),.005)
    box('Liner',(0,2.077,1.384),(1.62,.089,.858),.037)
    for s,k in SIDES:
        box('Liner',(s*.465,1.999,1.844),(.476,.055,.179),.02)
        for z in (1.345,2.027):
            box('Liner',(s*.795,1.974,z-.211),(.064,.069,.204),.021)
        part('Door_'+k)
        f=flank(s)
        slab('Dashboard',f,1.571,.951,-.055,1.143,.39,.074,.038,.031,nv=6)
        slab('Leather',f,1.571,1.083,-.085,1.136,.144,.069,.027,.02)
        slab('Seal',f,1.584,.99,-.123,.566,.091,.102,.039,.032)
        slab('Alloy',f,1.835,1.103,-.119,.135,.025,.015,.011,.005)
        part('Cabin')

def bay():
    # Compartment envelope and a partition. The scene calls for no patient.
    part('Cabin')
    box('Graphite',(0,.416,-.86),(1.782,.212,3.516),.021)
    box('Liner',(0,.538,-.806),(1.763,.035,3.406),.012)
    box('Medic',(0,2.172,-.832),(1.678,.092,3.506),.042)
    box('Medic',(0,1.312,.949),(1.691,1.539,.071),.024)
    slab('Seal',front,0,1.635,.987,.718,.454,.031,.061,.013)
    slab('Tint',front,0,1.635,1.006,.681,.417,.019,.045,.009)
    for s,k in SIDES:
        box('Medic',(s*.781,.715,-1.769),(.188,.37,1.695),.051)
        box('Medic',(s*.762,1.262,-2.5),(.099,1.528,.082),.027)
        part('Slide_'+k)
        slab('Medic',flank(s),.117,.875,-.056,1.612,.62,.036,.021,.012,nv=5)
        part('Coachwork')
        slab('Medic',flank(s),-1.602,1.001,-.061,1.728,.395,.054,.017,.012,nv=3)
        for z in (-.823,.834):
            pipe('Alloy',side(s),[(z,.985),(z+.043,1.04),(z+.043,1.645),(z,1.702)],.016,9,.73)
    part('Liftgate')
    slab('Medic',rear,0,.869,-.055,1.419,.65,.055,.052,.021,nu=8)
    part('Cabin')
    for x in (-.45,.45):
        box('Prism',(x,2.103,-.801),(.086,.037,2.53),.017)

def fittings():
    """A few elements visible through the open rear and side doors."""
    part('Cabin')
    # Cabinets sit on the right wheel box. The sliding doorway remains unobstructed.
    shelf=axes((-.531,1.039,-1.692),u=(0,0,-1),d=(1,0,0))
    slab('Medic',shelf,0,-.128,-.155,1.455,.678,.316,.044,.022)
    slab('Satin',shelf,0,.19,-.158,1.474,.031,.344,.013,.007)
    slab('Medic',shelf,0,.209,-.158,1.474,.026,.344,.012,.006)
    for z in (-.456,0,.456):
        slab('Seal',shelf,z,0,.009,.441,.312,.021,.021,.006)
        for dy in (-.075,.075):
            slab('Medic',shelf,z,dy,.021,.428,.142,.029,.016,.009)
            slab('Graphite',shelf,z,dy+.018,.038,.177,.048,.027,.014,.006)
            slab('Alloy',shelf,z,dy+.021,.053,.157,.018,.023,.008,.005)
        slab('Medic',shelf,z,-.302,.008,.429,.246,.031,.024,.006)
        slab('Alloy',shelf,z,-.226,.029,.167,.021,.027,.008,.005)
    # Inboard-facing folding bench with a tubular grab rail on the opposite side.
    bench=axes((.714,.932,-1.697),u=(0,0,1),d=(-1,0,0))
    slab('Satin',bench,0,-.099,.073,1.366,.073,.41,.026,.014)
    for z in (-.326,.326):
        slab('Fabric',bench,z,-.021,.09,.634,.108,.401,.045,.034)
        slab('Leather',bench,z,.232,-.031,.634,.385,.129,.05,.036)
        slab('Fabric',bench,z,.223,.028,.571,.316,.046,.041,.016)
        slab('Gasket',bench,z-.263,.041,.108,.054,.069,.052,.012,.008)
        slab('Stripe',bench,z-.263,.079,.108,.042,.013,.038,.005)
    pipe('Alloy',bench,[(-.713,-.11),(-.713,.25),(-.682,.274),(-.614,.277)],.014,8,.211)
    for s,k in SIDES:
        x=s*.411
        tube('Alloy',[(x,2.144,-2.197),(x,2.033,-2.161),(x,2.01,-2.124),
                      (x,2.01,.661),(x,2.033,.693),(x,2.144,.727)],.016,10)
        for z in (-2.197,-.748,.727):
            box('Seal',(x,2.099,z),(.052,.084,.048),.008)
        box('Liner',(s*.792,2.101,-.784),(.076,.177,3.374),.023)
    slab('Seal',top,0,-2.558,.552,1.445,.153,.034,.023,.011)
    slab('Alloy',top,0,-2.557,.578,1.41,.129,.023,.017,.008)
    for z in (-2.591,-2.558,-2.525):
        slab('Graphite',top,0,z,.592,1.35,.012,.009,.005)
    # Grab and trim for the top-hinged hatch.
    part('Liftgate')
    slab('Seal',rear,.361,.69,-.092,.278,.115,.041,.027,.009)
    pipe('Graphite',rear,[(.251,.676),(.478,.676)],.018,10,-.12)

def distant_cab():
    part('Cabin')
    box('Dashboard',(0,1.049,2.188),(1.597,.421,.508),.046)
    box('Liner',(0,1.33,.949),(1.645,1.432,.074),.013)
    box('Tint',(0,1.56,.996),(.706,.428,.028),.024)
    box('Liner',(0,2.079,1.374),(1.594,.089,.876),.037)
    for s,k in SIDES:
        part('Seat_'+k,(s*SX,SEAT_Y,SEAT_Z))
        box('Leather',(s*SX,1.196,1.161),(.48,.62,.148),.046)
        box('Fabric',(s*SX,1.669,1.121),(.289,.236,.156),.041)
        box('Fabric',(s*SX,.811,1.432),(.512,.156,.511),.04)
    part('SteeringWheel',STEER)
    f=axes(STEER,v=(0,cos(ANGLE),sin(ANGLE)),d=(0,-sin(ANGLE),cos(ANGLE)))
    tube('Leather',[f(WHEEL*cos(t),WHEEL*sin(t),0) for t in seq(0,2*pi,16)],.022,5,True)
    slab('Gasket',f,0,0,0,.352,.051,.055,.019)

def cabin():
    if car.far:
        distant_cab()
        return
    cockpit()
    for s,k in SIDES:
        seat(s,k)
    bay()
    fittings()
