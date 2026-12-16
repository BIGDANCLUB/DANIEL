"""Three independently switchable signal heads and the closed end of the T."""
from geometry import *


def signal_lenses():
    # Two optical layers in one map. White LED cores and a dim recessed honeycomb.
    disk = np.zeros((384,384,3), np.uint8)+43
    for j in range(-12,13):
        for i in range(-12,13):
            x,y = 192+16*i+(j%2)*8,192+j*14
            cv2.circle(disk,(x,y),7,(102,)*3,-1,cv2.LINE_AA)
            cv2.circle(disk,(x,y),5,(248,)*3,-1,cv2.LINE_AA)
            cv2.circle(disk,(x-1,y-1),2,(255,)*3,-1,cv2.LINE_AA)
    pic('LED cells',disk,97)
    mat('Head shell','434b50',.49,.38)
    mat('Hood','24282b',.43,.31,both=True)
    for name, colour in [('green','04fdba'),('yellow','ffb504'),('red','fe1003')]:
        mat('Lens '+name,'29323b',.34,.16,diff='LED cells',em=colour,
            glow=4.3 if name=='red' else 0,ao=0)


def signal(name,x,z,angle,arm):
    # +Z faces traffic in this local frame. Green is on the viewer's left.
    with node(name,(x,0,z),ry(angle)):
        cyl('Cement',0,.101,0,.238,.219,20)
        lathe('Zinc',0,0,0,[(.156,.14),(.138,.56),(.114,4.35),(.087,6.19),(0,6.2)],20)
        for y in [.22,.49,1.14,1.66,4.58,5.03,5.64,6.15]:
            cyl('Grate',0,y,0,.17-.009*y,.065,18)
        for y in [.78,.91,1.04]:
            cyl('Rail',0,y,0,.143,.071,20)
        box('Head shell',0,1.39,.127,.225,.435,.123,.019)
        box('Zinc',0,1.4,.194,.2,.408,.013)
        tube('Zinc',[(0,5.03,0),(arm,5.03,0)],.073,14)
        tube('Zinc',[(0,5.64,0),(arm,5.64,0)],.043,12)
        tube('Grate',[(0,4.58,0),(arm*.51,5.03,0)],.041,12)
        s = math.copysign(1,arm)
        mid = arm-s*.699
        for i in range(7):
            cyl('Black',(arm-s*1.24)*i/6,5.03,0,.08,.014,10)
        tube('Rubber',bez((mid,5.05,.029),(mid-.182,4.59,.126),(mid-.271,5.32,.15)),.017,7)
        with pose((mid,5.337,.186)):
            for a in [-1,1]:
                box('Zinc',a*.433,0,-.153,.073,.728,.064,.01)
                for h in [-.196,.196]:
                    box('Grate',a*.433,h,-.111,.091,.066,.165)
                    tube('Zinc',[(a*.433,h,.081),(a*.433,h,.092)],.014,6)
            box('Head shell',0,0,0,1.287,.486,.144,.064)
            box('Rubber',0,0,.069,1.227,.439,.029,.014)
            for i,color in enumerate(['green','yellow','red']):
                a = (i-1)*.402
                with pose((a,0,.097),rx(pi/2)):
                    cyl('Black',0,0,0,.19,.069,36)
                    torus('Head shell',0,.038,0,.168,.016,40,7)
                    ring = circle(52)[:52]
                    pts = ring*.152+Y*.047
                    f = [[0,k+1,(k+1)%52+1] for k in range(52)]
                    add('Lens '+color, np.vstack([Y*.056,pts]),
                        np.vstack([Y,unit(ring*.16+Y)]),f,np.vstack([[.5,.5],ring[:,[0,2]]*.498+.5]))
                    # Rolled visor with a scalloped edge below the horizontal.
                    theta = np.linspace(-1.803,1.803,33)
                    q = np.stack([np.sin(theta),theta*0,-np.cos(theta)],1)
                    rim = q*.177+(np.clip(np.cos(theta)*.157+.12,.068,.265))[:,None]*Y
                    surface('Hood',[q*.175+Y*.015,rim])
                    tube('Head shell',rim,.0048,5)
                    for t in [-1,1]:
                        tube('Zinc',[(t*.137,.029,.119),(t*.137,.044,.119)],.007,6)


def barrier():
    # A folded W strip. Extra sampling within 1.5 m of the impact keeps the rolling crease smooth.
    g = np.random.default_rng(226)
    patina = 231 + 6*noise(g,1024,256,6,64)+7*noise(g,1024,256,1)+5*noise(g,1024,256,67,6)
    mat('Rail enamel',diff=pic('Off white',np.stack([patina,patina,patina-7],2)),
        rough=.375,metal=.23,coat=.18,both=True,tile=1.94)
    mat('Washer','babbbc',.37,.66)
    with node('BarrierFoot'):
        box('Cement',0,.002,8.238,148,.195,.471,step=4)
        box('Cement',0,-.04,7.877,148,.1,.28,step=4,c=.72)
        for i in range(-19,20):
            x = LANE+1.5+3*i
            cyl('Rail',x,.382,RAIL+.217,.073,.747,14)
            cyl('Rail',x,.753,RAIL+.217,.077,.026,14)
            cyl('Zinc',x,.122,RAIL+.217,.092,.041,14)
            box('Grate',x,.581,RAIL+.147,.132,.16,.153)
            if i%2==0:
                cyl('Zinc',x,.802,RAIL+.209,.021,.154,10)
                tube('Rail',[(x,.874,RAIL+.225),(x,.874,RAIL+.142)],.065,16)
                tube('Stud',[(x,.874,RAIL+.143),(x,.874,RAIL+.126)],.052,20)
    with node('WBeam',(LANE,0,RAIL)):
        section = V([(.398,.103),(.404,.094),(.441,.019),(.453,.004),(.471,0),(.485,.005),
                     (.499,.017),(.554,.076),(.566,.082),(.581,.082),(.593,.074),
                     (.651,.011),(.664,.002),(.681,0),(.692,.004),(.707,.02),
                     (.742,.093),(.75,.111)])
        for j in range(-18,20):
            center = j*3
            u = np.linspace(center-1.5,center+1.5,161 if j==0 else 4)
            p = V([[[x,y,z] for x in u] for y,z in section])
            tint = np.interp(section[:,0],[.398,.453,.551,.58,.664,.75],[.67,.92,.62,.72,.98,.85])
            col = np.broadcast_to(tint[:,None,None],p.shape)
            surface('Rail enamel',p,rev=True,c=col)
            # Lapped ends and hardware are outside the moving zone.
            x = center+1.5
            surface('Rail enamel',V([[[x+t,y,z-.003] for t in [-.08,.08]] for y,z in section]),rev=True)
            for y in [.471,.677]:
                for k in [-1,1]:
                    a = x+.049*k
                    tube('Washer',[(a,y,0),(a,y,-.011)],.022,12)
                    tube('Rail',[(a,y,-.01),(a,y,-.024)],.014,6)


def junction():
    signal_lenses()
    signal('Downhill',5.29,8.934,pi,4.25)
    signal('FromLeft',-6.11,8.825,pi*.5,3.79)
    signal('FromRight',6.31,-.642,-pi*.5,3.42)
    barrier()
