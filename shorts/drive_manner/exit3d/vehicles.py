"""The two highway bodies receive a new cabin. The kei flatbed is built here."""
import assets
import fleet
from common import (S, V, np, X,Y,Z,box,beam,cyl,tube,torus,mat,pose,node,quad,surface,ell,
                    pi,rx,ry,rz,sin,cos,tau,rgb,pipe_arc)

# driver.glb's steering centre is [0,.814,.557] and its head at [0,1.169,.1].
# Keep actor mounting data in the GLB, not as independent camera constants.
models = {
    "sedan": ("mob1_sedan", "c1c7ce", "39404a", "655444", [-.404,.838,.558]),
    "compact": ("mob2_compact", "df6043", "383b49", "ac8260", [-.377,.884,.562]),
    "kei_truck": ("kei_truck", "eeeede", "535e65", "75828c", [-.333,1.076,1.169]),
}


def metadata(key):
    _,_,_,_,wheel=models[key]
    x,y,z=wheel
    return dict(steering_center=wheel,steering_radius=.167,steering_axis=[0,cos(1.276),sin(1.276)],
                driver_hip=[x,y-.265,z-.516],standin_origin=[x,y-.814,z-.557],
                eyes=[x,y+.366,z-.361],driver_side="right",seats=2 if key=="kei_truck" else 5,
                floor_y=y-.563,model=key)


def furnishings(key):
    _,colour,cloth,edge,_=models[key]
    pb=S.materials["Paint"]["pbrMetallicRoughness"]
    pb["baseColorFactor"]=[*rgb(colour),1]
    pb["metallicFactor"]=.63 if key=="sedan" else .29
    glass=S.materials["Window"]
    glass["pbrMetallicRoughness"].update(baseColorFactor=[*rgb("9fbac3"),.143], metallicFactor=.14)
    glass["extensions"]["KHR_materials_clearcoat"]["clearcoatFactor"]=.25
    S.materials["Tint"]["pbrMetallicRoughness"]["baseColorFactor"]=[*rgb("405661"),.44]
    mat("Twill",cloth,.85)
    mat("Piping",edge,.72)
    mat("Stitch","b8b19f",.81)
    mat("Ivory","c1bdb2",.87)
    mat("LCD","172435",.27,.13)
    mat("Notches","ecebdd",.36,.17,em="f0faff",glow=.4)
    mat("Dim","58c4de",.37,.19,em="65d9ed",glow=.7)
    mat("Needle","fc502d",.59,em="f2240e",glow=.44)
    mat("Clip","c32a20",.52)


def seat(x,y,z,w):
    # y is the driver's hip. Curved cushion, bolsters, twin headrest posts.
    with pose((x,y,z)):
        box("Gasket",0,-.203,.097,w-.093,.134,.431,.025)
        box("Twill",0,-.104,.101,w,.175,.487,.072)
        for k in [-1,1]:
            box("Twill",k*(w/2-.047),-.043,.105,.089,.094,.429,.038)
            tube("Piping",[(k*(w/2-.086),-.019,-.043),(k*(w/2-.086),-.018,.288)],.0034,5)
        with pose((0,.208,-.176),rx(-.146)):
            box("Twill",0,0,0,w,.598,.161,.071)
            box("Piping",0,.004,.073,w-.161,.439,.044,.02)
            for a in np.arange(-.186,.204,.054):
                box("Twill",0,a,.089,w-.195,.046,.029,.011)
            for k in [-1,1]:
                box("Twill",k*(w/2-.049),.002,.051,.099,.495,.16,.041)
                tube("Stitch",[(k*(w/2-.095),-.193,.094),(k*(w/2-.095),.195,.094)],.0023,5)
                cyl("Chrome",.063*k,.336,0,.008,.125,8)
                cyl("Gasket",.063*k,.296,0,.017,.019,9)
            box("Twill",0,.431,.024,.279,.212,.147,.059)
            box("Piping",0,.432,.087,.212,.146,.025,.011)
        side=-1 if x>0 else 1
        with pose(((w*.5+.024)*side,-.017,0),rx(.23)):
            box("Gasket",0,0,0,.055,.093,.07,.012)
            box("Clip",0,.043,0,.045,.019,.052,.004)


def instruments(x,y,z,width,roof,truck):
    # Right hand dashboard. Dial faces and trim stay independent of brake bulbs.
    with node("Dash",(x,y,z)):
        d=.118 if truck else .20
        box("Leather",-x,-.065,.239+d*.48,width*2,.219,d+.121,.043)
        box("Gasket",-x,.006,.229+d*.48,width*2-.065,.079,d+.093,.026)
        box("Barrel",-x,-.084,.172,width*2-.04,.009,.019,.003)
        box("Gasket",0,.092,.222,.427,.141,.169,.057)
        box("Intake",0,.088,.131,.393,.119,.016,.007)
        for dx in [-.097,.097]:
            for m,r in [("Alloy",.0525),("Dim",.048)]:
                pipe_arc(m,dx,.08,.119,r,-.61,3.751,.0017,26)
            for i,t in enumerate(np.linspace(-.61,3.75,19)):
                a=.032 if i%3==0 else .039
                beam("Notches",(dx+a*cos(t),.08+a*sin(t),.12),
                     (dx+.045*cos(t),.08+.045*sin(t),.12),.0018,.002)
            beam("Needle",(dx,.08,.113),(dx-.036,.099,.113),.003,.003)
        box("Gasket",-x,-.032,.147,.222,.157,.047,.016)
        box("LCD",-x,-.028,.12,.202,.119,.011,.005)
        for k in (-1,1):
            xx=-x+k*(width-.091)
            box("Barrel",xx,-.019,.163,.139,.123,.046,.008)
            box("Intake",xx,-.019,.136,.129,.105,.019,.006)
            for dy in range(-2,3): box("Leather",xx,-.016+.018*dy,.124,.118,.009,.018,.002)
            tube("Alloy",[(-x+k*.073,-.161,.164),(-x+k*.073,-.161,.119)],.022,16)
            tube("Gasket",[(k*.023,.014,.079),(k*.171,.049,.059)],[.012,.015],9)
        tube("Gasket",[(0,0,.016),(0,-.027,.258)],[.056,.079],14)
        # Rear-view mirror and mounting arm clear the driver's view.
        my=roof-y-.149
        tube("Gasket",[(-x,my+.094,.035),(-x,my,.011)],.012,7)
        with pose((-x,my,0),ry(.16)):
            box("Gasket",0,0,0,.219,.071,.046,.019)
            box("Gauge",0,0,-.023,.204,.058,.008,.004)
    with node("SteeringWheel",(x,y,z),rx(1.276)):
        torus("Gasket",0,0,0,.167,.0168,62,11)
        torus("Leather",0,0,0,.149,.0025,48,6)
        cyl("Leather",0,0,0,.066,.075,32,b=.012)
        for theta in (0,pi,pi*1.5):
            with pose(r=ry(theta)):
                box("Gasket",.105,0,0,.119,.036,.051,.014)
                box("Barrel",.098,-.018,0,.096,.01,.025,.004)
                if theta!=pi*1.5:
                    box("Intake",.083,-.021,0,.041,.012,.031,.005)
                    for k in [-1,1]:
                        box("Leather",.083+k*.009,-.027,0,.014,.006,.02,.002)


def cabin(key,w,h):
    furnishings(key)
    truck=key=="kei_truck"
    spec=metadata(key)
    x,y,z=spec["driver_hip"]
    floor=spec["floor_y"]
    depth=.988 if truck else 2.597
    with node("Trim"):
        box("Gasket",0,floor-.045,z+.209 if truck else -.095,2*w-.133,.09,depth)
        for s in [-1,1]:
            seat(s*x,y,z,.453 if truck else .494)
            dx=s*(w-.092)
            box("Twill",dx,y+.052,z+.229,.104,.491,.997,.046)
            box("Piping",dx-.051*s,y+.132,z+.208,.035,.137,.792,.015)
            box("Gasket",dx-.081*s,y+.017,z+.232,.118,.082,.543,.034)
            box("Barrel",dx-.083*s,y+.171,z+.389,.048,.037,.144,.013)
            for u in [-.057,0,.057]:
                box("Leather",dx-.105*s,y+.058,z+.337+u,.044,.014,.044,.006)
            box("Gasket",dx-.023*s,y+.525,z-.187,.06,.104,.069,.014)
            box("Alloy",dx-.061*s,y+.521,z-.171,.022,.039,.072,.005)
            if not truck:
                box("Twill",dx,y+.075,-.705,.103,.485,.935,.044)
                box("Piping",dx-.035*s,y+.162,-.668,.064,.123,.816,.021)
                box("Ivory",s*(w-.229),1.219,-.175,.052,.369,.104,.019)
                box("Ivory",s*.312,h-.068,.222,.387,.024,.15,.01)
                tube("Ivory",[(s*(w-.357),h-.063,p) for p in [-.61,-.425]],.016,8)
        if not truck:
            for s in (-1,1): seat(s*x,y-.02,-.921,.468)
            box("Twill",0,y+.2,-1.067,.361,.517,.144,.048)
            box("Twill",0,y-.089,-.88,.38,.161,.46,.041)
            box("Leather",0,.826,-1.335,2*w-.39,.105,.489,.039)
            box("Gasket",0,y-.062,.154,.229,.251,.927,.04)
            box("Twill",0,y+.055,-.036,.223,.133,.431,.036)
        tube("Gasket",[(0,floor+.093,z+.34),(0,y+.143,z+.303)],[.043,.014],9)
        ell("Leather",0,y+.143,z+.303,.038,.052,.044)
    instruments(*spec["steering_center"],w-.132,h,truck)


def passengers():
    # Bind the two extension points only for this build in this interpreter.
    original=fleet.cockpit,fleet.save
    try:
        for key in ["sedan","compact"]:
            def interior(w,top,a,b,low):
                cabin(key,w,top)
            def write(name,n,data):
                assets.save(models[key][0],{**data,**metadata(key)},32)
            fleet.cockpit,fleet.save=interior,write
            fleet.car(key)
    finally:
        fleet.cockpit,fleet.save=original


def chassis():
    with node("RunningGear"):
        for z in [-.977,1.032]:
            tube("Barrel",[(-.597,.251,z),(.597,.251,z)],.058,10)
            ell("Gasket",0,.254,z,.125,.123,.157,12,7)
        tube("Intake",[(0,.274,-.911),(0,.324,.944)],.043,9)
        box("Barrel",0,.396,.535,1.019,.297,.893,.068)
        for z in np.arange(-1.44,1.569,.405):
            box("Barrel",0,.536,z,1.237,.081,.08,.011)
        for s in [-1,1]:
            box("Gasket",s*.421,.441,-.014,.104,.155,3.109,.012)
            for z in [-.977,1.032]:
                box("Gasket",s*.604,.248,z-.345,.212,.36,.025,.011)
                for u in [.33,.21]:
                    tube("Intake",[(s*.447,.263+.054*t*t,z+t*u) for t in np.linspace(-1,1,9)],.013,6)
                tube("Barrel",[(s*.411,.312,z),(s*.556,.519,z+.104)],.027,9)
        box("Barrel",.492,.338,-.164,.328,.311,.701,.059)
        for z in [-.396,.059]: box("Gasket",.492,.341,z,.336,.323,.044,.017)
        box("Gasket",-.511,.361,-.176,.296,.269,.588,.028)
        box("Barrel",-.668,.366,-.176,.013,.218,.517,.005)
        for z in [-.373,-.188,-.003]: box("Intake",-.674,.354,z,.009,.055,.106)
        tube("Barrel",[(-.538,.313,-1.181),(-.49,.259,-1.399),(-.465,.243,-1.655)],.029,11)
        # Crescent front wings leave a cut-out round the wheel.
        for s in [-1,1]:
            for x0,x1,m,r in [(.422,.692,"Gasket",.305),(.69,.727,"Paint",.335)]:
                arc=np.linspace(0,pi,31)
                p=V([[(s*x,.273+r*sin(t),1.032+r*cos(t)) for t in arc] for x in [x0,x1]])
                surface(m,p,rev=s>0)
                if m=="Paint":
                    tube("Paint",p[-1],.016,8)
                    q=p[1].copy()
                    q[:,1]=.706
                    surface("Paint",[p[1],q])
            for z,d in [(.524,.371),(1.489,.233)]:
                box("Paint",s*.668,.483,z,.117,.414,d,.023)
    for z in [-.977,1.032]:
        for s in [-1,1]:
            fleet.wheel(s*.604,z,.261,.083,1,False,True)


def cab():
    with node("Cab"):
        # Front panel below the cowl, heel board and outer door stampings.
        box("Paint",0,.812,1.544,1.434,.477,.19,.065)
        box("Paint",0,.643,.99,1.396,.114,1.24,.045)
        box("Gasket",0,.563,1.519,1.179,.489,.121,.034)
        box("Paint",0,.406,1.547,1.452,.314,.25,.055)
        box("Gasket",0,.41,1.654,1.042,.198,.052,.026)
        for j in [-1,0,1]:
            box("Barrel",0,.398+j*.052,1.683,.918,.014,.023,.006)
        box("Gasket",0,.783,1.649,.747,.192,.038,.016)
        for i in range(3): box("Alloy",0,.72+i*.066,1.672,.721,.016,.018,.005)
        # Blank yellow plates, recessed screw heads and a two-piece air inlet.
        for s in [-1,1]:
            box("Paint",s*.685,.838,.94,.083,.434,1.205,.036)
            box("Gasket",s*.727,1.022,.924,.018,.043,1.16,.008)
            for z in [.406,1.393]:
                box("Gasket",s*.728,.823,z,.009,.389,.009,.003)
            box("Gasket",s*.731,.906,.582,.015,.064,.18,.007)
            box("Barrel",s*.741,.916,.582,.017,.02,.147,.006)
            box("Paint",s*.651,1.366,.395,.143,.817,.187,.035)
            beam("Paint",(s*.656,1.029,1.554),(s*.625,1.749,1.315),.099,.099,.021)
            beam("Gasket",(s*.651,1.045,1.484),(s*.628,1.681,1.277),.056,.048,.012)
            beam("Paint",(s*.625,1.726,.369),(s*.625,1.72,1.314),.083,.096,.018)
            # Continuous side glass, single skin. Rounded weather strip.
            p=V([(s*.699,1.04,.474),(s*.694,1.04,1.523),(s*.632,1.696,1.308),(s*.653,1.696,.474)])
            quad("Window",*p)
            tube("Gasket",np.vstack((p,p[:1])),.016,8)
            with pose((s*.532,.794,1.639),ry(.032*s)):
                box("Gasket",0,0,0,.314,.213,.071,.034)
                box("Alloy",0,.008,.037,.287,.182,.035,.017)
                box("Projector",-.028*s,.011,.057,.194,.141,.022,.011)
                box("Indicator",.103*s,.01,.054,.049,.151,.034,.013)
                box("Day running",-.026*s,.087,.062,.189,.009,.011)
                for i in range(-4,5):
                    box("Chrome",s*(-.032+i*.02),.005,.068,.003,.124,.003)
            box("Indicator",s*.726,.872,1.363,.012,.042,.101,.005)
            beam("Gasket",(s*.675,1.108,1.364),(s*.831,1.186,1.325),.051,.058,.011)
            with pose((s*.828,1.245,1.348),ry(-s*.17)):
                box("Gasket",0,0,0,.17,.219,.102,.047)
                box("Chrome",0,.002,-.048,.146,.193,.012,.006)
        # Rear window in the cab wall. Headboard has open slats.
        box("Paint",0,.822,.351,1.42,.613,.092,.033)
        box("Paint",0,1.652,.352,1.324,.195,.082,.03)
        for s in [-1,1]: box("Paint",s*.557,1.31,.335,.14,.551,.063,.012)
        box("Tint",0,1.335,.349,1.017,.458,.008)
        for y in [1.112,1.552]: box("Gasket",0,y,.333,1.062,.024,.028,.006)
        for x in [-.499,.499]: box("Gasket",x,1.33,.333,.024,.45,.028,.006)
        # Raked, convex windscreen and twin wipers.
        def windshield(u,t):
            return [u*(.667-.048*t),1.028+.682*t,1.557-.238*t+.051*(1-u*u)]
        pane=V([[windshield(u,t) for u in np.linspace(-1,1,21)] for t in np.linspace(0,1,8)])
        surface("Window",pane)
        for edge in [pane[0],pane[-1],pane[:,0],pane[:,-1]]: tube("Gasket",edge,.024,9)
        for i in [-.85,.035]:
            arm=V([windshield(i,.02),windshield(i+.399,.123)])+Z*.036
            tube("Gasket",arm,.011,8)
            blade=V([windshield(t,.116) for t in np.linspace(i-.025,i+.786,12)])+Z*.028
            tube("Gasket",blade,.012,7)
        box("Paint",0,1.773,.856,1.414,.111,1.141,.05)
        box("Ivory",0,1.717,.856,1.307,.03,1.05,.012)
        for x in [-.656,.656]:
            box("Paint",x,1.817,.864,.036,.041,1.079,.014)
        for i in range(-2,3): box("Paint",i*.209,1.82,.794,.108,.028,.791,.012)


def deck():
    with node("FlatBed"):
        box("Paint",0,.647,-.672,1.464,.107,1.969,.016)
        for i in range(-6,7):
            box("Paint",i*.102,.705,-.671,.051,.014,1.779,.005)
        # Fold-down pressed side gates, rope hooks, latches and galvanized hinge pins.
        for s in [-1,1]:
            x=s*.711
            box("Paint",x,.856,-.661,.039,.328,1.913,.011)
            for y in [.728,.879,1.011]:
                box("Paint",x,y,-.663,.059,.047,1.928,.012)
            for z in np.linspace(-1.512,.176,4):
                box("Paint",x,.855,z,.058,.29,.056,.007)
                box("Paint",x,.685,z,.049,.098,.067,.01)
                tube("Barrel",[(s*.739,.671,z-.06),(s*.739,.671,z+.06)],.014,9)
                tube("Alloy",[(x,.665,z-.129),(x,.589,z-.129),(x+s*.025,.576,z-.129)],.007,6)
            for z in [-1.56,.207]:
                box("Barrel",s*.742,.971,z,.016,.075,.047,.006)
                box("Alloy",s*.752,.942,z,.01,.097,.023,.004)
            # Open headboard protects the cabin behind the bench.
            box("Paint",s*.678,1.239,.269,.064,1.063,.049,.009)
            for y in [1.215,1.407,1.597]:
                box("Gasket",s*.674,y,.244,.066,.062,.04,.008)
        for y in [1.056,1.248,1.497,1.74]:
            box("Paint",0,y,.258,1.389,.043,.044,.007)
        for z in [.253,-1.639]:
            box("Paint",0,.86,z,1.424,.334,.047,.014)
            for y in [.721,.856,1.013]:
                box("Paint",0,y,z,1.446,.042,.068,.007)
        box("Gasket",0,.498,-1.54,1.368,.201,.101,.016)
        for s in [-1,1]:
            box("Paint",s*.541,.873,-1.654,.065,.269,.047,.008)
            tube("Barrel",[(s*.387,.684,-1.665),(s*.514,.684,-1.665)],.018,10)
            box("Stop",s*.459,.513,-1.606,.324,.147,.053,.018)
            box("Brake strip",s*.436,.528,-1.634,.17,.056,.01,.004)
            box("Indicator",s*.604,.514,-1.637,.091,.139,.017,.008)
            box("Alloy",s*.191,.363,-1.563,.092,.046,.181,.009)
        box("Stop",0,1.69,.274,.31,.052,.041,.009)
        box("Brake strip",0,1.69,.251,.261,.029,.007)
    mat("Blank","ffd044",.38,.06)
    with node("Plates"):
        for s in [-1,1]:
            with pose((0,.432 if s<0 else .404,s*(1.616 if s<0 else 1.689)),ry(0 if s>0 else pi)):
                box("Gasket",0,0,0,.343,.179,.019,.009)
                box("Blank",0,0,.01,.323,.161,.009,.004)
                for x in [-.107,.107]:tube("Alloy",[(x,.054,.012),(x,.054,.018)],.006,8)


def flatbed():
    key="kei_truck"
    fleet.materials(models[key][1],False)
    cabin(key,.737,1.817)
    chassis()
    cab()
    deck()
    assets.save(key,dict(**metadata(key),size=[1.475,1.837,3.39],radius=.261,axles=[-.977,1.032],
                         deck=[1.385,1.87],sides=.328),36)


if __name__=="__main__":
    passengers()
    flatbed()
