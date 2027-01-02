"""Small props, local origins at the base or the phone centre. +Y up."""
from build import *

def coffee():
    with node("Coffee"):
        lathe("Paper",0,0,0,[(0,0),(.032,0),(.033,.002),(.044,.112),(.042,.113),(.031,.009),(0,.009)],60,"fff9ed")
        torus("Paper",0,.112,0,.044,.0023,60,10,"fff8ec")
        lathe("Paper",0,0,0,[(.0345,.025),(.0364,.026),(.042,.084),(.041,.085)],64,"ae7846")
        for y,r in [(.031,.0368),(.079,.0416)]:
            torus("Paper",0,y,0,r,.00064,64,5,"724126")
        for j in range(4):
            with pose(r=ry(j*pi/2)):
                with pose((0,.055,.0396),rz(-.56)@rx(-.09)):
                    ell("Enamel",0,0,0,.0078,.0126,.0016,24,12,"512d19")
                    tube("Paper",[(.00113*sin(305*y),y,.00155) for y in np.linspace(-.011,.011,20)],.00055,6,"ebc190")
        mat("Brew","331809",.16)
        cyl("Brew",0,.103,0,.0419,.005,64)
        torus("Enamel",0,.1054,0,.041,.001,64,8,"a3602e")
        r=Random(90)
        for i in range(146):
            a=r.uniform(0,tau)
            rad=r.uniform(.036,.0413) if i<120 else r.uniform(.016,.039)
            size=r.uniform(.0003,.0014)
            ell("Enamel",rad*sin(a),.10542,rad*cos(a),size,size*.54,size,8,4,r.choice(["a7713d","c58a4b","80481e"]))

def cones():
    # Five independent wire supports and flared paper holders left after dessert.
    with node("EmptyCones"):
        for i in range(5):
            with pose(((i-2)*.098,0,.005*cos(i*4)),ry(.16*sin(i*6.6))):
                torus("Nickel",0,.003,0,.039,.003,40,8)
                torus("Nickel",0,.083,0,.032,.0027,40,8)
                for a in [-.026,.026]:
                    tube("Nickel",[(a,.003,-.03),(a,.012,-.031),(a,.078,-.022),(a,.083,-.019)],.0026)
                lathe("Paper",0,0,0,[(0,.016),(.01,.016),(.037,.109),(.038,.113),(.037,.114),(.036,.11),(.009,.019),(0,.019)],44,"fff5e5")
                torus("Paper",0,.113,0,.0376,.0013,44,8,"fff8eb")
                hue=["e76c42","ed9537","dd6349","208e87","ee8e31"][i]
                lathe("Paper",0,0,0,[(.031,.086),(.0362,.104)],44,hue)
                for j in range(12):
                    with pose(r=ry(j*tau/12)):
                        disc("Paper",0,.095,.03361,.003,.00058,"fff8df",10)
                for a in [2.2,i*.8]:
                    with pose(r=ry(a)):ell("Enamel",0,.112,.037,.0031,.002,.0023,c="fffbe5")

def blanket():
    # Along X, head towards -X. Loft over shoulders, knees, ankles and feet.
    with node("Blanket"):
        x,v=np.meshgrid(np.linspace(-.85,.85,143),np.linspace(-1,1,85))
        def bell(x,a,r):return np.exp(-((x-a)/r)**2)
        r=abs(v)
        y=np.interp(x,[-.85,-.74,-.49,-.18,.11,.38,.62,.73,.85],[.28,.36,.338,.31,.29,.26,.156,.234,.006])
        y+=.035*bell(x,.175,.37)*np.cos(7*v+pi)
        folds=.013*np.sin(29*x+6*v+np.sin(v*11))+.009*np.cos(68*x-5*v+np.sin(9*x))+.016*np.sin(31*v+4*x)
        y=np.maximum(.004,y*(1-r**3.53)+folds*(1-r**8))
        u=x+.012*np.sin(7*v+3*x)
        z=v*(.376+.008*np.cos(26*x)+.009*np.sin(5*x))
        p=np.stack([u,y,z],2)
        weave=Image.new("RGB",(256,256),"#bf6643")
        d=ImageDraw.Draw(weave)
        for i in [5,53]:
            d.rectangle((0,i,255,i+14),"#a35139")
            d.rectangle((i,0,i+14,255),"#98422f")
        for i in [27,34,39,221]:
            d.line((0,i,255,i),"#efba7b",3)
            d.line((i,0,i,255),"#ffd79d",3)
        ink("Wool",weave,rough=.95,both=True)
        surface("Wool",p,np.stack([x*4.1,v*2],2),rev=True)
        for edge in [p[:,0],p[:,-1],p[0],p[-1]]:tube("Cotton",edge,.005,6,"ffd9a6")
        surface("Cotton",p[:,:10]+Y*.006,c="ffd795",rev=True)
        tube("Cotton",p[:,9]+Y*.007,.009,8,"f7be88")
        for j in [0,-1]:
            a=p[:,j]
            if j==0:continue
            surface("Cotton",np.stack([a,a*[1,0,1]]),c="a44b2d")

def phone():
    with node("Phone"):
        box("Graphite",0,0,0,.076,.154,.0098,.0048)
        box("Nickel",0,0,0,.0762,.153,.005,.002)
        box("Rubber",0,0,.003,.0758,.153,.005,.002)
        im=Image.new("RGB",(384,792),"#122f46")
        d=ImageDraw.Draw(im)
        for j,c in enumerate(["#18506b","#328892","#dea550","#ffe6a3"]):
            d.ellipse((-350+j*120,347+j*45,770,1490),c)
        d.text((192,181),"12:00","white",font(118,"Light"),anchor="mm")
        d.text((192,314),"土 曜 日","white",font(38),anchor="mm")
        d.rounded_rectangle((130,758,254,766),4,"white")
        ink("Display",im,rough=.19,em="ffffff",glow=.56)
        panel("Display",0,0,.00565,.07,.146)
        box("Graphite",0,.068,.006,.019,.004,.001,.0004)
        for y in [.042,.017]:box("Graphite",.038,y,0,.002,.016,.003,.001)
        for y in [.057,.032]:
            disc("Graphite",.021,y,-.005,.011,.004)
            disc("Enamel",.021,y,-.007,.008,.001,"14233d")
            ring("Nickel",.021,y,-.007,.009,.001)

if __name__=='__main__':
    start()
    coffee()
    cones()
    blanket()
    phone()
    scene('props')
