"""Terraced plots, street trees, utilities and an unbuilt field beyond the rail."""
from geometry import *
from neighborhood import home, pane
from street import pole
from plants import branch_atlas, hedge, tree
from landscape import leaves, tree as distant_tree

r = Random(5407)


def houses():
    # Each lot is level even on the 7.5% grade. Low retaining walls step downhill.
    for side, key in [(-1,'West'),(1,'East')]:
        for i in range(13):
            z = -8.1-i*10.84-(.45 if side>0 else .09)
            y = level(z)+.36
            seed = 131 + i*7 + side*21 + (9 if side>0 else 0)
            with node(key+str(i),(side*8.843,y,z),ry(-side*pi/2)):
                box('Cement',0,-.541,-3.953,10.837,1.055,13.32,c=.76,step=2.4)
                home(0,0,0,seed,2 if i in ([3,6,11] if side>0 else [2,8]) else 0,i<7)
                box('Block',5.332,.342,-1.61,.17,.782,8.06)
                box('Cement',5.332,.76,-1.61,.2,.05,8.11)
                if i<8:
                    # Recessed brass letterbox, intercom and unlettered frosted nameplate.
                    for a,b,w,h,tint in [(1.758,1.19,.328,.063,'b2a386'),(1.579,.883,.082,.139,'535254'),
                                          (1.579,.915,.054,.041,'16181b')]:
                        box('Metal',a,b,2.354,w,h,.027 if b!=.915 else .032,c=tint)
                    for j in range(9):
                        box('Metal',1.649+j*.026,1.189,2.369,.011,r.uniform(.009,.028),.003,c='766d59')
                    for step in range(2):
                        box('Cement',.529,-.069-step*.102,1.668+step*.463,1.502,.107,.459)
                    if i%2:
                        # Screen-wall slats and hedge on the garden side of the gate.
                        box('Block',3.563,.176,2.27,3.442,.378,.161)
                        for j in range(23):
                            box('Trim',1.992+j*.142,.846,2.301,.084,1.021,.048)
                        for b in [.44,1.194]:
                            box('Iron',3.515,b,2.267,3.214,.052,.051)
                        hedge(3.57,0,1.59,2.79,.69,1.67,seed+25)
                    else:
                        hedge(4.68,0,1.22,.8,1.472,1.89,seed+34)
                if i%3 != 0:
                    # Roof antenna and utility service drop.
                    cyl('Zinc',2.44,6.881,-1.36,.022,2.6,7)
                    box('Iron',2.44,8.12,-1.36,1.241,.026,.029)
                    for j in range(9):
                        box('Zinc',1.894+j*.139,8.136,-1.36,.017,.021,.54-.033*j)
        with node(key+'SideRoad'):
            for j in range(5):
                x = side*(24.01+j*11.06)
                with pose((x,.166,-4.986)):
                    home(0,0,0,506+j+side*12,0,j==0)
            box('Sidewalk',side*42,.002,-9.5,48,.277,14.66)
        with node(key+'Horizon'):
            # Infill behind the street-facing row ends before the cross street.
            for i in range(12):
                z = -21-i*10.85
                for j in range(4):
                    x = side*(24.09+11*j)
                    with pose((x,level(z)-.8,z),ry(pi if i%2 else 0)):
                        w,h = r.uniform(7.3,9.4),r.uniform(6.1,8.3)
                        box('Plaster',0,h*.5,0,w,h,7.8,c=r.choice(['cdbfa8','e0dfcc','dbc8b9','e8e7e5']))
                        box('Roof',0,h,0,w+.89,.28,8.41,c='93a4b0')
                        for yy in [2.6,5.45]:
                            box('Tint',0,yy,0,w+.14,1.05,6.654)
                            box('Zinc',0,yy-.571,0,w+.44,.12,6.89)
                box('Cement',side*40,level(z)-1.179,z,45,2.11,10.85,c='908779')
        with node(key+'Gardens'):
            for j in range(12):
                z = -7.49-11.22*j+(1 if side==1 else -.92)
                if side==1 and j==0:
                    z = -12.4
                if side==-1 and j==0:
                    z = -6.83
                x = 5.29*side
                with pose((x,level(z)+.142,z),rx(math.atan(GRADE))):
                    box('Cement',0,.026,0,1.252,.081,1.729,c=.64)
                    box('Grate',0,.071,0,1.102,.021,1.58)
                    for k in [-.71,-.56,-.424,-.28,.28,.424,.56,.71]:
                        box('Zinc',0,.084,k,1.053,.012,.022,c=.46)
                tree(x,level(z)+.22,z,r.uniform(4.3,6.58),300+j*11+side,.81,j>=6)
                if j<7:
                    hedge(x,level(z)+.21,z,.83,1.37,.327,323+j)
            for j in range(12):
                z = -7-j*10.96
                tree(side*17.94,level(z),z,r.uniform(5.23,10.7),758+j+side,1,True)


def wires():
    with node('Utility'):
        poles = [-5.14-22.15*i for i in range(7)]
        x = 4.455
        def sag(a,b,k,gauge):
            t = np.linspace(0,1,18)[:,None]
            tube('Black',mix(V(a),V(b),t)-4*k*t*(1-t)*Y,gauge,5,caps=False)
        lines = [(11.41,-1.136,.014,.48),(11.41,0,.012,.49),(11.41,1.136,.014,.47),
                 (9.607,-.811,.014,.55),(9.607,.811,.014,.56),(7.515,.089,.021,.51),
                 (6.663,-.431,.017,.65),(6.663,.431,.024,.65),(5.58,.17,.027,.63),
                 (5.795,.195,.01,.68),(5.926,.166,.011,.78)]
        for i,z in enumerate(poles):
            with pose((x,level(z)+.114,z),ry(-pi/2)):
                pole(0,0,i%2==0)
            if i>0:
                for y,dx,radius,bow in lines:
                    sag([x+dx,y+level(z)+.114,z],[x+dx,y+level(poles[i-1])+.114,poles[i-1]],bow,radius)
            if 0<i<6:
                for side in [-1,1]:
                    for a in [0,.116]:
                        sag([x,level(z)+7.65+a,z],[side*9.1,level(z-2.7)+5.82+a,z-2.7],.86,.009)
        for side in [-1,1]:
            last = None
            for j in range(3):
                xx = side*(12.62+j*21.5)
                with pose((xx,.136,-.56)):
                    pole(0,0,j%2==1)
                if last is not None:
                    for y,dz,radius,bow in lines:
                        sag([xx,y+.136,-.56+dz],[last,y+.136,-.56+dz],bow,radius)
                last = xx
            for y,dx,radius,bow in lines[:3]:
                sag([x+dx,y+level(poles[0])+.114,poles[0]],[side*12.62,y+.136,-.56+dx],bow,radius)
    # Two bent orange supports, black gasket and domed mirror dish.
    for index,(x,z,yaw) in enumerate([(-4.727,-1.464,2.341),(4.56,-39.652,-2.47)]):
        with node('Convex'+str(index),(x,level(z)+.136,z),ry(yaw)):
            orange = 'f66d16'
            tube('Paint',[(0,0,0),(0,2.29,0),(-.04,2.43,0),(-.18,2.56,0),(-.19,2.94,0)],.046,14,c=orange)
            for y in [.276,.47,1.29]:
                cyl('White',0,y,0,.05,.12,16)
            box('Rail',0,1.83,0,.173,.42,.099,.008)
            panel('Caution',0,1.83,.051,.152,.397)
            with pose((-.19,2.87,.112),rx(pi*.54)):
                cyl('Paint',0,0,0,.414,.088,42,c=orange)
                ell('Nickel',0,.042,0,.391,.062,.391,48,12)
                torus('Rubber',0,.051,0,.39,.012,48,6)
                t = np.linspace(-1.26,1.26,32)
                cap = np.stack([np.sin(t),t*0,-np.cos(t)],1)
                surface('Metal',[cap*.418,cap*.421+Y*.166],c=orange)


def meadow():
    # No buildings or pedestrians behind the rail, including in the distance.
    with node('VacantLot'):
        x, z = np.meshgrid(np.linspace(-169,169,119),np.r_[260,138,87,np.linspace(57,8,58)])
        y = -.017 + np.minimum(1,(z-8)*.23)*(.22*np.cos(.62*x)+.16*np.cos(z*.42))+.014*(z-8)
        surface('Grass',np.stack([x,y,z],2),uv=np.stack([x,z],2)/4.1,
                c=(.76+.12*np.sin(x*.44)*np.cos(z*.47))[:,:,None]*V([1.,1.,.97]))
        for j in range(24):
            x = -34.2+j*3
            hedge(x,0,9.52,2.98,1.12,r.uniform(.72,1.39),12+j)
            if abs(x)<13:
                hedge(x,-.017,9.13,3.34,.98,.694,53+j)
        for i in range(950):
            x,z = r.uniform(-19,19),r.uniform(8.48,14.51)
            h = r.uniform(.113,.596)
            with pose((x,-.048,z),ry(r.random()*pi)):
                for a in [0,pi*.5,pi,pi*1.5]:
                    with pose(r=ry(a)):
                        quad('Tall grass',(-h,0,0),(h,0,0),(h,h,.07),(-h,h,.07),c=.91,norm=Y)
        for i in [-1,1]:
            for j in range(5):
                x = i*(9.8+5*j+r.random()*2.61)
                z = r.uniform(12.6,19.5)
                tree(x,-.19,z,r.uniform(4.7,8.22),71+j*11+i,1.32,abs(x)>18)
    with node('HorizonTrees'):
        for j in range(399):
            x,z = r.uniform(-110,110),r.uniform(25,66)
            distant_tree(x,-.5,z,r.uniform(4.76,13.7), z<34 and abs(x)<48)
        for i in range(170):
            x,z = r.uniform(-112,112),r.uniform(-166,-139)
            distant_tree(x,8,z,r.uniform(5.2,14.33),False)
        mat('Ridges','7c9896',.99,ao=0,both=True,cast=False)
        for k in range(3):
            a = np.linspace(0,tau,326)
            rad = 151+73*k
            h = 18+10*k+6*np.sin(7*a+2*k)+4*np.cos(18*a)+3*np.sin(34*a+k)+np.sin(92*a)
            p = np.stack([np.sin(a)*rad,h*0,np.cos(a)*rad],1)
            surface('Ridges',[p-Y*20,p+h[:,None]*Y],c=['658474','94aa9e','bfcac3'][k])


def surrounds():
    branch_atlas()
    leaves()
    houses()
    wires()
    meadow()
