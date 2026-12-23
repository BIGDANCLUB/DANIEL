"""One straight block in the afternoon. +Z up the street, +X towards the nursery."""
from asset import save
from geometry import (palette, photo, V, Y, Z, np, box, pose, node, mat, rx, ry, tube,
                      cyl, panel, surface, sheet, pi, sin, cos, Random, ell, rgb, torus)
from mesh import rz
from roadbed import surfacing
from plants import branch_atlas, tree, hedge
from pavement import signpost, cover, drains
from neighborhood import home
from blocks import glazing, porch, pole
from lot import stop
from sign_ink import boards
from hinata import school
import sys

H = .115
rng = Random(812)
layout = dict(units="metres", forward="+Z", ground=0, sidewalk=H,
              road=[[-7.5,5.8],[-2.5,3.4],[2.5,3.4],[7.5,5.8]],
              gate=[5.2,H,-.85], parking=[[5.2,2],[12.7,7]], aisle=[7,13], driveway=[8,12],
              sign=[3.25,2.65,-8.5], signNormal=[0,0,-1],
              name="ひなた保育園", spaces=3, parkingLabel="送迎用駐車場")


def edge(z):
    return np.interp(np.abs(z), [2.5, 7.5], [1.7, 2.9])


def asphalt(x0,x1,z0,z1,y,c):
    x,z=np.meshgrid(np.linspace(x0,x1,21),np.linspace(z1,z0, max(4,int(z1-z0)+1)))
    surface("Asphalt",np.stack([x,x*0+y,z],2),np.stack([(x+4)/8,z/24],2),
            uv2=np.stack([x,z],2)/2.64,c=c)


def road():
    with node("Street"):
        box("Cement",0,-.18,0,240,.32,290,c=.72)
        asphalt(-3.16,3.16,-126,126,0,1.18)
        for x,z in [(-.73,-14.6),(-.6,3.45),(1,18.8),(-.31,-31)]:
            cover(x,z)
    for s in [-1,1]:
        with node("NurseryWalk" if s==1 else "WestWalk"):
            zz=np.arange(104,-105,-.25)
            e=edge(zz)
            # Lower only the driveway lip. The footway is flat again at X=5.2.
            drop=np.interp(zz,[7.5,8,12,12.5],[0,.104,.104,0]) if s>0 else e*0
            x=np.stack([e,e+.015,e+.154,(5.2+e)*.5,zz*0+5.2],axis=1)*s
            y=H-np.stack([drop+.007,drop,drop,.5*drop,zz*0],axis=1)
            z=np.broadcast_to(zz[:,None],x.shape)
            surface("Cement",np.stack([x,y,z],2),np.stack([x,z],2)/2.4,rev=s<0,c=.88)
            wall=V([np.stack([s*e,e*0-.01,zz],1),np.stack([s*e,H-drop-.007,zz],1)])
            surface("Cement",wall,rev=s>0,c=.73)
            for i in range(-65,65):
                z0=i+.5
                z1=z0+1
                a,b=edge(z0),edge(z1)
                angle=np.arctan(s*(b-a))
                cx=s*(a+b)*.5
                cz=i+1
                with pose((cx,0,cz),ry(angle)):
                    length=np.hypot(1,b-a)-.004
                    box("Cement",-.107*s,-.009,0,.218,.027,length,.002,c=rng.uniform(.52,.66),off=(rng.random(),0))
                    if not(s==1 and 7<=cz<=13):
                        box("Cement",.083*s,H-.025,0,.153,.063,length,.009,c=rng.uniform(.88,1.06))
                    if i%9==1:
                        drains(-.11*s,0)
                if i%2==0 and not(s>0 and -4<=cz<=13):
                    w=5.2-edge(cz)-.17
                    box("Sidewalk",s*(5.2-.5*w),H,cz,w,.0015,.009,c=.44)
                if s==-1 and abs(cz)<8:
                    for j in range(4):
                        zz=cz-.375+.25*j
                        box("Cement",-4.02,H+.001,zz,.27,.005,.244,c=.72)
            # Longitudinal joint along the pedestrian edge, never a lane marking.
            for a,b in [(-56,7.45),(12.65,55)]:
                box("Cement",s*4.78,H+.001,(a+b)/2,.014,.002,b-a,c=.47)


def restriction():
    # Local front is +Z. After yaw pi screen right is -X. Slash goes down to the right.
    with node("NoParking316",(3.25,0,-8.5),ry(pi)):
        signpost(.116,2.65)
        with pose((0,2.65,.075)):
            def disc(m,r,z,depth):
                with pose((0,0,z),rx(pi/2)):
                    cyl(m,0,0,0,r,depth,96,b=.001)
            disc("Zinc",.309,0,.023)
            disc("Vermilion",.301,.013,.005)
            disc("Cobalt",.245,.016,.003)
            with pose((0,0,.019),rz(-pi/4)):
                box("Vermilion",0,0,0,.523,.073,.003,.001)


def bay_lines():
    with node("Dropoff"):
        # The approach at z=8..12 is entirely separate from the garden path.
        asphalt(5.2,13.32,1.98,13,H,1.27)
        box("Cement",9.25,H-.04,1.34,8.1,.08,1.287,step=.5,c=.87)
        for i in range(4):
            x=5.2+2.5*i
            box("Painted stripe",x,H+.002,4.5,.108,.004,5.06)
            box("Painted stripe",x,H+.002,7,.47,.004,.112)
        box("Painted stripe",8.95,H+.002,2,7.6,.004,.106)
        for i in range(3):
            x=6.45+2.5*i
            with node("Space"+str(i+1),(x,H,4.5)):
                for side in [-1,1]:
                    stop(.665*side,-1.67,rng)
                # Reserved-bay roundel facing arriving cars.
                cyl("Paint",0,.003,.535,.49,.004,48,c="337576")
                torus("White",0,.006,.535,.453,.014,48,5)
                with pose((0,0,.536),ry(pi)):
                    parking_p(0,0,.014,.63)
        for s in [-1,1]:
            z=10+2.24*s
            cyl("Zinc",5.24,H+.37,z,.053,.74,18)
            cyl("Rail",5.24,H+.74,z,.057,.089,20,b=.011)
            cyl("Caution",5.24,H+.672,z,.054,.034,18)
        for x,z,w,d in [(13.44,7.5,.22,11.4),(9.15,13.13,8.8,.22),(5.12,5.04,.16,5.61)]:
            box("Cement",x,.177,z,w,.145,d,.021,step=.82)
        for z in np.arange(2.42,7.69,1.27):
            cyl("Rail",5.12,.52,z,.036,.59,16)
        for h in [.52,.813]:
            tube("Rail",[(5.12,h,2.42),(5.12,h,7.5)],.033,12)
        # Low planting along the rear fence, well beyond the nearest empty bay.
        hedge(9.32,H,13.59,8.2,.56,1.1,815)
        for z in [3.11,7.43,11.4]:
            tree(14.73,H,z,4.6,831+int(z),.7)
        box("Sidewalk",15.1,.046,7.45,3.65,.132,11.4)
        hedge(13.99,.11,7.6,.45,10.7,.92,320)
        for j in range(8):
            box("Metal",5.55+j*1.1,.65,13.18,.039,1.05,.035,c="556b67")
        for y in np.arange(.48,1.22,.132):
            box("Zinc",9.2,y,13.18,8.4,.014,.014)
        # A road-facing sign and a matching short ground legend for the vertical view.
        with pose((8.95,H+.008,7.88),ry(pi)@rx(-pi/2)):
            panel("PickupParking",0,0,0,4.28,.78)
    with node("PickupSign",(5.038,H,3.64),ry(-pi/2-.24)):
        for s in [-1,1]:
            cyl("Zinc",.98*s,1.01,0,.042,2.02,16)
            cyl("Iron",.98*s,.15,0,.053,.18,16)
        box("Paint",0,1.87,0,3.04,.733,.105,.042,c="0d655f")
        box("Paint",.288,1.87,.054,2.38,.575,.016,.008,c="fffdf3")
        panel("PickupParking",.289,1.87,.064,2.37,.448)
        with pose((-1.154,1.86,.062),rx(pi/2)):
            parking_p(0,0,0,.57)


def parking_p(x,z,y,s):
    # P built from a stem and a curved bowl.
    with pose((x,y,z),scale=s):
        tube("White",[(-.16,0,.414),(-.16,0,-.392),(.036,0,-.392)]+[
            (.035+.22*sin(t),0,-.182-.21*cos(t)) for t in np.linspace(.12,pi,18)]
            +[(-.16,0,.028)],.073,8)


def houses():
    # Reuse the residential details of alley(), not its junction or storefronts.
    for s,key in [(-1,"West"),(1,"East")]:
        for i in range(-6,7):
            z=i*10.89+(2.34 if s<0 else -2.34)
            seed=614+i*11+s*3
            if s>0 and abs(i)<2:
                continue
            near = -30<z<21
            with node(key+str(i),(s*7.56,H,z),ry(-s*pi/2)):
                box("Cement",0,-.09,-3.62,10.88,.174,11.95,c=.87,step=2)
                home(0,0,0,seed,2 if i%4==1 else 0,near)
                box("Block",5.336,.579,-1.64,.158,1.18,7.8,step=.79)
                box("Cement",5.336,1.19,-1.64,.203,.058,7.88)
                box("Block",3.76,.411,2.18,3.1,.837,.165,step=.62)
                box("Cement",3.76,.846,2.18,3.14,.066,.22)
                if near:
                    porch(seed)
                    for j in range(21):
                        box("Trim",2.32+j*.141,1.204,2.176,.096,.677,.051,c=1+.36*(i%3))
                    for h in (1.02,1.39):
                        box("Grate",3.74,h,2.12,3.07,.046,.04)
                    hedge(3.76,0,.87,2.1,.61,1.24,623+i)
                    if i%2:
                        cyl("Zinc",2.51,6.99,-1.4,.022,2.63,8)
                        box("Iron",2.51,8.303,-1.4,1.1,.02,.027)
                        for j in range(9):
                            box("Zinc",2+j*.121,8.32,-1.4,.02,.015,.32+.02*j)
                if not near or i%2:
                    tree(-4.44,0,-.3,5.4,436+i,.53,True)
        with node("Horizon"+key):
            for i in range(-5,6):
                x,z=22.2*s,i*10.9
                h=rng.uniform(5,12)
                box("Plaster",x,h*.5,z,8.6,h,10.4,c=rng.choice(["c6b8a2","d5d1c2","ccc6bf"]))
                box("Cement",x,h,z,8.86,.3,10.76)
                for y in np.arange(1.5,h-1,3):
                    for a in [-3,0,3]:
                        box("Tint",x-s*4.33,y,z+a,.07,1.38,1.9)
                        box("Rail",x-s*4.398,y,z+a,.16,1.415,.043)
                        for dy in [-.704,.704]:
                            box("Rail",x-s*4.385,y+dy,z+a,.24,.045,2.11)
                        if i%2==0:
                            box("Plaster",x-s*4.796,y-.28,z+a,.11,.711,2.35,c="cfb89b")
                            box("Metal",x-s*4.52,y-.704,z+a,.76,.145,2.45,c="efe6d5")
            # Carry the street past the detailed plots. Break up the horizon in long lenses.
            for k in range(9):
                for direction in [-1,1]:
                    z=(76+9.31*k)*direction
                    x=s*rng.uniform(8.9,10)
                    h=rng.uniform(4.88,9.6)
                    box("Plaster",x,h*.5,z,8.87,h,8.88,c=rng.choice(["ccb89c","e2dcd3","b8bfc1"]))
                    box("Cement",x,h,z,9.66,.29,9.2)
                    for yy in np.arange(1.64,h-.5,3):
                        for dz in [-2.2,1.5]:
                            box("Tint",x-4.45*s,yy,z+dz,.088,1.55,2.46)
                    if k%2==0:
                        tree(s*4.8,H,z,5.4,547+k,.7,True)
            for i in range(5):
                h=rng.uniform(9,22)
                box("Sidewalk",i*8-16,h*.5,135*s,10,h,10,c=.92)
    with node("SouthCourt"):
        box("Cement",10.25,.036,-15.68,10.5,.14,5.68)
        box("Block",5.16,.61,-15.68,.19,1.02,5.68)
        box("Cement",5.16,1.152,-15.68,.229,.064,5.69)
        hedge(5.87,H,-15.68,.56,5.17,1.51,845)
        tree(8.23,H,-15.16,6.02,811,.91)
        for dx in [11,12,13]:
            with pose((dx,H,-16)):
                box("Metal",0,.795,0,.95,1.59,1.25,c="ced1cf")
                box("Grate",0,.48,.63,.84,.721,.041)
                box("Zinc",0,1.6,0,1,.053,1.34)
    with node("WestVerge"):
        # Garden opposite the gate. Keep the view down the channel clear.
        for z in [-3.89,3.91]:
            box("Block",-3.802,.281,z,1.21,.36,2.91,.02)
            box("Trim",-3.802,.46,z,1.087,.02,2.78)
            hedge(-3.8,.453,z,.7,2.4,.664,727+int(z))
        for z in [-2.02,0,2.02]:
            cyl("Metal",-2.107,.461,z,.059,.698,14,c="666557")
            cyl("White",-2.107,.765,z,.061,.053,14)
            cyl("Caution",-2.107,.698,z,.061,.038,14)
            ell("Grate",-2.107,.811,z,.059,.024,.059,14,4)
    glazing()
    with node("Lines"):
        # Stay above the west pavement. No overhead cables crossing the action.
        for z in range(-54,67,20):
            with pose((-4.45,H,z),ry(pi/2)):
                pole(0,0,z%40==6)
            if z<66:
                for h,dx in [(11.405,-1.134),(11.405,0),(11.405,1.134),(9.59,-.81),(6.66,.41)]:
                    tube("Black",[(dx-4.45,H+h-.65*sin(pi*t),z+20*t) for t in np.linspace(0,1,18)],.014,5)


def build():
    palette()
    surfacing()
    branch_atlas()
    boards()
    for m,c in [("Cobalt","1141a6"),("Vermilion","db1520")]:
        mat(m,c,.37,.09,em=c,glow=.12)
    photo("Brick","brick_wall_09",2.39,"ffefe7",.45,1024)
    road()
    restriction()
    bay_lines()
    houses()
    school(H)
    save("pickup",0 if "--draft" in sys.argv else 28,layout)


if __name__ == "__main__":
    build()
