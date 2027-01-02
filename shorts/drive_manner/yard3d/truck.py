"""DM-026 four-axle box truck. Metres, cab faces +Z, driver on -X."""
from build import *

B,F,K,M,H,G,E="Body","Seal","Graphite","Machine","Chrome","Enamel","Piano"
HIP=[-.625,1.68,4.745]
SW=[-.625,2.04,5.205]
ANGLE=1.06
AXIS=[0,-sin(ANGLE),cos(ANGLE)]
AXLES=[4.64,2.68,-2.86,-4.22]
R=.486
def palette():
    start()
    for m,col,rough,metal in [
        (B,"146894",.31,.32),(F,"111820",.53,.05),(M,"bcc6ce",.29,.81),(H,"ecf2f9",.13,1),
        (E,"101822",.21,.34),("Mirror","b6c6cd",.08,1),("Sidewall","282a2d",.58,.04),
        ("Tread","24272a",.81,0),("Garnet","98031a",.19,.32),("Crystal","b0ccdc",.16,.51),
        ("Panel","e0e6e9",.44,.29),("Satin","84909a",.32,.6),("Amber","ff8811",.24,.28)]:
        mat(m,col,rough,metal)
    mat("Glass","163139",.07,.09,alpha=.19,both=True,ao=0)
    mat("Windshield","122f39",.08,.08,alpha=.16,both=True,ao=0)
    mat("Projector","cdf1ff",.12,.33,em="d5f4ff",glow=.43)
    mat("Folds","ffffff",.93,both=True,cast=False,ao=0)
    im=Image.new("RGB",(1536,256),"#125376")
    d=ImageDraw.Draw(im)
    d.rectangle((0,233,1535,255),"#43c5c6")
    for j in range(4):
        d.polygon([(155+j*64,38),(203+j*64,38),(113+j*64,193),(65+j*64,193)],["#3aacb5","#74dacd","#ffb82f","white"][j])
    d.text((915,105),"ま る た 運 輸","white",font(169,"Black"),anchor="mm")
    ink("Livery",im.resize((768,128)) if far else im,rough=.39)
    im=Image.new("RGB",(396,198),"#085443")
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((5,5,390,192),12,outline="#fbefd7",width=4)
    d.text((198,36),"貨 物   1 0 0","white",font(43),anchor="mm")
    d.text((195,113),"い ２６-１８","white",font(82),anchor="mm")
    ink("Number",im)
    if not far: rest_card()

def rest_card():
    # Irregular broad pen strokes and a red underline on warm stock.
    im=Image.new("RGB",(1200,730),"#fff5d7")
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((15,16,1184,711),37,outline="#173750",width=10)
    for y in range(125,700,84):d.line((48,y,1152,y),fill="#e3d9bc",width=2)
    d.line([(134,393),(416,381),(966,383),(1074,379)],"#da4b30",13)
    strokes={
    '休':[[33,5,24,23,5,49],[21,34,20,94],[35,34,90,29],[62,5,61,96],[57,34,46,58,28,78],[64,33,76,53,94,75]],
    '息':[[51,3,41,14],[25,16,25,58],[25,16,77,14,76,55,25,57],[26,30,70,28],[26,43,73,41],[17,68,8,87],[34,66,32,83,37,90,64,91,74,88,76,79],[51,64,60,74],[80,64,94,80]],
    '中':[[12,26,14,65],[13,28,88,24,85,60,14,62],[49,4,50,96]],
    '夕':[[44,5,32,26,8,47],[37,20,84,17,76,39,59,63,41,78,11,94],[31,42,53,58]],
    '方':[[43,6,52,19],[6,32,95,27],[43,33,39,54,29,76,10,95],[42,50,77,47,72,79,66,92,54,87]],
    '6':[[73,10,59,6,41,10,28,27,20,53,23,79,33,90,49,94,67,89,78,76,77,58,67,47,50,44,34,49,23,61]],
    '時':[[8,17,9,78],[9,18,33,16,32,70,10,72],[10,46,30,44],[45,22,86,19],[65,5,65,38],[40,40,94,37],[42,59,94,55],[79,43,79,89,74,94,65,91],[49,69,57,79]],
    'ま':[[12,24,82,20],[18,45,74,42],[50,6,54,69,52,82,45,90,29,90,19,84,20,75,30,70,47,70,68,76,88,88]],
    'で':[[5,29,33,24,83,16,66,24,48,40,40,58,43,74,57,85,78,89],[74,36,82,49],[87,31,95,42]]}
    rng=Random(326)
    for word,y,a,step,size in [('休息中',65,108,341,310),('夕方6時まで',450,51,183,173)]:
        for j,ch in enumerate(word):
            col="#ce3826" if ch in "6時" else "#162d46"
            yy=y+rng.uniform(-9,10)
            for line in strokes[ch]:
                pts=[(int(a+j*step+(x-v*.06+4)*size/100),int(yy+v*size/100)) for x,v in zip(line[::2],line[1::2])]
                w=int(size*rng.uniform(.065,.085))
                d.line(pts,col,w,joint="curve")
                for x,v in (pts[0],pts[-1]):d.ellipse((x-w//2,v-w//2,x+w//2,v+w//2),col)
    ink("Notice",im,em="fff2cf",glow=.24,ao=0)

def wheel():
    n=24 if far else 64
    with pose(r=rz(-pi/2)):
        lathe("Rubber",0,0,0,[(.273,-.143),(.425,-.143),(.468,-.131),(R,-.104),(R,.104),(.476,.122),(.454,.137),(.404,.145),(.297,.144),(.271,.13),(.273,-.143)],n)
        if not far:
            for k in range(5):
                y=(k-2)*.042
                lathe("Tread",0,0,0,[(.481,y-.021),(.486,y-.017),(.486,y+.017),(.481,y+.021)],n)
            for k in range(52):
                with pose(r=ry(k*tau/52)):
                    for side in (-1,1):
                        with pose((0,side*.122,.477),rz(side*.34)):
                            box("Sidewall",0,0,0,.046,.039,.012)
            for r in (.32,.335,.413,.444):torus("Sidewall",0,.143,0,r,.003,n,5)
        lathe(M,0,0,0,[(0,-.12),(.283,-.12),(.288,.145),(.28,.15),(.268,.147),(.255,.11),(.222,.072),(.175,.075),(.151,.12),(0,.12)],n)
        cyl(H,0,.14,0,.088,.059,n,b=.008)
        torus(H,0,.145,0,.28,.008,n,5)
        for i in range(10):
            with pose(r=ry(i*tau/10)):
                cyl(F,0,.084,.207,.032,.01,10)
                cyl(H,0,.131,.119,.014,.041,6)
                if not far:
                    torus("Satin",0,.088,.207,.033,.004,16,5)
                    cyl("Satin",0,.121,.119,.022,.012,10)
        if not far:
            cyl(K,0,.171,0,.052,.007,28)
            cyl(M,0,.177,0,.035,.007,24)
            for i in range(38):
                with pose(r=ry(i*.035-.7)):box("Sidewall",0,.146,.38,.009,.003,.032 if i%4 else .019)

def chassis():
    positions=[(s*1.055,R,z,0 if s==1 else pi) for z in AXLES for s in [1,-1]]
    instances("Wheel",positions,wheel)
    extras['Car']=dict(size_m=[2.5,3.7,12],wheels=dict(radius=R,centers={str(i):[x,y,z] for i,(x,y,z,a) in enumerate(positions)}))
    with node('Chassis'):
        for z in AXLES:
            tube(K,[(-1,R,z),(1,R,z)],.097)
            ell(F,0,R,z,.235,.19,.17)
            for s in (-1,1):
                if z<0:
                    with pose((s*.737,R,z),rz(pi/2)):
                        cyl("Rubber",0,0,0,R,.286,24,b=.022 if not far else 0)
                a=np.linspace(-.27,pi+.27,17 if far else 39)
                p=np.stack([a*0,R+.54*np.sin(a),z+.54*np.cos(a)],1)
                surface(F,np.stack([p+[s*.67,0,0],p+[s*1.19,0,0]]),rev=s<0)
                tube(B if z>4 else K,p+[s*1.186,0,0],.039,6)
                box("Rubber",s*.99,.375,z-.535,.4,.46,.029)
        for s in [-1,1]:
            box(K,s*.474,.802,-.064,.158,.362,11.52,.017)
            box("Satin",s*.857,.642,-.85,.594,.656,2.16,.09)
            for z in [-1.55,-.15]:
                box(K,s*.857,.65,z,.605,.66,.081,.026)
            box(K,s*.84,.65,1.09,.56,.614,1.38,.05)
            for y in [.469,.748]:
                box(M,s*1.201,y,0,.076,.103,4.268,.016)
                for z in [-1.97,0,1.97]:
                    box("Amber",s*1.242,y,z,.009,.066,.179)
            for z in [-1.75,1.75]:
                box(K,s*1.147,.77,z,.056,.723,.082)
            box(K,s*.87,.661,3.669,.485,.749,.78,.05)
            for y in [.317,.654,.993]:
                box(M,s*1.048,y,3.685,.32,.066,.726,.018)
                if not far:
                    for j in range(11):box(F,s*1.132,y+.031,3.39+j*.059,.135,.01,.024)
            box(B,s*.833,.732,5.596,.632,.93,.579,.084)
        box(F,0,.8,5.59,1.2,.784,.63)
        box(K,0,.515,-5.727,2.32,.174,.185,.026)
        for x in [-.7,.7]:box(K,x,.75,-5.602,.12,.69,.19)
        for z in np.arange(-5.68,3.31,.499 if not far else 1.25):
            box("Satin",0,1.043,z,2.393,.11,.079)

def freight():
    with node("Box"):
        box("Panel",0,2.39,-1.267,2.464,2.54,9.17,.036)
        for s in (-1,1):
            for y in [1.16,3.637]:
                box(M,1.21*s,y,-1.272,.08,.126,9.242,.013)
                box(H,1.248*s,y+.031,-1.272,.003,.018,9.203)
            for z in [-5.817,3.282]:
                box("Satin",1.207*s,2.403,z,.084,2.5,.115,.013)
            with pose((s*1.234,2.492,-1.264),ry(s*pi/2)):
                panel("Livery",0,0,0,8.988,.758)
            for i in range(8):
                z=-5.23+i*1.128
                box("Amber",s*1.224,1.066,z,.047,.066,.138,.01 if not far else 0)
                if not far:
                    for y in [1.133,3.61]:
                        with pose((1.249*s,y,z),rz(pi/2)):cyl(M,0,0,0,.016,.002,8)
                    box("Satin",s*1.238,1.325,z,.023,.115,.107,.008)
            if not far:
                for j in range(8):
                    box("Panel",s*(.09+j*.138),3.665,-1.251,.082,.023,8.679,.009,c=.92)
        with pose((0,0,-5.86),ry(pi)):
            box(F,0,2.37,0,2.469,2.554,.053)
            for s in (-1,1):
                box("Panel",s*.608,2.388,.027,1.166,2.399,.042,.013)
                for x in [.222,.892]:
                    cyl(M,s*x,2.38,.085,.024,2.45,10)
                    box(K,s*x,1.848,.06,.101,.253,.049)
                    box(H,s*(x+.088),1.828,.121,.247,.038,.038,.01)
                    for y in [1.27,2.221,3.49]:box("Satin",s*x,y,.086,.094,.063,.072)
                for y in [1.418,2.48,3.324]:
                    box(M,s*1.104,y,.064,.234,.076,.019)
                    cyl(H,s*1.185,y,.084,.026,.134,10)
                box("Amber",s*.59,1.499,.053,.438,.153,.009)
                for j in [-1,0,1]:
                    with pose((s*.59+j*.135,1.5,.06),rz(.534)):box("Garnet",0,0,0,.054,.155,.005)
                box(F,s*.872,.884,-.051,.68,.26,.188,.034)
                for j,m in enumerate(["Crystal","Garnet","Amber"]):box(m,s*(.674+.202*j),.892,.051,.186,.168,.054,.02)
                box("Garnet",s*.85,.522,-.032,.415,.081,.014)
            panel("Number",0,.865,.056,.42,.211)
            box(F,0,.86,.009,.46,.25,.087,.014)

def face(m,y,z,w,h,d,cut,c=1):
    # Chamfered shield with an inset top and a rolled lip.
    a,b=w/2,h/2
    p=V([(-a+cut,-b),(a-cut,-b),(a,-b+cut),(a,b-.026),(a-.036,b),(-a+.036,b),(-a,b-.026),(-a,-b+cut)])
    p=np.c_[p,np.zeros(len(p))]
    q=p*[.987,.976,1]+Z*d
    for j in range(8):quad(m,p[j]+[0,y,z],p[(j+1)%8]+[0,y,z],q[(j+1)%8]+[0,y,z],q[j]+[0,y,z],c)
    add(m,q+[0,y,z],Z,[[0,i,i+1] for i in range(1,7)],c=c)

def grille():
    box(B,0,.644,5.766,2.323,.711,.347,.095)
    box(K,0,.293,5.742,2.221,.084,.364,.037)
    box(F,0,1.004,5.75,2.28,.05,.342,.014)
    face(H,1.172,5.914,1.628,1.166,.036,.226)
    face(E,1.176,5.946,1.544,1.088,.014,.216)
    for j in range(6):
        y=.795+.157*j
        w=1.291 if not j else 1.476
        if not far:
            for k in [-1,1]:box(K,0,y+.042*k,5.962,w,.011,.009)
        face(M,y,5.961,w,.097,.023,.031)
        box(H,0,y+.034,5.981,w-.074,.019,.026,.007)
    face(F,.474,5.932,1.243,.255,.022,.079)
    box(K,0,.716,5.968,.488,.258,.036,.014)
    panel("Number",0,.718,5.989,.422,.212)
    for s in [-1,1]:
        for j in range(3):
            box(K,s*(.358+j*.077),.47,5.957,.017,.206,.015)
        x=s*.921
        box(E,x,.685,5.901,.421,.585,.132,.057)
        box(H,x,.695,5.948,.382,.492,.068,.035)
        box(K,x,.702,5.963,.345,.413,.043,.019)
        for j in [-1,1]:
            disc("Crystal",x+j*.079,.754,5.98,.075,.024,n=16)
            disc(E,x+j*.079,.754,5.993,.056,.004,n=16)
            disc("Projector",x+j*.079,.754,5.997,.04,.006,n=20)
            if not far:ring(H,x+j*.079,.754,5.996,.058,.004,n=24)
        for y,w,m in [(.894,.319,"Amber"),(.612,.312,"Projector"),(.547,.26,"Crystal")]:
            box(m,x,y,5.985,w,.045,.025,.009)
        box(B,s*.984,1.431,5.762,.389,.797,.334,.091)
        box(E,s*.973,1.39,5.923,.211,.478,.031,.015)
        for j in range(4):box(K,s*.973,1.24+.094*j,5.944,.193,.046,.024,.008)
        box("Amber",s*1.15,.913,5.682,.025,.071,.236,.011)
        box("Projector",s*.984,.377,5.932,.205,.039,.021,.009)
    # Angular center ornament
    face(B,1.556,5.975,.344,.186,.018,.07)
    for s in [-1,1]:beam(H,(0,1.521,5.993),(s*.105,1.594,5.993),.021,.013,.004)

def glazing():
    # Curved screen seats in the sloping front pillars.
    def front(x,y):return 5.949-.133*(y-1.948)-.084*(x/1.08)**4
    x,y=np.meshgrid(np.linspace(-1.074,1.074,31),np.linspace(1.95,3.001,6))
    surface("Windshield",np.stack([x,y,front(x,y)],2))
    for yy in [1.963,2.983]:
        tube(F,[(xx,yy,front(xx,yy)) for xx in x[0]],.034)
    box(B,0,1.883,5.739,2.261,.201,.416,.077)
    box(E,0,1.901,5.925,2.122,.11,.06,.028)
    for a in [-.698,-.005,.683]:
        pts=[(a+i,2.053+i*.091,front(a+i,2.053+i*.091)+.022) for i in np.linspace(-.31,.31,9)]
        tube(F,pts,.014,6)
        beam(K,(a-.225,1.911,5.975),pts[4],.026,.021,.004)
    for s in [-1,1]:
        x=s*1.122
        box(B,x*.99,2.451,3.886,.129,1.262,.911,.054)
        box(B,x*.983,1.501,4.68,.169,.924,2.497,.064)
        box(B,x*.985,1.757,5.019,.152,.393,1.535,.047)
        panel_side=[(x,1.953,4.346),(x,1.953,5.706),(x,3,5.563),(x,3,4.346)]
        quad("Glass",*(panel_side if s==-1 else panel_side[::-1]))
        tube(F,panel_side+panel_side[:1],.033,8)
        tube(F,[(1.064*s,y,front(1.064,y)) for y in [1.957,3]],.042)
        beam(B,(1.09*s,1.913,5.765),(1.09*s,3.052,5.617),.171,.221,.053)
        box(B,1.113*s,2.968,4.777,.133,.127,1.918,.047)
        box(K,1.139*s,2.472,4.343,.068,1.126,.085,.023)
        # Door reveal, waist rail, handle and latch.
        for z in [4.238,5.69]:
            box(F,s*1.191,1.5,z,.009,.732,.014)
        box(F,s*1.191,1.144,4.965,.008,.016,1.459)
        box(B,s*1.193,1.385,4.977,.019,.047,1.403,.009)
        box(E,s*1.191,1.731,4.496,.054,.133,.286,.027)
        box(M,s*1.219,1.747,4.497,.031,.046,.237,.012)
        box(F,s*1.179,2.405,4.234,.005,1.112,.015)
        for i in range(5):
            box(K,s*1.179,2.156+i*.094,3.743,.012,.05,.362,.005)
        # Compact forward-mounted double mirrors within the box width.
        tube(K,[(s*1.072,2.906,5.667),(s*1.211,2.947,5.688),(s*1.216,2.851,5.709),(s*1.216,2.012,5.767),(s*1.122,1.923,5.724)],.026)
        for h,l in [(2.552,.474),(2.169,.223)]:
            with pose((s*1.167,h,5.735),ry(-s*.23)):
                box(E,0,0,0,.133,l,.131,.051)
                box("Mirror",0,0,-.063,.111,l-.048,.012,.005)
                box(K,0,.012,.056,.122,l-.069,.019,.008)
        if not far:
            for j in range(3):box(H,s*1.193,1.537,5.458+j*.059,.011,.051,.033,.004)
    box(B,0,3.072,4.611,2.364,.214,2.389,.098)
    box(B,0,3.176,4.599,2.282,.137,2.283,.065)
    box(K,0,2.996,5.781,2.181,.072,.21,.029)
    for x in [-.946,-.828,0,.828,.946]:box("Amber",x,3.097,5.8,.086,.048,.031,.013)
    box(B,0,2.086,3.474,2.31,1.946,.117,.045)
    # Air deflector rises towards the box.
    x,t=np.meshgrid(np.linspace(-1,1,23),np.linspace(0,1,13))
    y=3.19+.463*np.sin(t*1.56)**1.34-.139*x**8
    surface(B,np.stack([x*1.123,y,5.565-2.155*t-.097*x**4],2))
    for j in [0,-1]:
        a=np.stack([x[:,j]*1.123,y[:,j],5.468-2.155*t[:,j]],1)
        surface(B,np.stack([a,a*[.985,0,1]+[0,3.14,0]]),rev=j==-1)

def curtains():
    # Two front leaves overlap by 4 cm. One-piece sides stack at the B pillars.
    matcolor=rgb("45627d")
    for name,s in [("CurtainFront",0),("CurtainR",-1),("CurtainL",1)]:
        target=[]
        with node(name):
            for a in ([-1,1] if s==0 else [s]):
                u,v=np.meshgrid(np.linspace(0,1,153 if not far else 57),np.linspace(0,1,21 if not far else 4))
                phase=u*tau*(16 if s else 13)+.43*np.sin(31*u+v*2)+.45*np.sin(9*u-v*3)
                wave=np.cos(phase)+.18*np.sin(2*phase)
                hem=.007*np.sin(27*u+v)+.006*wave
                y=1.912+1.102*v+hem*(1-v)
                def coords(opened):
                    amp=.022+.003*(1-v) if not opened else .027
                    if s:
                        length=1.563-.141*v if not opened else .136+.057*(2*v-1)**2
                        return np.stack([s*(1.043+amp*wave),y,4.266+u*length],2)
                    length=1.105 if not opened else .129+.056*(2*v-1)**2
                    return np.stack([a*(1.079-u*length),y,5.795-.135*v+amp*wave+.03*a*np.maximum(0,10*u-9)],2)
                dark=.77+.17*wave+.046*np.sin(11*u)+.15*(v<.08)
                surface("Folds",coords(False),c=matcolor*dark[...,None],rev=a==1)
                target.append(coords(True).reshape(-1,3))
        if not far:keys[name]={"open":np.concatenate(target)}
    if far:return
    with node("RestSign",(-1.097,2.431,4.976),ry(-pi/2)):
        box(G,0,0,0,.661,.406,.008,.004,c="f7f3dc")
        panel("Notice",0,0,.0045,.659,.403)
        for x in [-.219,.219]:
            tube(F,[(x,.171,.007),(0,.512,.011)],.004)
            disc("Satin",x,.171,.005,.013,.005,n=16)
            disc(F,x,.171,.008,.007,.004,n=12)
        disc("Satin",0,.516,.011,.032,.015)
        disc(F,0,.516,.018,.013,.005)

def cabin():
    box(K,0,1.143,4.608,2.293,.163,2.33,.036)
    box("Cotton",0,1.238,4.6,2.12,.033,2.116,c="36343a")
    box(K,0,1.638,5.583,2.074,.606,.368,.084)
    box(F,0,1.907,5.55,2.111,.108,.431,.052)
    for s in [-1,1]:
        x=.625*s
        box(K,x,1.371,4.838,.404,.269,.417,.058)
        box("Cotton",x,1.524,4.841,.573,.145,.523,.062,c="405468")
        with pose((x,1.914,4.54),rx(-.107)):
            box("Cotton",0,0,0,.538,.806,.139,.065,c="405468")
            box("Cotton",0,.488,0,.361,.221,.151,.068,c="263949")
            for i in [-1,1]:
                box("Cotton",.219*i,0,.055,.119,.719,.102,.05,c="293b4c")
                box("Cotton",.241*i,-.333,.29,.098,.106,.46,.047,c="293b4c")
                cyl(M,i*.095,.395,0,.013,.12)
            if not far:
                for i in range(8):box("Cotton",0,-.207+i*.065,.069,.298,.009,.008,.004,c="627386")
        box(K,s*1.066,1.558,4.972,.098,.713,1.43,.039)
        box(E,s*1.014,1.688,4.937,.114,.079,.514,.034)
        tube(M,[(s*1.019,1.739,4.889),(s*.987,1.759,4.992),(s*1.019,1.759,5.06)],.014)
    if far:return
    with node("Bunk"):
        box(K,0,1.393,3.911,2.166,.289,.772,.045)
        box("Cotton",0,1.535,3.918,2.134,.144,.746,.071,c="eee7d4")
        a=np.linspace(0,tau,61)
        tube("Cotton",np.stack([-.774+.226*np.cos(a),a*0+1.681,3.913+.271*np.sin(a)],1),.004,c="ddc8a4")
        ell("Cotton",-.774,1.681,3.913,.227,.076,.271,36,16,c="fff6e2")
        for j in range(3):
            tube("Cotton",[(x,1.55+j*.018,4.292+.004*sin(14*x)) for x in np.linspace(-1,1,41)],.005,c="b38961")
        box(K,0,2.755,3.736,2.081,.337,.391,.035)
        for s in [-1,1]:
            box("Satin",s*.513,2.747,3.94,.975,.27,.023,.011,c="ccc5bd")
            box(F,s*.513,2.694,3.958,.155,.029,.02,.008)
        box("Cotton",0,2.257,3.552,2.037,1.427,.062,.03,c="887d72")
        for x in [-.81,-.4,0,.4,.81]:box("Cotton",x,2.242,3.581,.009,1.355,.008,c="625548")
    box(G,0,2.932,4.101,.321,.059,.176,.023,c="faf5df")
    box(K,0,2.909,5.427,1.847,.118,.317,.035)
    for x in [-.57,.57]:box(F,x,2.823,5.453,.605,.066,.244,.029)
    box(K,0,1.584,4.896,.388,.241,.706,.039)
    cyl(F,0,1.713,4.957,.062,.023,22)
    box(F,-.625,1.958,5.417,.566,.242,.268,.086)
    with pose((-.625,1.969,5.287),ry(pi)):
        for x in [-.126,.126]:
            disc(M,x,0,0,.092,.017)
            disc(E,x,0,.012,.085,.015)
            for j in range(13):
                with pose((x,0,.022),rz(-2.29+j*.384)):box(G,0,.069,0,.004,.014,.003)
            beam(G,(x,0,.023),(x-.044,.048,.023),.005,.004,c="ea603d")
    box(E,0,1.778,5.38,.322,.2,.069,.026)
    box(G,0,1.778,5.341,.277,.145,.011,c="3b6380")
    for x in [-.209,.212,.874]:
        box(F,x,1.797,5.381,.121,.153,.031,.01)
        for y in range(5):box(M,x,1.744+y*.026,5.36,.099,.007,.007)
    tube(K,[(-.625,1.29,5.354),SW],.071,16)
    with node('SteeringWheel',SW,rx(ANGLE)):
        extras['SteeringWheel']=dict(axis=AXIS)
        ring(F,0,0,0,.23,.021,n=72)
        for i in [-1,1]:
            beam(K,(i*.038,0,0),(i*.225,.023,0),.052,.039,.012)
            beam(M,(i*.039,-.038,0),(i*.103,-.2,0),.028,.023,.009)
            for j in range(3):box(M,i*(.098+.026*j),.009,-.021,.017,.017,.008,.003)
        box(F,0,0,0,.181,.139,.082,.034)
        disc(H,0,.003,-.042,.03,.006)
        disc(K,0,.003,-.046,.023,.005)

def make(lod):
    global far
    far=lod
    palette()
    with node("Car"):
        freight()
        with node("Cab"):
            extras['Cab']=dict(driver_hip=HIP,steering_center=SW,steering_axis=AXIS,steering_radius=.23,floor_y=1.2545)
            grille()
            glazing()
            cabin()
            curtains()
    chassis()
    scene('truck_far' if far else 'truck')

if __name__=='__main__':
    for lod in [False,True]:make(lod)
