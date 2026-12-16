"""Physical dashcams, mirror trim, and electronic parking brake. Vehicle-local coordinates."""
from geometry import *


def finishes():
    rng = np.random.default_rng(12)
    g = noise(rng,512,512,2)*6.4
    dy, dx = np.gradient(g)
    bump = pic('Mould grain',np.stack([128+dx*3,128+dy*3,g*0+252],2))
    mat('Soft touch','25272b',.56,.02,nor=bump,tile=.045,strength=.32)
    mat('Collar','414248',.39,.21,nor=bump,tile=.051,strength=.22)
    mat('Black alloy','14171d',.37,.55)
    mat('Milled','a7afb9',.24,.91)
    mat('Vulcanite','101114',.82)
    mat('Foam tape','1a1d24',.95)
    mat('Screen','0e1821',.155,.33,coat=.81)
    mat('Coated optic','112034',.079,.63,coat=1,cr=.05)
    mat('Diaphragm','06070b',.33)
    mat('Blue edge','236799',.165,.68)
    mat('Record LED','ea0710',.21,em='ff0201',glow=6.5,ao=0)
    mat('Hot spot','fff7ed',.21,em='ff4b28',glow=2.7,ao=0)
    mat('Smoked indicator','290c0d',.214,em='ff0402',glow=0,ao=0)
    mat('Printed','dae0df',.59,.05,ao=0)
    mat('Silver glass','d3e1e6',.027,1,ao=0)


def lettering_maps():
    # Draw bespoke stroke outlines for the brake symbol and the power state, without font files.
    d = np.zeros((512,512,4),np.uint8)
    ink = (241,244,246,255)
    def path(points,t=18):
        cv2.polylines(d,[np.int32(points)],False,ink,t,cv2.LINE_AA)
    cv2.circle(d,(256,256),155,ink,23,cv2.LINE_AA)
    for a in [-44,136]:
        cv2.ellipse(d,(256,256),(217,215),0,a,a+88,ink,22,cv2.LINE_AA)
    path([(218,342),(218,174),(269,174)],23)
    cv2.ellipse(d,(269,220),(49,46),0,-90,90,ink,23,cv2.LINE_AA)
    path([(269,266),(218,266)],23)
    mat('Parking P',diff=pic('P symbol',d,png=True),em='92999a',glow=.6,cut=.42,ao=0)
    for state in ['OFF','ON']:
        d = np.zeros((172,367,4),np.uint8)
        cv2.ellipse(d,(67 if state=='OFF' else 113,86),(42,59),0,0,360,ink,16,cv2.LINE_AA)
        if state=='OFF':
            for x in [155,269]:
                path([(x,145),(x,27),(x+76,27)],16)
                path([(x,82),(x+62,82)],16)
        else:
            path([(205,145),(205,27),(286,145),(286,27)],17)
        mat('Brake '+state,diff=pic('Display '+state,d,png=True),em='bcdbe9' if state=='OFF' else 'ff2c18',
            glow=1.67,cut=.38,ao=0)
    # Compact recording display. Draw 録画中 by hand on a 24-unit grid per glyph.
    d = np.zeros((166,488,4),np.uint8)
    def stroke(i,pts):
        path([(x*6+4+162*i,y*6+5) for x,y in pts],7)
    for pts in [[(1,8),(6,2),(10,6)],[(3,8),(9,8)],[(2,12),(10,12)],[(6,8),(6,21)],
                [(2,15),(3,19)],[(10,15),(9,18)],[(1,23),(10,21)],[(12,3),(21,3),(20,11)],
                [(12,7),(20,7)],[(10,11),(24,11)],[(17,11),(17,24),(14,24)],[(11,14),(13,16)],
                [(10,22),(16,18)],[(17,13),(19,18),(24,22)],[(23,14),(20,17)]]:
        stroke(0,pts)
    for pts in [[(2,3),(23,3)],[(12.5,3),(12.5,19)],[(7,8),(18,8),(18,19),(7,19),(7,8)],
                [(7,13.5),(18,13.5)],[(3,7),(3,23),(22,23),(22,7)]]:
        stroke(1,pts)
    stroke(2,[(3,18),(3,7),(22,7),(22,18)])
    stroke(2,[(3,16),(22,16)])
    stroke(2,[(12.5,1),(12.5,24)])
    mat('Recording',diff=pic('Status',d,png=True),em='ffcaa0',glow=1.06,cut=.36,ao=0)


def brake():
    # Right side of the shift gate. Positive y is up, -X is the driver's side.
    with node('ParkingBrake',(-.081,.724,.642)):
        box('Vulcanite',0,0,0,.072,.009,.129,.004)
        box('Milled',0,.004,0,.068,.006,.124,.003)
        box('Collar',0,.0068,0,.064,.006,.12,.003)
        box('Black alloy',0,.0091,.012,.056,.005,.082,.002)
        box('Vulcanite',0,.011,.009,.052,.004,.071,.0015)
        with pose((0,.017,.017),rx(.087)):
            box('Milled',0,0,0,.048,.012,.047,.0048)
            box('Soft touch',0,.0039,.001,.0475,.012,.0445,.0044)
            box('Black alloy',0,.009,-.019,.044,.0026,.003,.001)
            box('Smoked indicator',0,.0102,.017,.017,.0017,.002,.0007)
            # From behind in a +Z car, the screen-right direction is -X.
            sheet('Parking P',(0,.010055,0),-X*.029,Z*.029,fit=True)
        box('Screen',0,.010,-.04,.049,.004,.023,.0017)
        for state in ['OFF','ON']:
            with node('Display'+state):
                sheet('Brake '+state,(0,.01212 if state=='OFF' else .008,-.04),-X*.031,Z*.0146,fit=True)
        for x in [-.019,.019]:
            for z in [-.020,-.017,-.014,-.011]:
                box('Collar',x,.0128,z,.005,.0017,.0015,.00065)


def screw(x,y,z):
    with pose((x,y,z),rx(pi/2)):
        cyl('Black alloy',0,0,0,.0029,.0013,14)
        for a in [0,pi/2]:
            with pose(r=ry(a)):
                box('Diaphragm',0,.00068,0,.0032,.00014,.00071)


def device(front):
    # The lens points along device +Z. The body of the rear unit is 72% of the front unit.
    name = 'FrontRecorder' if front else 'RearRecorder'
    size = 1 if front else .72
    pivot = (.194,1.421,.749) if front else (.073,1.432,-1.446)
    a = .106 if front else pi-.0
    with node(name,pivot,ry(0 if front else pi)@rx(.106 if front else .155),size):
        box('Soft touch',0,0,0,.098,.057,.032,.009)
        box('Black alloy',0,0,-.005,.0983,.0569,.0014,.0006)
        box('Collar',0,0,-.0134,.095,.054,.008,.0036)
        box('Black alloy',0,.002,-.017,.088,.039,.003,.0014)
        box('Screen',0,.002,-.0184,.084,.035,.0022,.0011)
        with pose((0,.002,-.01965),ry(pi)):
            # Light pipe on the cabin-facing control surface.
            with node(name+'Light'):
                cyl_pos = rx(pi/2)
                with pose((-.031,0,0),cyl_pos):
                    cyl('Vulcanite',0,0,0,.00455,.0018,28)
                    ell('Record LED',0,.00078,0,.00361,.00184,.00361,28,8)
                    ell('Hot spot',.00073,.00246,.00065,.00086,.00023,.00063,12,6)
            panel('Recording',-.003,0,.0001,.0367,.01248)
            for k in range(4):
                h = .0036+.00213*k
                box('Printed',.023+k*.00365,-.0049+h/2,0,.0022,h,.00024)
        for j in range(4):
            x = -.027+j*.018
            box('Vulcanite',x,-.021,-.016,.014,.0053,.005,.0021)
            box('Collar',x,-.021,-.018,.0128,.0039,.0021,.0008)
            if j in [1,2]:
                box('Printed',x,-.021,-.0191,.004,.00044,.00021)
                if j==1:
                    box('Printed',x,-.021,-.01913,.00044,.0025,.00022)
        for k in [-1,1]:
            for h in [-.017,.017]:
                screw(k*.039,h,.016)
        for i in range(7):
            box('Vulcanite',-.033+i*.0034,0,.016,.00163,.017,.0013,.0006)
        with pose((.011,0,.016),rx(pi/2)):
            lathe('Black alloy',0,0,0,[(.023,-.004),(.023,.001),(.021,.004),(.019,.005),
                                        (.018,.015),(.016,.017),(.012,.017),(.010,.013)],52)
            for i in range(4):
                torus('Collar',0,.006+.0022*i,0,.0185,.00063,44,5)
            torus('Milled',0,.0147,0,.0179,.00068,56,7)
            cyl('Diaphragm',0,.013,0,.012,.003,52)
            ell('Coated optic',0,.014,0,.0117,.0042,.0117,52,12)
            torus('Blue edge',0,.016,0,.0103,.00061,52,6)
            torus('Black alloy',0,.0174,0,.0127,.00099,48,6)
        # Secondary forward-facing indicator is visible through the window.
        with pose((-.033,.014,.016),rx(pi/2)):
            cyl('Vulcanite',0,0,0,.00268,.002,20)
            ell('Record LED',0,.0008,0,.002,.0013,.002,18,6)
        tube('Soft touch',[(-.014,.031,0),(.014,.031,0)],.007,20)
        tube('Milled',[(-.014,.031,0),(-.015,.031,0)],.004,14)
    # Adhesive pads follow the two different window rakes. Ball joint and power lead.
    anchor = (.194,1.497,.737) if front else (.073,1.481,-1.480)
    with node(name+'Bracket'):
        with pose(anchor,ry(0 if front else pi) @ rx(-.93 if front else -.41),size):
            box('Foam tape',0,0,0,.046,.046,.004,.0017)
            box('Black alloy',0,0,-.004,.045,.045,.006,.002)
            box('Collar',0,0,-.008,.03,.025,.006,.0023)
        ball = V(anchor) - V([0,.011,.011 if front else -.012])
        ell('Collar',*ball,.011,.011,.011,18,8)
        start = V(pivot)+[0,.031*size,.002 if front else -.003]
        tube('Black alloy',[start,ball],.007*size,15)
        out = V(pivot)+[.037*size,.026*size,0]
        cyl('Black alloy',*out,.004,.011,14)
        far = (.265,1.587,.566) if front else (.141,1.598,-1.392)
        tube('Vulcanite',bez(out,out+[0,.069,.001],V(far)-[0,.031,.001],far,k=23),.00234,8)


def mirror():
    # Centre and yaw of the mint car's existing shell.
    with node('MirrorInsert',(0,1.429,.58),ry(.209+pi)):
        box('Black alloy',0,0,.029,.265,.079,.003,.0014)
        box('Milled',0,0,.0305,.262,.076,.0015,.0007)
        box('Screen',0,0,.0317,.2605,.074,.0015,.00065)
        panel('Silver glass',0,0,.0326,.258,.072)
        box('Soft touch',.005,-.046,.004,.049,.012,.028,.005)
        for k in range(-3,4):
            box('Black alloy',.005+.005*k,-.049,.016,.001,.005,.005)
        for dx in [-1,1]:
            box('Collar',dx*.133,.001,.015,.006,.05,.007,.002)


def inserts(draft):
    for name in ['brake','recorders']:
        finishes()
        lettering_maps()
        if name=='brake':
            brake()
            info = dict(forModel='van', engaged=False, button=[-.081,.749,.659])
        else:
            for front in [True,False]:
                device(front)
            mirror()
            info = dict(forModel='kei_mint',frontEye=[.205,1.4173,.7838],rearEye=[.06508,1.4281,-1.4709],
                        mirror=[-.00676,1.429,.54811],mirrorYaw=.209,mirrorSize=[.258,.072])
        save_asset(name,0 if draft else 40,info)
