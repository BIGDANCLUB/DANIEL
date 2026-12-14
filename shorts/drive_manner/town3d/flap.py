"""Floor units. Each leaf turns about its actual steel pin in the street-side bearing."""

from mesh import *
from finish import BAYS, fb, image, clip, cv2

CENTRE_Z = 4.8
PIN = (0, .034, .105)
UP = .6


def coatings():
    # Powder film, oxide, exposed steel. Same chip field drives colour, height
    # and roughness so that the scratches glint and go dark as the leaf moves.
    rng = np.random.default_rng(218)
    w,h=2048,256
    v,u = np.mgrid[:h,:w].astype("f")
    def noise(s, t=None):
        return fb(rng,w,h,s,t)
    grain = noise(1)
    coarse = noise(14)+.72*noise(46)
    scuff = np.zeros((h,w),"uint8")
    for k in range(190):
        x,y = rng.uniform(0,w),rng.uniform(0,h)
        a = rng.normal(1.57,.31) if k%3 else rng.uniform(-pi,pi)
        length = rng.uniform(6,145)
        for j in range(rng.integers(1,6)):
            ox,oy = x+rng.normal()*6,y+rng.normal()*6
            dx,dy = length*rng.uniform(.21,1)*cos(a),length*rng.uniform(.42,1)*sin(a)
            cv2.line(scuff,(round(ox),round(oy)),(round(ox+dx),round(oy+dy)),int(rng.uniform(70,250)),
                int(rng.choice([1,1,1,2,3])),cv2.LINE_AA)
    cuts = scuff.astype("f")/255
    edges = np.maximum(0,1-np.minimum(v,h-v)/13)
    scratch = 1.7*cuts + 1.5*edges + .19*coarse + .23*noise(3) + .16*grain
    worn = np.clip((scratch-.91)*3.3,0,1)
    rust = np.clip((scratch-.76)*3,0,1) - .78*worn
    exposed = 142+grain*26 + noise(1,8)*11
    paint = 1+ .019*grain + .016*coarse - .13*cuts - .09*edges + .018*noise(4,24)
    height = noise(2)*.037 + grain*.024 - .54*worn - cuts*.11
    dy,dx = np.gradient(height)
    normal = unit(np.stack([-dx,dy,np.ones_like(dx)],-1))
    micro = image("Enamel chips / normal",clip(normal*127+128),94)
    arm = image("Enamel chips / orm",clip(np.stack([248-32*rust,114+grain*11+coarse*8+57*rust-39*worn,36+203*worn],-1)),94)
    for name, color, striped in [("Signal","ffb711",False),("Stripes","ffb711",True),("Carriage","353940",False)]:
        albedo = np.array(list(bytes.fromhex(color))) * paint[...,None]
        if striped:
            mask = ((abs(u-w*.5) + v*.68 + 68) % 348 < 133) & (v>8) & (v<h-9)
            albedo[mask] = paint[mask,None]*[26,29,28]
        albedo = mix(albedo, V([104,69,40]), rust[...,None])
        albedo = mix(albedo,exposed[...,None]+[15,13,10],worn[...,None])
        mat(name, diff=image(name+" / powder coat",clip(albedo),95),nor=micro,arm=arm,
            tile=1.29,rough=1,metal=1,strength=.83,coat=.11,ao=.85)
    # Separate brushed and rubber finishes for the turned shaft, anti-slip pad
    # and fasteners. A fine anisotropic grain also runs across the meter fascia.
    a=fb(rng,512,512,1)*3.8+fb(rng,512,512,58,1)*8+fb(rng,512,512,120,36)*3
    mat("Brushed",rough=.375,metal=.81,diff=image("Brushed steel",clip(a[...,None]+[188,190,192]),92),tile=.29)
    mat("Tread pad","1e2122",.76,nor="Lime / normal",tile=.15,strength=.62)
    mat("Plate zinc","c1c0b7",.32,.88)
    mat("Reflector","ff8118",.29,.28,em="7d3805",coat=.26)


def bolt(x,y,z,r=.011,angle=0):
    """Washer, hex head with turned bevel, and a black recessed hex socket."""
    with pose((x,y,z),ry(angle)):
        cyl("Iron",0,.0005,0,r*1.66,.0014,16)
        cyl("Plate zinc",0,.00155,0,r*1.43,.0016,16)
        cyl("Brushed",0,.002+r*.31,0,r,.64*r,6,b=.11*r)
        cyl("Iron",0,.002+r*.644,0,.455*r,.00028,6)


def ramp(s):
    # Sloped leading edges meeting a flat sole. Extrude with closed end faces.
    shape = V([[.126,.004],[.126,.039],[.138,.042],[.16,.042],[.245,.009],[.25,.004]])
    shape[:,0] *= s
    for i in range(len(shape)-1):
        a,h=shape[i]
        b,k=shape[i+1]
        sheet("Carriage",[0,(h+k)/2,(a+b)/2], X*1.36*s,[0,h-k,a-b],(16,1),
            offset=(.57,.4*i+s*.05))
    pitch = atan2(.033,.085)
    with pose((0,.0255,s*.2025),ry(0 if s>0 else pi)@rx(pitch)):
        box("Signal",0,-.00045,0,1.347,.003,.086,.001,step=.135)
        for x in [-.624,-.542,.542,.624]:
            bolt(x,.001,0,.008,x*31)
        for x in np.linspace(-.46,.46,25):
            box("Carriage",x,.0015,0,.018,.003,.069)
        for k in (-1,1):
            box("Tread pad",k*.324,.002,0,.282,.004,.077,.0015)
            for z in (-.024,0,.024):
                box("Iron",k*.324,.004,z,.265,.0025,.007)
        box("Carriage",0,.002,0,.321,.004,.072,.0015)
        plane("Flap warning",0,.0044,0,.30,.0575)


def casing(s,i):
    # Cast drive pod with a bolted service cap and a small prismatic reflector.
    with pose((s*.806,0,0)):
        box("Carriage",0,.018,0,.247,.033,.459,.012,off=(.25*i,.42))
        box("Signal",0,.046,0,.233,.05,.34,.019,off=(.23*i,.8*s))
        for a in [-1,1]:
            with pose((0,.030,a*.193),rx(a*.495)):
                box("Signal",0,0,0,.232,.029,.122,.009,off=(.19*i,.24*s))
                box("Iron",0,.014,0,.151,.006,.031,.002)
                box("Reflector",0,.017,0,.136,.004,.019)
                for k in range(-6,7):
                    box("Reflector",k*.01,.019,0,.002,.0014,.016,c=.58)
                for k in [-1,1]:
                    bolt(k*.092,.014,0,.008,k+a)
        box("Iron",0,.070,0,.195,.004,.268,.002)
        box("Signal",0,.073,0,.189,.006,.261,.003,off=(.42*s,.22*i))
        for a in [-1,1]:
            for b in [-1,1]:
                bolt(a*.074,.076,b*.105,.008,b*i)
        box("Iron",0,.077,-.013,.148,.004,.123,.002)
        plane(f"Bay {i}",0,.0793,-.013,.138,.112)
        for k in range(4):
            box("Carriage",0,.077,.062+.012*k,.093,.004,.006)
        # Shaft bushing facing inwards, end lock and retaining washer.
        with pose((s*.116,.037,.076),rz(-s*pi/2)):
            cyl("Iron",0,.0005,0,.027,.005,20)
            cyl("Brushed",0,.0035,0,.018,.004,20)
            cyl("Zinc",0,.006,0,.012,.003,6)


def blade(i):
    with node(f"Flap_{i}", PIN):
        # Folded tray and lower reinforcing ribs stay rigid with the leaf.
        box("Carriage",0,.001,-.11,1.30,.017,.190,.004,step=.115,off=(.313*i,.183*i))
        for x in [-.57,-.38,-.19,0,.19,.38,.57]:
            box("Brushed",x,-.009,-.114,.027,.007,.157,.002)
        box("Signal",0,.009,-.112,1.293,.005,.177,.002,step=.095,off=(.185*i,.82))
        # Reverse only the wear field on alternating bays. The tape chevrons
        # remain symmetric and the lettering lives on a separate ramp.
        with pose((0,.01165,-.108),ry(pi if i%2==0 else 0)):
            sheet("Stripes",[0,0,0],X*1.282,-Z*.162,(32,4),fit=True)
        box("Plate zinc",0,.008,-.202,1.298,.009,.016,.0025)
        box("Tread pad",0,.008,-.202,1.266,.019,.019,.005,step=.097)
        for x in (-.595,-.30,0,.30,.595):
            cyl("Iron",x,.012,-.174,.011,.0012,16)
            cyl("Brushed",x,.0129,-.174,.008,.0019,6)
        for x in [-.622,-.347,0,.347,.622]:
            box("Carriage",x,-.001,-.022,.067,.015,.042,.003)
            with pose((x,0,0),rz(pi/2)):
                cyl("Brushed",0,0,0,.019,.068,16,b=.001)
                for k in (-1,1):
                    cyl("Iron",0,k*.026,0,.0193,.003,16)


def unit_at(i,x):
    with node(f"Lock_{i}",(x,0,CENTRE_Z)):
        box("Tread pad",0,.003,.0,1.846,.006,.474,.002)
        box("Carriage",0,.009,0,1.411,.011,.337,.004,step=.087)
        for k in range(-6,7):
            box("Iron",k*.102,.014,-.013,.086,.005,.17)
        for s in (-1,1):
            ramp(s)
            casing(s,i)
            box("Iron",s*.67,.025,0,.026,.037,.255,.004)
            with pose((s*.674,PIN[1],PIN[2]),rz(pi/2)):
                cyl("Iron",0,0,0,.027,.031,20)
                cyl("Plate zinc",0,0,0,.022,.036,20)
        with pose(PIN,rz(pi/2)):
            cyl("Plate zinc",0,0,0,.0125,1.39,24)
            for x in (-.495,-.173,.173,.495):
                cyl("Carriage",0,x,0,.017,.191,16)
                for side in (-1,1):
                    cyl("Brass",0,x+.096*side,0,.0174,.004,16)
        blade(i)


def locks():
    coatings()
    for i,x in enumerate(BAYS,1):
        unit_at(i,x)
