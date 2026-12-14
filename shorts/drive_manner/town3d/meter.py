"""Parking signs, marker plates and an outdoor cash terminal with an independent LCD."""

from mesh import *
from finish import BAYS
from flap import bolt

METER = (-8.66,0,6.61)
YAW = .31
LCD = (0,1.365,.2595)
TARIFF = (0,2.55,-.31)
RULES = (1.54,.114,1.08)
RULE_FACE = (0,1.432,.077)
TAG = (0,.464,1.619)
FACE_W = 1.066


def fixtures():
    mat("Park green","065054",.372,.15,coat=.34)
    mat("Park yellow","ffbe17",.38,.19,coat=.22)
    mat("Cabinet","e6e4da",.423,.2,nor="Lime / normal",tile=.28,strength=.112,coat=.17)
    mat("Recess","0b1415",.7)
    mat("Button","f0f1e8",.32,.12,coat=.33)
    mat("Indicator green","3ed7a0",.24,em="34ffc6",glow=1.72)
    mat("Tariff light","f8faf5",.33,em="ffeaca",glow=.43)
    mat("Key rim","272e31",.41,.43)


def screw(x,y,z,r=.005):
    with pose((x,y,z),rx(pi/2)@ry((x+y)*28)):
        cyl("Iron",0,0,0,r*1.11,.0007,14)
        cyl("Brushed",0,.0006,0,r,.0016,14)
        for a in (0,pi/2):
            with pose(r=ry(a)):
                box("Key rim",0,.00143,0,r*1.16,.0001,r*.26)


def rules():
    with node("Rule_sign",RULES):
        for dx in [-.357,.357]:
            box("Cement",dx,.055,0,.225,.11,.251,.009)
            box("Zinc",dx,.118,0,.173,.012,.164,.002)
            for s in [-1,1]:
                bolt(dx+.056*s,.124,.051,.008)
            cyl("Zinc",dx,1.094,0,.026,2.04,20)
            cyl("Iron",dx,.195,0,.033,.146,18)
            cyl("Brushed",dx,.265,0,.034,.011,18)
            for h in [.85,1.48,2.039]:
                cyl("Brushed",dx,h,0,.035,.039,16)
        for h in [.85,1.48,2.039]:
            box("Zinc",0,h,.033,1.03,.035,.026,.004)
        x,h,z=RULE_FACE
        w=FACE_W
        height=w*2048/1440
        box("Park green",0,h,.059,w+.047,height+.047,.033,.009,step=.16)
        box("Brushed",0,h,.073,w+.013,height+.013,.0065,.002)
        panel("Parking rule",0,h,z,w,height)
        for i in (-1,1):
            for j in (-1,1):
                screw(.51*i,h+.734*j,z,.008)


def tags():
    for i,x in enumerate(BAYS,1):
        with node(f"Bay_tag_{i}", (x,TAG[1],TAG[2])):
            box("Brushed",0,-.344,-.037,.149,.012,.111,.003)
            for s in (-1,1):
                bolt(.054*s,-.338,-.034,.008,s*i)
            cyl("Zinc",0,-.147,-.037,.021,.397,16)
            cyl("Park green",0,-.302,-.037,.026,.068,16)
            box("Brushed",0,0,-.013,.339,.278,.024,.006)
            panel(f"Bay {i}",0,0,0,.332,.27)
            for k in (-1,1):
                screw(k*.14,0,0,.005)


def beacon():
    with node("Tariff_sign",TARIFF):
        for s in (-1,1):
            x=.423*s
            box("Brushed",x,-1.413,-.105,.058,2.05,.06,.003)
            box("Zinc",x,-2.403,-.105,.131,.022,.144,.003)
            for a in (-1,1):
                bolt(x+.046*a,-2.392,-.084,.008)
            box("Park green",x,-2.291,-.105,.068,.21,.068,.005)
        for y in (-.472,.472):
            box("Brushed",0,y,-.109,1.375,.055,.058,.004)
        box("Park green",0,0,-.017,1.478,1.198,.136,.018,step=.16)
        box("Brushed",0,0,.044,1.439,1.158,.026,.006)
        panel("Parking tariff",0,0,.058,1.41,1.128)
        box("Park green",0,.606,0,1.507,.033,.203,.009)
        for k in (-1,1):
            for j in (-1,1):
                screw(k*.686,j*.546,.058,.008)


def housing():
    # Plinth, rear cable, two steel guards and rain-shedding hood.
    box("Cement",0,.065,-.094,1.21,.134,.883,.021,step=.14)
    for s in [-1,1]:
        x=s*.536
        with pose((x,0,.205)):
            cyl("Iron",0,.145,0,.063,.029,20)
            cyl("Park yellow",0,.489,0,.048,.678,24,b=.012)
            cyl("Brushed",0,.824,0,.049,.021,24,b=.006)
            for h in (.689,.756):
                cyl("Rail",0,h,0,.0486,.038,24)
            for a in range(4):
                bolt(.049*cos(a*pi/2),.16,.049*sin(a*pi/2),.008)
        tube("Iron",[(.195*s,.15,-.309),(.195*s,.3,-.309),(.195*s,.355,-.29),
                     (.195*s,.371,-.258),(.195*s,.371,-.206)],.018,12)
    box("Iron",0,.149,0,.661,.035,.508,.008)
    box("Park green",0,.236,0,.595,.147,.432,.009)
    for x in [-.307,.307]:
        for z in [-.218,.218]:
            bolt(x,.167,z,.012,x+z)
    box("Cabinet",0,1.02,0,.613,1.456,.446,.017,step=.119)
    box("Park green",0,1.616,0,.622,.234,.456,.014,step=.083)
    box("Park yellow",0,1.536,0,.625,.024,.459,.004)
    box("Park green",0,1.754,.059,.736,.073,.648,.019,step=.12)
    box("Park yellow",0,1.732,.066,.739,.017,.645,.006)
    box("Key rim",0,1.708,.243,.679,.026,.241,.01)
    box("Brushed",0,1.695,.323,.482,.016,.04,.006)
    box("Tariff light",0,1.688,.326,.453,.011,.027,.004)
    for s in (-1,1):
        x=s*.311
        box("Park green",x,1.626,.185,.028,.173,.296,.011)
        beam("Park green",(x,1.674,.356),(x,1.475,.213),.032,.046,.007)
        for k in range(2):
            y=.415+.84*k
            for j in range(10):
                box("Key rim",s*.306,y+j*.016,-.019,.003,.005,.198)
                box("Cabinet",s*.307,y+.005+j*.016,-.019,.009,.009,.205,.003)
        for h in [.399,.79,1.385]:
            cyl("Brushed",s*.293,h,-.222,.011,.073,14)
    box("Recess",0,1.627,.228,.542,.124,.014,.004)
    panel("Meter header",0,1.627,.2354,.527,.1054)
    for s in (-1,1):
        screw(.253*s,1.627,.2355)
    box("Recess",0,.463,.22,.568,.325,.017,.007)
    box("Cabinet",0,.461,.231,.56,.312,.014,.006,step=.093)
    panel("Meter name",0,.503,.2384,.377,.058)
    for x in np.linspace(-.16,.16,23):
        box("Iron",x,.377,.238,.006,.039,.002)
    # Gasket and fascia, with a separate keyed lower service door.
    box("Recess",0,1.073,.222,.571,.884,.018,.007,step=.09)
    box("Brushed",0,1.074,.231,.562,.875,.012,.005,step=.075)
    for s in (-1,1):
        for y in [.659,1.088,1.488]:
            screw(.262*s,y,.237,.006)
        for h in [.524,.847,1.365]:
            if s<0:
                cyl("Brushed",s*.285,h,.233,.01,.075,16)
                cyl("Iron",s*.285,h,.233,.0105,.003,16)
    for h in [.471,1.227]:
        with pose((.245,h,.238),rx(pi/2)):
            cyl("Key rim",0,0,0,.019,.006,24)
            cyl("Brushed",0,.003,0,.015,.005,24,b=.001)
            box("Recess",0,.0057,0,.003,.001,.016)


def keypad():
    x=-.123
    box("Key rim",x,1.013,.241,.21,.235,.012,.005)
    box("Cabinet",x,1.013,.248,.203,.228,.008,.003)
    panel("Meter Number",x,1.164,.238,.153,.032)
    for j in range(4):
        for k in range(3):
            cx,cy=x+.064*(k-1),1.013+.054*(1.5-j)
            name=["Button","Button","Button"] if j<3 else ["Paint","Button","Park green"]
            box("Key rim",cx,cy,.253,.061,.051,.009,.004)
            box(name[k],cx,cy,.260,.055,.046,.016,.005,c="c64b22" if j==3 and k==0 else 1)
            a,b=(k+.025)/3,(j+.025)/4
            e,f=(k+.975)/3,(j+.975)/4
            panel("Meter keys",cx,cy,.26825,.045,.036,uv=((a,f),(e,f),(e,b),(a,b)))
    # Tactile dot on 5.
    ell("Brushed",x,1.056,.2685,.002,.002,.0015,10,5)
    for row in range(5):
        for k in range(11):
            with pose((-.245,row*.009+1.31+k*.0001,.2374),rx(pi/2)):
                cyl("Recess",k*.0048-.0235,0,0,.0017,.001,8)


def slot(x,y,w,h,z,light=False):
    box("Recess",x,y,z+.003,w,h,.01,.004)
    box("Key rim",x,y,z+.012,w-.006,h-.004,.018,.006)
    box("Recess",x,y,z+.021,w-.019,h*.39,.002)
    for s in (-1,1):
        box("Brushed",x,y+s*h*.236,z+.026,w-.017,.006,.011,.002)
    box("Key rim",x,y-h*.435,z+.035,w-.012,.01,.042,.004)
    if light:
        box("Indicator green",x,y+h*.414,z+.022,w-.032,.003,.003)


def operating_panel():
    box("Recess",0,1.366,.242,.44,.222,.016,.006)
    box("Key rim",0,1.366,.250,.434,.215,.017,.008,step=.07)
    with node("Meter_screen",LCD):
        panel("Meter LCD",0,0,0,.403,.186)
    box("Key rim",0,1.482,.258,.454,.015,.056,.005)
    for s in (-1,1):
        box("Key rim",s*.220,1.398,.255,.012,.166,.028,.004)
    panel("Meter Exit",0,1.217,.238,.308,.041)
    keypad()
    # Coin mouth with stepped die-cast cheeks, indicator, and return lever.
    panel("Meter Coin",.102,1.164,.238,.118,.031)
    box("Key rim",.07,1.073,.243,.115,.122,.015,.006)
    box("Brushed",.07,1.073,.256,.105,.111,.016,.006)
    with pose((.07,1.076,.267),rx(pi/2)):
        cyl("Iron",0,0,0,.042,.012,36,b=.003)
        cyl("Brushed",0,.006,0,.037,.008,36,b=.002)
        box("Recess",0,.0101,0,.008,.003,.044,.001)
        for s in (-1,1):
            box("Plate zinc",s*.007,.012,0,.004,.008,.048,.001)
    with pose((.188,1.069,.247),rx(pi/2)):
        cyl("Key rim",0,0,0,.04,.019,26,b=.003)
        cyl("Park yellow",0,.014,0,.032,.02,26,b=.003)
        box("Signal",0,.026,0,.012,.017,.057,.004)
    box("Indicator green",.188,1.125,.24,.046,.006,.005,.002)
    panel("Meter Cash",.119,.995,.238,.22,.031)
    panel("Meter Bills",.121,.952,.238,.178,.032)
    slot(.121,.89,.208,.072,.238,True)
    box("Iron",0,.831,.238,.53,.002,.001)
    panel("Meter Receipt",-.123,.798,.238,.152,.032)
    slot(-.123,.727,.20,.056,.238)
    panel("Meter Change",.122,.798,.238,.152,.032)
    box("Key rim",.123,.717,.25,.224,.111,.028,.01)
    box("Recess",.123,.72,.265,.196,.075,.004,.002)
    for s in (-1,1):
        box("Brushed",.123+.099*s,.71,.276,.008,.072,.04,.003)
    box("Brushed",.123,.685,.281,.192,.007,.047,.003)
    box("Key rim",.123,.693,.302,.21,.029,.012,.004)
    box("Park yellow",.123,.706,.303,.204,.006,.012,.002)
    box("Iron",.123,.752,.278,.211,.019,.031,.004)


def install():
    fixtures()
    rules()
    tags()
    with node("Pay_station",METER,ry(YAW)):
        beacon()
        housing()
        operating_panel()
