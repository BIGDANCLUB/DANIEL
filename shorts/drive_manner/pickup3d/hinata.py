"""Original nursery. Local gate coordinates face the street (+Z local, -X world)."""
from mesh import (V, Random, cos, sin, pi, tau, np, rgb, rx, ry, rz, pose, node,
                  mat, add, beam, box, cyl, ell, lathe, panel, surface, torus, tube)
from plants import hedge, tree, flower, blade
from building import hip_roof
from neighborhood import pane, ac

R=Random(817)
cream="fff5d8"
ochre="f6b74a"
teal="398f8b"
coral="e46f55"
plum="73402c"
palette=[coral,ochre,"94bd65",teal,"6cacbc","f2a080"]


def disc(x,y,z,r,c,thick=.018):
    with pose((x,y,z),rx(pi/2)):
        cyl("Paint",0,0,0,r,thick,44,c,b=.004)


def sun(x,y,z,r):
    with pose((x,y,z),scale=r):
        for i in range(12):
            with pose(r=rz(i*pi/6)):
                box("Paint",0,.829,0,.122,.32,.123,.058,c="ef8631")
        disc(0,0,.015,.611,"ffbd3c",.124)
        for s in [-1,1]:
            ell("Paint",s*.224,.094,.085,.049,.077,.028,c=plum)
            ell("Paint",s*.339,-.069,.082,.113,.069,.013,c="ff7f53")
        tube("Paint",[(.193*cos(t),-.067-.181*sin(t),.089) for t in np.linspace(.13,pi-.13,13)],.031,8,c=plum)


def flagline(x1,x2,z,y,sag,n):
    def at(u):
        return V([x1+u*(x2-x1),y-sag*4*u*(1-u),z-.042*sin(pi*u)])
    tube("Ivory",[at(t) for t in np.linspace(0,1,49)],.008,7)
    for i in range(n):
        p,q=at((i+.1)/n),at((i+.9)/n)
        m=(p+q)/2
        r=m+V([-.04,-(x2-x1)/n*.873,.055*R.uniform(0,1)])
        surface("Canvas",[[p,m+[0,0,.023],q],[r+[0,0,.001],r,r+[0,0,.001]]],c=palette[(i+3)%6],rev=True)


def flower_box(x,z,length):
    box("Cement",x,.051,z,length,.072,.424,.017)
    box("Paint",x,.179,z,length,.225,.386,.027,c="b96348")
    box("Paint",x,.29,z,length+.03,.065,.411,.016,c="d88262")
    box("Trim",x,.322,z,length-.053,.01,.342)
    for i in range(int(length*17)):
        a=R.uniform(0,tau)
        o=V([x+R.uniform(.06-length/2,length/2-.06),.325,z+R.uniform(-.13,.13)])
        tip=o+V([.072*sin(a),R.uniform(.127,.306),.074*cos(a)])
        tube("Stem",[o,tip],.0037,5,caps=False)
        for j in range(4):
            blade(o+.24*j*(tip-o),a+j*2.38,.114,.04,.105,.078,R.choice(["547532","678c3d","799a47"]))
        for j in range(4):
            flower(tip+[.037*sin(j*1.57),.014*(j%2),.037*cos(j*1.57)],R,["ffd044","fe6960","fff3de","ff8076"][i%4])


def fence(lo,hi):
    w=hi-lo
    a=(hi+lo)/2
    box("Plaster",a,.38,0,w,.757,.207,.016,c="f9da99",step=.63)
    box("Paint",a,.79,0,w,.08,.263,.014,c="c8754e")
    box("Cement",a,.113,0,w,.226,.241,c=.84)
    for y in [.98,1.42]:
        box("Metal",a,y,-.053,w,.047,.052,c="476961")
    for i,x in enumerate(np.arange(lo+.058,hi-.05,.142)):
        h=.634+.097*cos((x-lo)*3.16)
        box("Paint",x,.867+h*.5,.018,.102,h,.051,.018,c=palette[(i//2)%6] if i%4==1 else "fae9c2")
        for y in [.98,1.42]:
            ell("Zinc",x,y,.045,.008,.008,.004,8,4)
    for x in np.arange(lo+.1,hi,.6):
        box("Plaster",x,.448,.105,.012,.633,.003,c="cabb97")
    for x in np.arange(lo+.76,hi-.44,2.4):
        flower_box(x,.395,1.24)


def gate():
    # Posts, recessed sliding leaves, track, intercom and latches.
    for s in [-1,1]:
        x=s*1.39
        box("Cement",x,.226,0,.423,.452,.454,.027)
        box("Plaster",x,1.148,0,.338,2.296,.368,.026,c="ffd47a")
        box("Paint",x,2.27,0,.388,.093,.44,.022,c=coral)
        for y in [.48,.59]:
            box("Paint",x,y,0,.35,.051,.38,.009,c=teal)
        box("Paint",s*1.216,1,-.228,.084,1.815,.097,.017,c="39696a")
        leaf=s*1.584
        for y in [.226,1.09,1.58]:
            box("Paint",leaf,y,-.247,1.32,.092,.081,.009,c="326967")
        for xx in np.arange(-.61,.64,.115):
            box("Paint",leaf+xx,.9,-.247,.05,1.302,.044,.009,c="4a8b85")
        box("Paint",s*.928,.902,-.247,.061,1.495,.091,.009,c="24565c")
        tube("Metal",[(s*.95,.92,-.216),(s*.95,.92,-.134),(s*.95,1.24,-.134),(s*.95,1.24,-.216)],.015,10)
    for a in [-.304,-.21]:
        box("Zinc",0,.009,a,4.15,.018,.028,.005)
    box("Metal",-1.39,1.35,.213,.176,.346,.076,.013,c="3c4343")
    disc(-1.39,1.434,.251,.034,"232627")
    disc(-1.39,1.238,.254,.026,"e8e3d9")
    for i in range(5):
        box("Zinc",-1.39,1.31+i*.012,.253,.111,.004,.003)
    box("Paint",0,2.595,0,3.38,.65,.244,.092,c="ce6744")
    box("Paint",0,2.597,.112,3.248,.546,.059,.028,c=cream)
    panel("Hinata",.247,2.597,.143,2.57,.502)
    sun(-1.277,2.598,.152,.284)
    # Little eaves, hanging cloth pennants and warm downlights.
    box("Paint",0,2.938,0,3.55,.088,.63,.026,c=teal)
    box("Paint",0,2.979,0,3.59,.049,.69,.014,c="4b9d96")
    for s in [-1,1]:
        cyl("Ivory",s*.96,2.267,0,.063,.019,16)
    flagline(-1.25,1.25,.041,2.248,.157,11)
    fence(-12.34,-1.54)
    fence(1.54,2.49)
    # Painted garden mural, no external illustrations.
    for i in range(12):
        x=-1.99-i*.767
        with pose((x,.449,.11)):
            for j in range(6):
                with pose(r=rz(j*pi/3)):
                    ell("Paint",0,.105,0,.067,.086,.024,c=palette[i%6])
            disc(0,0,.018,.073,cream)
    for i in [-2.18,1.95]:
        box("Paint",i,1.223,.087,.594,.482,.055,.023,c=cream)
        # A plain hand-made tulip: stem, two leaves, three petals.
        box("Paint",i,1.110,.128,.026,.190,.022,.008,c="5f9a56")
        for s in [-1,1]:
            with pose((i+.060*s,1.105,.132),rz(-.75*s)):
                ell("Paint",0,0,0,.028,.072,.014,c="7bb765")
        for s in [-1,0,1]:
            with pose((i+.052*s,1.290,.140+.006*(s==0)),rz(-.26*s)):
                ell("Paint",0,0,0,.056,.098,.026,c="f3a03c" if s==0 else coral)


def building():
    # Local +Z is street-facing. Repeated teaching bays with a glazed lobby.
    box("Brick",0,.45,-3.24,14.13,.91,6.59,step=.61,c=.92)
    box("Plaster",0,3.51,-3.24,14,5.63,6.48,step=.86,c="fff4e0")
    for y in [3.12,6.24]:
        box("Paint",0,y,-3.23,14.54,.189,7.28,.012,c="ffe6ab")
        box("Paint",0,y+.09,-3.23,14.61,.091,7.36,.013,c=coral)
    with pose((0,6.38,-3.24)):
        hip_roof(15.02,7.52,0,1.51,shade=[.71,1,.88],detail=True)
    for s in [-1,1]:
        tube("Rail",[(6.828*s,.14,.11),(6.828*s,5.904,.11),(6.828*s,6.279,.512)],.052)
        for y in [1.52,4.52]:
            with pose((7*s,y,-3.32),ry(s*pi/2)):
                pane(0,0,2.21,1.48,260)
                ac(2.12,-1.04,.24)
    for j in range(2):
        h=3.12*j
        for i in range(5):
            x=(i-2)*2.69
            tint=palette[i]
            if j==0 and i==4:
                continue
            with pose((x,h,0)):
                box("Paint",0,1.636,.078,2.498,1.992,.147,c=cream)
                for k in [-1,0,1]:
                    panel("Window panes",.781*k,1.632,.157,.743,1.746,c="bedae4")
                    for l in range(2):
                        box("Rail",.78*k+(l-.5)*.762,1.632,.18,.035,1.82,.052)
                    for h1 in [.75,1.09,2.206,2.512]:
                        box("Rail",.781*k,h1,.18,.796,.034,.051)
                box("Paint",0,.721,.189,2.57,.135,.423,.025,c=tint)
                with pose((0,2.714,.483),rx(.297)):
                    box("Paint",0,0,0,2.612,.087,.96,.018,c=tint)
                for k in range(8):
                    x1=(k-3.5)*.321
                    box("Paint",x1,2.485,.928,.318,.156,.064,.023,c=tint if k%2 else cream)
                    ell("Paint",x1,2.409,.931,.159,.092,.032,c=tint if k%2 else cream)
                for k in range(5):
                    disc((k-2)*.424,1.234+.077*cos(k*2),.194,.074,palette[(i+k)%6])
    # Painted balcony rail and main entrance canopy.
    box("Paint",0,3.152,.818,14.5,.15,1.6,c="ffeed9")
    box("Metal",0,3.212,1.63,14.5,.161,.126,c=teal)
    for x in np.arange(-7.15,7.24,.135):
        box("Metal",x,3.755,1.608,.034,1.11,.036,c=cream)
    box("Paint",0,4.32,1.608,14.46,.067,.082,.01,c=teal)
    for x in [-6.72,-4.11,-1.392,1.341,3.86,6.62]:
        cyl("Paint",x,1.592,1.27,.107,3.17,12,c=cream)
        for y in [.39,2.83]:
            cyl("Paint",x,y,1.27,.123,.15,12,c=teal)
    with pose((5.18,0,.12)):
        box("OakDark",0,1.31,.039,2.544,2.606,.14)
        for s in [-1,1]:
            box("Paint",s*.564,1.252,.127,1.079,2.412,.07,.015,c=teal)
            box("Tint",s*.557,1.452,.174,.941,1.727,.034)
            box("Rail",s*.557,1.212,.205,1.034,.054,.033)
            box("Metal",s*.139,.985,.261,.042,.522,.04)
        box("Cement",0,.046,.975,3.14,.089,2,.018)
        flagline(-1.28,1.28,.223,2.75,.204,11)
    with pose((0,5.257,1.02)):
        disc(0,0,.015,.641,coral,.163)
        disc(0,0,.11,.548,cream)
        for i in range(12):
            with pose(r=rz(i*pi/6)):
                box("Metal",0,.45,.127,.032,.091,.025,c=plum)
        for angle,h in [(pi*.68,.32),(-pi*.69,.432)]:
            with pose(r=rz(angle)):
                box("Metal",0,h/2,.151,.041,h,.025,c=plum)
        disc(0,0,.168,.056,coral)


def playground():
    # Bright tower with a pitched cap, small slide and rounded rails.
    with pose((8.32,0,-6.82),ry(pi/2)):
        for s in [-1,1]:
            for t in [-1,1]:
                cyl("Paint",.566*s,1.14,.54*t,.05,2.27,14,c=teal)
            box("Paint",.55*s,1.38,0,.068,.524,1.12,.03,c=coral)
            tube("Paint",[(.31*s,1.24,.339),(.31*s,1.27,.717),(.31*s,.405,2.418),(.31*s,.397,2.76)],.081,c=ochre)
        box("Paint",0,.95,0,1.17,.126,1.21,.029,c=teal)
        with pose((0,2.23,0)):
            hip_roof(1.58,1.61,0,.704,"Paint",shade=rgb(coral))
        surface("Canvas",[[[-.316,y,z],[.316,y,z]] for y,z in [(1.06,.441),(1.06,.664),(.992,.869),(.268,2.293),(.224,2.464),(.201,2.787)]],c="64bbb0")
        for i in range(5):
            box("Paint",0,.169+i*.188,-1.783+i*.256,.794,.075,.296,.023,c=ochre)


def school(h):
    mat("Canvas",both=True,rough=.83)
    with node("Nursery",(5.2,h,-.85),ry(-pi/2)):
        gate()
    with node("Garden",(0,h,0)):
        box("Cement",11.75,-.097,-6.1,13.1,.183,13.62,c=.83)
        box("Plaster",8.5,0,-6.85,6.36,.033,10.02,c="aaba76",step=.55)
        for i in range(28):
            for j in range(9):
                box("Plaster",5.315+.235*i,.002,-1.772+j*.23,.231,.01,.226,
                    c=R.choice(["ebd4af","f1d9b7","e9cca1"]) if j not in [0,8] else "c97d60")
        for i in range(33):
            for j in range(4):
                box("Plaster",5.35+i*.243,.002,.795+j*.226,.24,.014,.221,c="efd7ad" if j else "d49b76")
        playground()
        for i,z in enumerate([-10.56,-4.21,-8.52]):
            tree(6.65 if i!=1 else 7.05,.024,z,5.68 if i==0 else 3.77,731+i,.86)
        hedge(5.83,0,-7.35,.5,9.75,.85,153)
        for s in [-1,1]:
            with pose((9.78,.012,s*1.22-.85),ry(pi/2)):
                flower_box(0,0,2.14)
        box("Block",11.61,.517,-12.78,12.87,1.056,.18)
        box("Block",14.29,.505,1.87,2.85,1.03,.17)
    with node("Schoolhouse",(11.92,h,-6.035),ry(-pi/2)):
        building()
